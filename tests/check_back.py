"""Exercise the v056 modifier stack in Blender without a character file."""

from math import radians
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fix56


def make_rig():
    bpy.ops.object.armature_add(enter_editmode=True)
    rig = bpy.context.object
    bones = rig.data.edit_bones
    bones[0].name = "spine"
    for side, direction in (("l", 1), ("r", -1)):
        arm = bones.new("c_arm_twist_offset." + side)
        arm.head = (direction * 0.1, 0, 1)
        arm.tail = (direction * 0.4, 0, 1)
        elbow = bones.new("forearm_stretch." + side)
        elbow.head = arm.tail
        elbow.tail = (direction * 0.6, 0, 1)
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def make_strip(rig):
    # Each side samples the back, front, taper, far arm and an arm-only point.
    samples = [(0.14, 0.05), (0.14, -0.05), (0.22, 0.05),
               (0.30, 0.05), (0.16, 0.05)]
    points = [(sign * x, y, 1.03) for sign in (1, -1) for x, y in samples]
    mesh = bpy.data.meshes.new("Shoulder sample")
    mesh.from_pydata(points, [], [(0, 1, 2), (7, 6, 5)])
    mesh.update()
    obj = bpy.data.objects.new("Shoulder sample", mesh)
    bpy.context.collection.objects.link(obj)
    obj.shape_key_add(name="Basis")
    spine = obj.vertex_groups.new(name="spine")
    for side, i in (("l", 0), ("r", 5)):
        arm = obj.vertex_groups.new(name="c_arm_twist_offset." + side)
        for group in (spine, arm):
            group.add(list(range(i, i + 4)), 0.5, "REPLACE")
        arm.add([i + 4], 1.0, "REPLACE")
    original = obj.modifiers.new("骨架", "ARMATURE")
    original.object = rig
    original.use_deform_preserve_volume = True
    return obj


def positions(obj):
    bpy.context.view_layer.update()
    current = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return np.array([v.co[:] for v in current.data.vertices])


def check():
    rig = make_rig()
    obj = make_strip(rig)
    control = bpy.data.objects.new("Control", None)
    bpy.context.collection.objects.link(control)
    control[fix56.PROP] = 0.0
    rest = positions(obj)
    for side, angle in (("l", 85), ("r", -85)):
        bone = rig.pose.bones["c_arm_twist_offset." + side]
        bone.rotation_mode = "XYZ"
        bone.rotation_euler.x = radians(angle)
    previous = positions(obj)
    fix56.add(obj, rig, control, first=True)
    group = obj.vertex_groups[fix56.GROUP]
    weights = [next((g.weight for g in v.groups if g.group == group.index), 0)
               for v in obj.data.vertices]
    np.testing.assert_allclose(weights, [0.85, 0.5, 0.425, 0, 0] * 2, atol=1e-6)

    def sample(value):
        control[fix56.PROP] = value
        control.update_tag()
        return positions(obj)

    corrected = sample(0.0)
    if np.linalg.norm(corrected - previous) < 1e-4:
        raise AssertionError("The correction had no effect on the raised arms")
    np.testing.assert_allclose(corrected[[3, 4, 8, 9]], previous[[3, 4, 8, 9]], atol=1e-6)
    np.testing.assert_allclose(sample(0.5), (previous + corrected) / 2, atol=1e-6)
    np.testing.assert_allclose(sample(1.0), previous, atol=1e-6)
    np.testing.assert_allclose(sample(0.0), corrected, atol=1e-6)
    rig.data.pose_position = "REST"
    np.testing.assert_allclose(positions(obj), rest, atol=1e-6)
    print("PASS v056: mask, arm raise, interpolation, rollback, rest")


if __name__ == "__main__":
    check()
