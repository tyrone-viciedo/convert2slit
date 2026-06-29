# スリットスキャン - ゴール写真効果

Pixel スマートフォンで撮影した動画から、ゴール写真のようなスリットスキャン効果を生成するPythonツール集です。

## 📸 スリットスキャンとは

スリットスキャン（Slit-scan photography）は、画像の特定のスリット（細い線）部分を時間経過とともに連続的に取得して結合する技術です。

**代表的な用途：**
- **ゴール写真**：マラソンやレースのフィニッシュラインで、選手が通過する瞬間を時間軸で合成
- **アート表現**：時間と空間を混在させた独特な視覚効果
- **動体分析**：運動の軌跡を一枚の画像で可視化

## 🚀 クイックスタート

### 1. 環境セットアップ

```bash
# 必要なパッケージをインストール
pip install opencv-python numpy tqdm

# または requirements.txt を使用
pip install -r requirements.txt
```

### 2. 基本的な使い方

```bash
# 最もシンプルな使い方（画面中央のスリット）
python slit_scan_goal.py your_video.mp4

# スリット位置を指定（画面の30%の位置）
python slit_scan_goal.py your_video.mp4 -p 0.3

# より詳細なオプション
python slit_scan_goal.py your_video.mp4 -p 0.5 -w 3 -s 1 --preview
```

## 📱 Pixel での撮影ガイド

### 推奨設定

1. **解像度とフレームレート**
   - 4K/60fps（最高品質）
   - 1080p/60fps（バランス型）
   - フレームレートが高いほど滑らかな結果

2. **撮影方法**
   - カメラを**完全に固定**（三脚必須）
   - 被写体がカメラに対して垂直に移動するように配置
   - 一定の照明環境（フリッカー防止）

3. **被写体の動き**
   - 一定速度で移動する被写体が最適
   - 例：走る人、車、電車、自転車など

### 撮影シーン例

**ゴール写真風**
```
カメラ視点（上から見た図）:

    |カメラ|
       ↓
  ============  ← スリット位置（フィニッシュライン）
       ↑
   被写体の移動方向
```

**推奨撮影シーン：**
- マラソンやランニングのゴール
- 自転車レース
- 駅のホームを通過する電車
- 道路を走る車
- スケートボードのトリック

## 🛠️ 各ツールの使い方

### 1. slit_scan_goal.py - 基本ツール

最も一般的なゴール写真効果を生成します。

```bash
# ヘルプを表示
python slit_scan_goal.py --help

# 基本使用
python slit_scan_goal.py video.mp4

# カスタマイズ例
python slit_scan_goal.py video.mp4 \
  -p 0.4 \              # スリット位置（0.0-1.0）
  -w 5 \                # スリット幅（ピクセル）
  -s 2 \                # 2フレームごとに処理
  -o vertical \         # 縦スリット
  --output result.jpg \ # 出力ファイル名
  --preview             # プレビュー画像も保存

```

```powershell
# デフォルト
python slit_scan_goal.py PXL_20260628_015429781.mp4 -p 0.60 -w 2 -s 1 --output resultc1mirror.jpg  -o vertical　--mirror --line-interval 30 --line-color blue --line-thickness 1
```



**主要パラメータ：**
- `-p, --position`: スリット位置（0.0=左端, 0.5=中央, 1.0=右端）
- `-w, --slit-width`: スリットの幅（1=1ピクセル、大きいほど出力も広くなる）
- `-s, --skip`: フレームスキップ（1=全フレーム、2=1フレームおき）
- `-o, --orientation`: `vertical`（縦）または `horizontal`（横）
- `--mirror`: 通常版と左右反転版（`horizontal` の場合は上下反転版）を並べて1枚に合成
- `--line-interval`: 出力画像に引く区切り線の間隔（ピクセル）。`0` で非表示（デフォルト）
- `--line-color`: 区切り線の色。`white` / `black` / `red` / `green` / `blue`（デフォルト: `white`）
- `--line-thickness`: 区切り線の太さ（ピクセル、デフォルト: 1）

### 2. slit_scan_interactive.py - インタラクティブツール

マウスでスリット位置を調整しながらリアルタイムプレビューできます。

```bash
# 起動
python slit_scan_interactive.py video.mp4

# 横スリット版
python slit_scan_interactive.py video.mp4 -o horizontal
```

**操作方法：**
- **マウス移動**: スリット位置をリアルタイム調整
- **W/S**: スリット幅の増減
- **A/D**: フレームスキップの増減
- **P**: プレビュー生成（100フレームサンプリング）
- **SPACE**: 現在の設定でフル処理実行（コマンド表示）
- **Q**: 終了

**ワークフロー：**
1. インタラクティブツールで最適なパラメータを探す
2. 満足したら設定をメモ
3. 基本ツールで高品質な最終出力を生成

### 3. slit_scan_advanced.py - 高度な効果

実験的で芸術的な効果を試せます。

```bash
# 動的スリット位置（波）
python slit_scan_advanced.py video.mp4 -m dynamic -e wave

# マルチスリット（3本のスリットを同時使用）
python slit_scan_advanced.py video.mp4 -m multi -n 3

# 時間変位マップ（各行で異なる時間のフレーム）
python slit_scan_advanced.py video.mp4 -m time-displacement

# エッジ検出ベース（動きが大きい部分を自動検出）
python slit_scan_advanced.py video.mp4 -m edge

# カラーエフェクト付き
python slit_scan_advanced.py video.mp4 -m dynamic --color-effect rainbow
```

**処理モード：**
- `dynamic`: スリット位置が時間とともに変化
  - `wave`: 正弦波
  - `zigzag`: ジグザグ
  - `spiral`: スパイラル
- `multi`: 複数のスリットを同時使用
- `time-displacement`: 各行で異なる時間オフセット
- `edge`: 動きが大きい部分を自動検出

**カラーエフェクト：**
- `rainbow`: 虹色グラデーション
- `heatmap`: ヒートマップ風
- `vintage`: ヴィンテージ風

## 📊 実例とパラメータ例

### ゴール写真（マラソン）
```bash
python slit_scan_goal.py marathon.mp4 -p 0.5 -w 1 -s 1
```
- 画面中央のスリット
- 1ピクセル幅（最も精密）
- 全フレーム使用

### 電車の通過
```bash
python slit_scan_goal.py train.mp4 -p 0.3 -w 3 -s 2
```
- 画面左寄りのスリット（線路の位置）
- 3ピクセル幅（少し滑らか）
- 2フレームおき（処理を高速化）

### 横方向の動き（車が横切る）
```bash
python slit_scan_goal.py cars.mp4 -o horizontal -p 0.5 -w 2
```
- 横スリット
- 画面中央
- 2ピクセル幅

### ミラー合成（シンメトリー効果）
```bash
python slit_scan_goal.py race.mp4 --mirror
```
- 左半分：時間順（→）、右半分：逆時間順（←）
- フィニッシュラインで折り返すような対称画像になる

### 区切り線付き（時間軸の可視化）
```bash
python slit_scan_goal.py race.mp4 --line-interval 100 --line-color white
```
- 100ピクセルごとに白い縦線を引く
- 時間の経過やフレームの区切りが分かりやすくなる

### ミラー + 区切り線の組み合わせ
```bash
python slit_scan_goal.py race.mp4 --mirror --line-interval 50 --line-color red --line-thickness 2
```

### アート作品（虹色効果）
```bash
python slit_scan_advanced.py dance.mp4 -m dynamic -e wave --color-effect rainbow
```

## 🎨 クリエイティブなアイデア

### 複合技法

1. **パノラマ風景 + スリットスキャン**
   - カメラを水平にゆっくりパン
   - 横スリットで処理
   - 時間の流れを含んだパノラマ

2. **ダンス動画**
   - 中央でダンサーが踊る動画
   - 動的スリット（wave）で処理
   - 動きのリズムを可視化

3. **タイムラプス + スリット**
   - 日没のタイムラプス
   - 時間変位マップで処理
   - 空のグラデーション変化を強調

## ⚙️ パラメータチューニングガイド

### スリット位置 (`-p`)
- **被写体の通過位置に合わせる**
- インタラクティブツールでプレビューしながら調整
- 通常は 0.3〜0.7 の範囲が使いやすい

### スリット幅 (`-w`)
- **1px**: 最も精密、ノイズが目立つ場合も
- **3-5px**: バランスが良い、推奨
- **10px以上**: 非常に滑らか、細部が失われる

### フレームスキップ (`-s`)
- **1**: 全フレーム使用、最高品質
- **2-3**: 処理速度とのバランス
- **5以上**: 高速処理、被写体が速い場合は注意

### 出力幅 (`--output-width`)
- デフォルト: フレーム数と同じ
- 明示的に指定すると、リサンプリングされる
- 例: `--output-width 1920` で幅を固定

## 🔧 トラブルシューティング

### Q: 出力画像がぼやける
**A:** スリット幅を小さくする（`-w 1`）、またはフレームスキップを減らす

### Q: 縦に縞模様が出る
**A:** カメラが固定されていない可能性。三脚を使用して完全固定

### Q: 被写体が歪む
**A:** スリット位置が適切でない。インタラクティブツールで調整

### Q: 処理が遅い
**A:** フレームスキップを増やす（`-s 2` や `-s 3`）

### Q: メモリ不足エラー
**A:** 動画が長すぎる。フレームスキップを増やすか、動画を分割

### Q: 色がおかしい
**A:** Pixel の HDR 設定を確認。標準モードで撮影推奨

## 📈 パフォーマンス最適化

### 大容量動画の処理

```bash
# 4K/60fps の 1分動画 (約3600フレーム)
# → 約30秒〜1分で処理完了

# 処理を高速化する方法:
python slit_scan_goal.py long_video.mp4 -s 3  # 3フレームおき
```

### バッチ処理

```bash
# 複数の動画を一括処理
for video in *.mp4; do
    python slit_scan_goal.py "$video" -p 0.5 -w 3 -s 2
done
```

## 🎓 応用例

### スポーツ分析
- フォーム分析（ゴルフスイング、投球フォーム）
- タイム測定の可視化
- レース結果の記録

### アート作品
- 時間と空間の視覚化
- 抽象的な表現
- ビデオアート

### 科学研究
- 運動解析
- 軌道追跡
- 時系列データの可視化

## 📝 技術詳細

### アルゴリズム

```python
# 基本的なアルゴリズム（疑似コード）
for each_frame in video:
    slit_column = frame[:, slit_x]  # スリット位置の縦1列を抽出
    output_image[:, frame_index] = slit_column  # 出力画像に追加
```

### 数学的背景

スリットスキャンは、3次元（x, y, t）の空間から2次元（y, t）の断面を切り出す操作：
- x: 空間座標（スリット位置で固定）
- y: 空間座標（そのまま使用）
- t: 時間座標（出力のx軸にマッピング）

## 🤝 コントリビューション

改善案やバグ報告は歓迎します！

## 📜 ライセンス

このプロジェクトはMITライセンスの下で公開されています。

## 🙏 謝辞

- OpenCV コミュニティ
- スリットスキャン写真の先駆者たち

## 📚 参考リンク

- [OpenCV公式ドキュメント](https://docs.opencv.org/)
- [スリットスキャン写真の歴史](https://en.wikipedia.org/wiki/Slit-scan_photography)

---

**楽しいスリットスキャンライフを！** 🎉
