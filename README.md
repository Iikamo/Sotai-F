# Sotai-F

Figure05 v056 では、腕を上げたときに背中の両脇が張り出す量を調整できます。Blender の「肩と背中」にある「背中のふくらみ」を 0 にすると補正が最大になり、1 にすると v055 と同じ形に戻ります。初期値は 0 です。旧版の設定を読み込むと 1 になります。

このリポジトリには補正コード、v055 用の差分、テスト、[検証結果](docs/validation.md)を収録しています。キャラクター、衣装、テクスチャ、モーション、Figure05 の制作環境一式は含みません。

## モデルなしで試す

Blender 5.3.1 で確認しました。リポジトリの直下で次を実行します。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tests/check_back.py
```

テストは左右の腕を模した骨とサンプル頂点をメモリ上に作ります。補正範囲、腕を上げたときの変形、スライダーの中間値、元の形への復帰を確認します。成功すると `PASS v056` を表示し、ファイルを保存せずに終了します。

## Figure05 v055 に組み込む

この手順には v055 の制作環境と `Figure05_v055_Contact.blend` が必要です。作業用コピーで行ってください。

1. `standard30.py` のあるフォルダに [fix56.py](fix56.py) と [v055-to-v056.patch](integration/v055-to-v056.patch) を置きます。
2. そのフォルダで次のコマンドを順に実行します。最初の検査が失敗した場合は、適用を中止してください。

```sh
git apply --check v055-to-v056.patch
git apply v055-to-v056.patch
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P fix56.py -- build56
```

差分は `core.py`、`shoulder27.py`、`Studio.py` を更新します。変換スクリプトは制作環境の `Versions` に `Figure05_v056_Back.blend` を作成します。同名ファイルがある場合は停止します。

## 補正の仕組み

元のアーマチュアと同じ骨、同じウェイトを使い、肩まわりにだけ「体積を維持」を切った変形を混ぜます。混合率は背中側で最大 85%、胸側で最大 50% です。肩から肘までの距離の 25% を過ぎると効果が弱まり、55% でゼロになります。腕の骨だけで動く頂点には適用しません。
