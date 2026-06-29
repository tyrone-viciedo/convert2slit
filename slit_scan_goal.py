#!/usr/bin/env python3
"""
スリットスキャン - ゴール写真効果
動画から特定の縦線位置のピクセルを時間軸で合成
"""

import cv2
import numpy as np
from pathlib import Path
import argparse
from tqdm import tqdm
from config import INPUT_DIR, OUTPUT_DIR


class SlitScanProcessor:
    """スリットスキャン処理クラス"""
    
    def __init__(self, video_path: str, slit_position: float = 0.5, 
                 output_width: int = None, orientation: str = 'vertical'):
        """
        Args:
            video_path: 入力動画のパス
            slit_position: スリットの位置 (0.0-1.0, 画像の左端を0とした相対位置)
            output_width: 出力画像の幅（None の場合はフレーム数と同じ）
            orientation: 'vertical' (縦スリット) or 'horizontal' (横スリット)
        """
        self.video_path = Path(video_path)
        self.slit_position = slit_position
        self.output_width = output_width
        self.orientation = orientation
        
        # 動画を開く
        self.cap = cv2.VideoCapture(str(video_path))
        if not self.cap.isOpened():
            raise ValueError(f"動画を開けません: {video_path}")
        
        # 動画情報を取得
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        print(f"📹 動画情報:")
        print(f"  解像度: {self.width}x{self.height}")
        print(f"  FPS: {self.fps}")
        print(f"  フレーム数: {self.frame_count}")
        print(f"  再生時間: {self.frame_count/self.fps:.2f}秒")
    
    def process_vertical_slit(self, slit_width: int = 1, 
                             frame_skip: int = 1) -> np.ndarray:
        """
        縦スリットでゴール写真効果を生成
        
        Args:
            slit_width: スリットの幅（ピクセル）
            frame_skip: フレームスキップ数（1=全フレーム使用）
        
        Returns:
            生成された画像 (numpy array)
        """
        # スリットのX座標を計算
        slit_x = int(self.width * self.slit_position)
        slit_x = max(0, min(self.width - slit_width, slit_x))
        
        # 出力幅の決定
        frames_used = self.frame_count // frame_skip
        if self.output_width is None:
            output_width = frames_used * slit_width
        else:
            output_width = self.output_width

        # 出力画像の初期化
        output_image = np.zeros((self.height, output_width, 3), dtype=np.uint8)

        print(f"\n🎯 処理設定:")
        print(f"  スリット位置: X={slit_x} (画像幅の{self.slit_position*100:.1f}%)")
        print(f"  スリット幅: {slit_width}px")
        print(f"  フレームスキップ: {frame_skip}")
        print(f"  出力サイズ: {output_width}x{self.height}")

        # 各フレームを処理
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        output_x = 0

        with tqdm(total=self.frame_count, desc="フレーム処理中") as pbar:
            frame_idx = 0
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    break

                # フレームスキップ
                if frame_idx % frame_skip == 0 and output_x + slit_width <= output_width:
                    # スリット部分を抽出してそのまま書き込む
                    slit_data = frame[:, slit_x:slit_x+slit_width]
                    output_image[:, output_x:output_x+slit_width] = slit_data

                    output_x += slit_width
                
                frame_idx += 1
                pbar.update(1)
        
        self.cap.release()
        return output_image
    
    def process_horizontal_slit(self, slit_width: int = 1, 
                               frame_skip: int = 1) -> np.ndarray:
        """
        横スリットで処理（水平方向の動きに対応）
        
        Args:
            slit_width: スリットの幅（ピクセル）
            frame_skip: フレームスキップ数
        
        Returns:
            生成された画像
        """
        # スリットのY座標を計算
        slit_y = int(self.height * self.slit_position)
        slit_y = max(0, min(self.height - slit_width, slit_y))
        
        # 出力高さの決定
        frames_used = self.frame_count // frame_skip
        if self.output_width is None:
            output_height = frames_used * slit_width
        else:
            output_height = self.output_width

        # 出力画像の初期化
        output_image = np.zeros((output_height, self.width, 3), dtype=np.uint8)

        print(f"\n🎯 処理設定:")
        print(f"  スリット位置: Y={slit_y} (画像高さの{self.slit_position*100:.1f}%)")
        print(f"  スリット幅: {slit_width}px")
        print(f"  出力サイズ: {self.width}x{output_height}")

        # 各フレームを処理
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        output_y = 0

        with tqdm(total=self.frame_count, desc="フレーム処理中") as pbar:
            frame_idx = 0
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    break

                if frame_idx % frame_skip == 0 and output_y + slit_width <= output_height:
                    # スリット部分を抽出してそのまま書き込む
                    slit_data = frame[slit_y:slit_y+slit_width, :]
                    output_image[output_y:output_y+slit_width, :] = slit_data

                    output_y += slit_width
                
                frame_idx += 1
                pbar.update(1)
        
        self.cap.release()
        return output_image
    
    def draw_divider_lines(self, image: np.ndarray, interval: int,
                           color: tuple = (255, 255, 255), thickness: int = 1) -> np.ndarray:
        """出力画像に等間隔の縦線（または横線）を描画する"""
        result = image.copy()
        if self.orientation == 'vertical':
            h = result.shape[0]
            x = interval
            while x < result.shape[1]:
                cv2.line(result, (x, 0), (x, h - 1), color, thickness)
                x += interval
        else:
            w = result.shape[1]
            y = interval
            while y < result.shape[0]:
                cv2.line(result, (0, y), (w - 1, y), color, thickness)
                y += interval
        return result

    def process(self, slit_width: int = 1, frame_skip: int = 1,
                mirror: bool = False, line_interval: int = 0,
                line_color: tuple = (255, 255, 255),
                line_thickness: int = 1) -> np.ndarray:
        """メイン処理"""
        if self.orientation == 'vertical':
            result = self.process_vertical_slit(slit_width, frame_skip)
            if mirror:
                flipped = result[:, ::-1]
                result = np.concatenate([result, flipped], axis=1)
        else:
            result = self.process_horizontal_slit(slit_width, frame_skip)
            if mirror:
                flipped = result[::-1, :]
                result = np.concatenate([result, flipped], axis=0)
        if line_interval > 0:
            result = self.draw_divider_lines(result, line_interval, line_color, line_thickness)
        return result
    
    def create_preview_with_slit_line(self) -> np.ndarray:
        """スリット位置を表示したプレビュー画像を作成"""
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, self.frame_count // 2)
        ret, frame = self.cap.read()
        
        if ret:
            preview = frame.copy()
            
            if self.orientation == 'vertical':
                slit_x = int(self.width * self.slit_position)
                cv2.line(preview, (slit_x, 0), (slit_x, self.height), 
                        (0, 255, 0), 2)
                cv2.putText(preview, f"Slit Position: {self.slit_position*100:.1f}%", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, 
                           (0, 255, 0), 2)
            else:
                slit_y = int(self.height * self.slit_position)
                cv2.line(preview, (0, slit_y), (self.width, slit_y), 
                        (0, 255, 0), 2)
                cv2.putText(preview, f"Slit Position: {self.slit_position*100:.1f}%", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, 
                           (0, 255, 0), 2)
            
            return preview
        
        return None


def main():
    parser = argparse.ArgumentParser(
        description='スリットスキャン - ゴール写真効果',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # 基本的な使用（画面中央のスリット）
  python slit_scan_goal.py input.mp4
  
  # スリット位置を指定（画面の30%の位置）
  python slit_scan_goal.py input.mp4 -p 0.3
  
  # 横スリット（水平方向の動きに対応）
  python slit_scan_goal.py input.mp4 -o horizontal
  
  # スリット幅を広げて滑らかに
  python slit_scan_goal.py input.mp4 -w 3
  
  # フレームを間引いて処理を高速化
  python slit_scan_goal.py input.mp4 -s 2
  
  # 出力幅を指定
  python slit_scan_goal.py input.mp4 --output-width 1920
        """
    )
    
    parser.add_argument('video', help=f'入力動画ファイル名（input/ フォルダからの相対パスまたは絶対パス）')
    parser.add_argument('-p', '--position', type=float, default=0.5,
                       help='スリット位置 (0.0-1.0, デフォルト: 0.5=中央)')
    parser.add_argument('-w', '--slit-width', type=int, default=1,
                       help='スリット幅（ピクセル、デフォルト: 1）')
    parser.add_argument('-s', '--skip', type=int, default=1,
                       help='フレームスキップ数（デフォルト: 1=全フレーム）')
    parser.add_argument('-o', '--orientation', choices=['vertical', 'horizontal'],
                       default='vertical',
                       help='スリット方向（デフォルト: vertical）')
    parser.add_argument('--output-width', type=int, default=None,
                       help='出力画像の幅（Noneの場合はフレーム数と同じ）')
    parser.add_argument('--output', type=str, default=None,
                       help='出力ファイル名（デフォルト: 自動生成）')
    parser.add_argument('--mirror', action='store_true',
                       help='通常版と左右反転版を並べて出力')
    parser.add_argument('--line-interval', type=int, default=0,
                       help='区切り線の間隔（ピクセル、0=非表示）')
    parser.add_argument('--line-color', type=str, default='white',
                       choices=['white', 'black', 'red', 'green', 'blue'],
                       help='区切り線の色（デフォルト: white）')
    parser.add_argument('--line-thickness', type=int, default=1,
                       help='区切り線の太さ（ピクセル、デフォルト: 1）')
    parser.add_argument('--preview', action='store_true',
                       help='スリット位置のプレビュー画像を保存')
    
    args = parser.parse_args()
    
    # スリット位置の検証
    if not 0.0 <= args.position <= 1.0:
        parser.error("スリット位置は 0.0 から 1.0 の範囲で指定してください")
    
    # 入力ファイルのパス解決（絶対パスでなければ input/ を探す）
    video_path = Path(args.video)
    if not video_path.is_absolute() and not video_path.exists():
        video_path = INPUT_DIR / video_path

    # 出力ファイル名の生成
    if args.output is None:
        output_name = OUTPUT_DIR / f"{video_path.stem}_slitscan_{args.orientation}_p{int(args.position*100)}.jpg"
    else:
        out = Path(args.output)
        output_name = out if out.is_absolute() else OUTPUT_DIR / out

    # 処理実行
    processor = SlitScanProcessor(
        str(video_path),
        slit_position=args.position,
        output_width=args.output_width,
        orientation=args.orientation
    )
    
    # プレビュー保存
    if args.preview:
        preview = processor.create_preview_with_slit_line()
        if preview is not None:
            preview_name = OUTPUT_DIR / f"{video_path.stem}_preview.jpg"
            cv2.imwrite(str(preview_name), preview)
            print(f"✅ プレビュー保存: {preview_name}")
    
    # 線の色をBGRに変換
    color_map = {
        'white': (255, 255, 255),
        'black': (0, 0, 0),
        'red':   (0, 0, 255),
        'green': (0, 255, 0),
        'blue':  (255, 0, 0),
    }
    line_color = color_map[args.line_color]

    # スリットスキャン処理
    print("\n🚀 処理開始...")
    result = processor.process(
        slit_width=args.slit_width,
        frame_skip=args.skip,
        mirror=args.mirror,
        line_interval=args.line_interval,
        line_color=line_color,
        line_thickness=args.line_thickness,
    )
    
    # 結果を保存
    cv2.imwrite(str(output_name), result)
    print(f"\n✅ 完了！")
    print(f"📁 出力ファイル: {output_name}")
    print(f"📐 出力サイズ: {result.shape[1]}x{result.shape[0]}")


if __name__ == '__main__':
    main()
