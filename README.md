# Blender-ro

Blenderで一個ずつ作った可動式モデルの置き場です。

## ARACHNE-08 機械仕掛けの蜘蛛

1,282個のパーツ（114のアセンブリ）でできたSFの機械蜘蛛。モーターからクラウンギア、8本の脚のクランクとピストンまで本物の歯車列で動きます。

- ビューア：https://raybbb101.github.io/Blender-ro/mech-spider/web/
- ARモード：https://raybbb101.github.io/Blender-ro/mech-spider/web/#ar

### ビューアの機能
- 歩く／観察／分解／部品の4モード（部品は1個ずつタップで名前と説明）
- 背景色：黒・グレー・白
- ✨ 高画質モード：解像度・4K影・シャープな反射・グロー（重いのでスマホはOFF推奨）
- 📷 AR：カメラ越しに床に置いて、手で操作
  - 歩く：人差し指で指した方向へ歩く／パーで止まる／床タップでも移動
  - 観察：親指と人差し指のピンチで拡大縮小、パーを左右に動かすと360°回転、両手の人差し指の距離でも拡大縮小（画面のピンチ・ドラッグも可）

### GitHub Pages の有効化（初回だけ）
Settings → Pages → Source を「Deploy from a branch」、Branch を `main` / `/ (root)` にして Save。数分で上のURLが開けるようになります。ARのカメラはhttpsのページでしか使えないので、Pagesで開いてください。

### フォルダ
- `mech-spider/blender/` … `spider.blend`（歩行アニメ240フレーム）、`spider_exploded.blend`（分解配置）、`scripts/`（`build.py` で全部を再生成。pip の `bpy==5.2.5` で動作）
- `mech-spider/web/` … three.js r170 ビューア、`spider.glb`、手の認識（MediaPipe Hands, Apache-2.0）
- `mech-spider/previews/` … レンダー画像
