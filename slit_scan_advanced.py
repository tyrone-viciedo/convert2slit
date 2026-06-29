#!/usr/bin/env python3
"""
スリットスキャン - 高度な効果
複数スリット、動的位置、カラーエフェクトなど
"""

import cv2
import numpy as np
from pathlib import Path
import argparse
from tqdm import tqdm
from typing import Callable


class AdvancedSlitScan:
    """高度なスリットスキャン処理"""
    
    def __init__(self, video_path: str):
        self.video_path = Path(video_path)
        self.cap = cv2.VideoCapture(str(video_path))
        
        if not self.cap.isOpened():
            raise ValueError(f"動画を開けません: {video_path}")
        
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    def dynamic_slit_position(self, effect_type: str = 'wave') -> np.ndarray:
        """
        動的なスリット位置（時間とともにスリット位置が変化）
        
        Args:
            effect_type: 'wave', 'zigzag', 'spiral'など
        """
        output_width = self.frame_count
        output_image = np.zeros((self.height, output_width, 3), dtype=np.uint8)
        
        print(f"🌊 動的スリット効果: {effect_type}")
        
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        
        with tqdm(total=self.frame_count, desc="処理中") as pbar:
            for frame_idx in range(self.frame_count):
                ret, frame = self.cap.read()
                if not ret:
                    break
                
                # 効果に応じてスリット位置を計算
                if effect_type == 'wave':
                    # 正弦波
                    t = frame_idx / self.frame_count
                    slit_pos = 0.5 + 0.3 * np.sin(2 * np.pi * t * 3)
                elif effect_type == 'zigzag':
                    # ジグザグ
                    t = (frame_idx % 100) / 100
                    slit_pos = t if (frame_idx // 100) % 2 == 0 else 1 - t
                elif effect_type == 'spiral':
                    # スパイラル
                    t = frame_idx / self.frame_count
                    slit_pos = (0.5 + 0.4 * np.cos(2 * np.pi * t * 5)) % 1.0
                else:
                    slit_pos = 0.5
                
                slit_x = int(self.width * slit_pos)
                slit_x = max(0, min(self.width - 1, slit_x))
                
                # スリットを抽出
                output_image[:, frame_idx] = frame[:, slit_x]
                pbar.update(1)
        
        self.cap.release()
        return output_image
    
    def multi_slit(self, num_slits: int = 3) -> np.ndarray:
        """
        複数のスリットを使用
        
        Args:
            num_slits: スリットの数
        """
        # スリット位置を均等に配置
        slit_positions = np.linspace(0.2, 0.8, num_slits)
        
        output_width = self.frame_count * num_slits
        output_image = np.zeros((self.height, output_width, 3), dtype=np.uint8)
        
        print(f"🔄 マルチスリット: {num_slits}本")
        print(f"  位置: {[f'{p:.2f}' for p in slit_positions]}")
        
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        
        with tqdm(total=self.frame_count, desc="処理中") as pbar:
            for frame_idx in range(self.frame_count):
                ret, frame = self.cap.read()
                if not ret:
                    break
                
                # 各スリットを処理
                for slit_idx, slit_pos in enumerate(slit_positions):
                    slit_x = int(self.width * slit_pos)
                    output_x = frame_idx * num_slits + slit_idx
                    output_image[:, output_x] = frame[:, slit_x]
                
                pbar.update(1)
        
        self.cap.release()
        return output_image
    
    def time_displacement(self, displacement_map: Callable = None) -> np.ndarray:
        """
        時間変位マップを使用したスリットスキャン
        各行で異なる時間のフレームを使用
        
        Args:
            displacement_map: y座標 -> 時間オフセット のマッピング関数
        """
        if displacement_map is None:
            # デフォルト: 下に行くほど過去のフレームを使用
            def displacement_map(y, height):
                return int((y / height) * 30)  # 最大30フレームの遅延
        
        output_image = np.zeros((self.height, self.frame_count, 3), dtype=np.uint8)
        slit_x = self.width // 2
        
        print("⏰ 時間変位マップ処理")
        
        # 全フレームを読み込み（メモリに注意）
        frames = []
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        
        print("フレーム読み込み中...")
        with tqdm(total=self.frame_count) as pbar:
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    break
                frames.append(frame[:, slit_x])
                pbar.update(1)
        
        print("時間変位処理中...")
        with tqdm(total=len(frames)) as pbar:
            for t in range(len(frames)):
                for y in range(self.height):
                    # この行の時間オフセットを計算
                    offset = displacement_map(y, self.height)
                    source_t = max(0, t - offset)
                    
                    output_image[y, t] = frames[source_t][y]
                
                pbar.update(1)
        
        self.cap.release()
        return output_image
    
    def color_effect(self, base_image: np.ndarray, 
                     effect: str = 'rainbow') -> np.ndarray:
        """
        カラーエフェクトを適用
        
        Args:
            base_image: 入力画像
            effect: 'rainbow', 'heatmap', 'vintage'など
        """
        if effect == 'rainbow':
            # 虹色グラデーション
            hsv = cv2.cvtColor(base_image, cv2.COLOR_BGR2HSV).astype(float)
            for x in range(base_image.shape[1]):
                hue_shift = (x / base_image.shape[1]) * 180
                hsv[:, x, 0] = (hsv[:, x, 0] + hue_shift) % 180
            return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
        
        elif effect == 'heatmap':
            # ヒートマップ風
            gray = cv2.cvtColor(base_image, cv2.COLOR_BGR2GRAY)
            return cv2.applyColorMap(gray, cv2.COLORMAP_JET)
        
        elif effect == 'vintage':
            # ヴィンテージ風
            result = base_image.copy().astype(float)
            result[:, :, 0] *= 0.9  # 青を減らす
            result[:, :, 1] *= 1.0
            result[:, :, 2] *= 1.1  # 赤を増やす
            result = np.clip(result, 0, 255)
            return result.astype(np.uint8)
        
        return base_image
    
    def edge_detection_slit(self) -> np.ndarray:
        """
        エッジ検出を組み合わせたスリットスキャン
        動きが大きい部分を自動検出してスリット位置を決定
        """
        output_image = np.zeros((self.height, self.frame_count, 3), dtype=np.uint8)
        
        print("🎯 エッジ検出ベーススリットスキャン")
        
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        prev_frame = None
        
        with tqdm(total=self.frame_count, desc="処理中") as pbar:
            for frame_idx in range(self.frame_count):
                ret, frame = self.cap.read()
                if not ret:
                    break
                
                if prev_frame is not None:
                    # フレーム間差分を計算
                    diff = cv2.absdiff(frame, prev_frame)
                    diff_gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
                    
                    # 各列の動き量を計算
                    motion_per_column = diff_gray.sum(axis=0)
                    
                    # 最も動きが大きい列を選択
                    slit_x = np.argmax(motion_per_column)
                else:
                    slit_x = self.width // 2
                
                output_image[:, frame_idx] = frame[:, slit_x]
                prev_frame = frame.copy()
                pbar.update(1)
        
        self.cap.release()
        return output_image


def main():
    parser = argparse.ArgumentParser(
        description='スリットスキャン - 高度な効果',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # 動的スリット位置（波）
  python slit_scan_advanced.py input.mp4 -m dynamic -e wave
  
  # マルチスリット（3本）
  python slit_scan_advanced.py input.mp4 -m multi -n 3
  
  # 時間変位マップ
  python slit_scan_advanced.py input.mp4 -m time-displacement
  
  # エッジ検出ベース
  python slit_scan_advanced.py input.mp4 -m edge
  
  # カラーエフェクト付き
  python slit_scan_advanced.py input.mp4 -m dynamic --color-effect rainbow
        """
    )
    
    parser.add_argument('video', help='入力動画ファイル')
    parser.add_argument('-m', '--mode', 
                       choices=['dynamic', 'multi', 'time-displacement', 'edge'],
                       default='dynamic',
                       help='処理モード')
    parser.add_argument('-e', '--effect', 
                       choices=['wave', 'zigzag', 'spiral'],
                       default='wave',
                       help='動的モードの効果タイプ')
    parser.add_argument('-n', '--num-slits', type=int, default=3,
                       help='マルチスリットモードのスリット数')
    parser.add_argument('--color-effect', 
                       choices=['none', 'rainbow', 'heatmap', 'vintage'],
                       default='none',
                       help='カラーエフェクト')
    parser.add_argument('--output', type=str, default=None,
                       help='出力ファイル名')
    
    args = parser.parse_args()
    
    # 出力ファイル名
    if args.output is None:
        video_path = Path(args.video)
        output_name = f"{video_path.stem}_advanced_{args.mode}.jpg"
    else:
        output_name = args.output
    
    # 処理実行
    processor = AdvancedSlitScan(args.video)
    
    print("\n🚀 高度な処理開始...")
    
    if args.mode == 'dynamic':
        result = processor.dynamic_slit_position(args.effect)
    elif args.mode == 'multi':
        result = processor.multi_slit(args.num_slits)
    elif args.mode == 'time-displacement':
        result = processor.time_displacement()
    elif args.mode == 'edge':
        result = processor.edge_detection_slit()
    
    # カラーエフェクト適用
    if args.color_effect != 'none':
        print(f"\n🎨 カラーエフェクト適用: {args.color_effect}")
        result = processor.color_effect(result, args.color_effect)
    
    # 保存
    cv2.imwrite(output_name, result)
    print(f"\n✅ 完了！")
    print(f"📁 出力: {output_name}")
    print(f"📐 サイズ: {result.shape[1]}x{result.shape[0]}")


if __name__ == '__main__':
    main()
