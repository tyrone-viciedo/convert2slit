#!/bin/bash
# スリットスキャンツールのセットアップスクリプト

echo "🚀 スリットスキャンツールのセットアップ"
echo ""

# Python バージョンチェック
echo "📌 Python バージョンチェック..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python3 がインストールされていません"
    exit 1
fi

# pip チェック
echo ""
echo "📌 pip チェック..."
python3 -m pip --version

if [ $? -ne 0 ]; then
    echo "❌ pip がインストールされていません"
    exit 1
fi

# 必要なパッケージをインストール
echo ""
echo "📦 必要なパッケージをインストール中..."
python3 -m pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ パッケージのインストールに失敗しました"
    exit 1
fi

# スクリプトに実行権限を付与
echo ""
echo "🔧 スクリプトに実行権限を付与..."
chmod +x slit_scan_goal.py
chmod +x slit_scan_interactive.py
chmod +x slit_scan_advanced.py

# テスト用サンプル動画生成スクリプトを実行可能にする
chmod +x create_test_video.py

echo ""
echo "✅ セットアップ完了！"
echo ""
echo "次のステップ:"
echo "1. Pixelで動画を撮影"
echo "2. 動画をこのディレクトリに配置"
echo "3. 次のコマンドを実行:"
echo ""
echo "   python3 slit_scan_goal.py your_video.mp4"
echo ""
echo "または、インタラクティブツールで最適なパラメータを探す:"
echo ""
echo "   python3 slit_scan_interactive.py your_video.mp4"
echo ""
echo "テスト用のサンプル動画を生成する場合:"
echo ""
echo "   python3 create_test_video.py"
echo ""
