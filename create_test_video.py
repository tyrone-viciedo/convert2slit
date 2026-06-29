#!/usr/bin/env python3
"""
テスト用サンプル動画生成
スリットスキャンの動作確認用に簡単な動画を生成
"""

import cv2
import numpy as np
from pathlib import Path
import argparse


def create_test_video(output_path: str, video_type: str = 'simple',
                      width: int = 1920, height: int = 1080,
                      fps: int = 60, duration: int = 5):
    """
    テスト用動画を生成
    
    Args:
        output_path: 出力動画のパス
        video_type: 'simple', 'multi', 'gradient', 'runner'
        width: 動画の幅
        height: 動画の高さ
        fps: フレームレート
        duration: 動画の長さ（秒）
    """
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    total_frames = fps * duration
    
    print(f"📹 {video_type} タイプの動画を生成中...")
    print(f"   サイズ: {width}x{height}")
    print(f"   FPS: {fps}")
    print(f"   時間: {duration}秒 ({total_frames}フレーム)")
    
    for frame_idx in range(total_frames):
        t = frame_idx / total_frames
        
        if video_type == 'simple':
            # シンプル: 色付きの円が左から右に移動
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            frame[:, :] = (30, 30, 30)  # 暗い背景
            
            # 移動する円
            x = int(width * t)
            y = height // 2
            cv2.circle(frame, (x, y), 50, (0, 255, 255), -1)
            
        elif video_type == 'multi':
            # 複数の物体が異なる速度で移動
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            frame[:, :] = (20, 20, 20)
            
            # 3つの異なる速度の円
            for i, (speed, color) in enumerate([
                (1.0, (255, 0, 0)),    # 青
                (0.7, (0, 255, 0)),    # 緑
                (1.3, (0, 0, 255)),    # 赤
            ]):
                x = int((width * t * speed) % width)
                y = height // 4 * (i + 1)
                cv2.circle(frame, (x, y), 40, color, -1)
        
        elif video_type == 'gradient':
            # グラデーション背景 + 移動する縦線
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            
            # 背景グラデーション
            for x in range(width):
                color_val = int(255 * (x / width))
                frame[:, x] = (color_val, 100, 255 - color_val)
            
            # 移動する白い縦線
            line_x = int(width * t)
            cv2.line(frame, (line_x, 0), (line_x, height), (255, 255, 255), 5)
        
        elif video_type == 'runner':
            # ランナー風（棒人間が走る）
            frame = np.ones((height, width, 3), dtype=np.uint8) * 200  # 明るい背景
            
            # ゴールライン（縦線）
            goal_x = width // 2
            cv2.line(frame, (goal_x, 0), (goal_x, height), (0, 0, 0), 3)
            cv2.putText(frame, "GOAL", (goal_x - 40, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
            
            # 走るランナー（簡易的な棒人間）
            runner_x = int(width * 0.1 + width * 0.8 * t)
            runner_y = height // 2
            
            # 頭
            cv2.circle(frame, (runner_x, runner_y - 60), 20, (0, 0, 255), -1)
            # 体
            cv2.line(frame, (runner_x, runner_y - 40), (runner_x, runner_y + 20), 
                    (0, 0, 255), 5)
            # 腕（動き）
            arm_angle = np.sin(frame_idx * 0.3) * 30
            arm_x = int(runner_x + arm_angle)
            cv2.line(frame, (runner_x, runner_y - 30), (arm_x, runner_y), 
                    (0, 0, 255), 4)
            # 脚（動き）
            leg_angle = np.sin(frame_idx * 0.3 + np.pi) * 40
            leg_x = int(runner_x + leg_angle)
            cv2.line(frame, (runner_x, runner_y + 20), (leg_x, runner_y + 60), 
                    (0, 0, 255), 5)
            
            # フレーム番号表示
            cv2.putText(frame, f"Frame: {frame_idx}", (20, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        
        elif video_type == 'color-wave':
            # カラフルな波が横切る
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            
            for y in range(height):
                for x in range(width):
                    # 時間と空間で変化する色
                    hue = ((x / width + t) * 180) % 180
                    sat = 255
                    val = 255 if abs(x - width * t) < 100 else 150
                    
                    hsv = np.uint8([[[hue, sat, val]]])
                    bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
                    frame[y, x] = bgr[0, 0]
        
        else:
            # デフォルト: simple
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            x = int(width * t)
            cv2.circle(frame, (x, height // 2), 50, (0, 255, 255), -1)
        
        out.write(frame)
        
        # プログレス表示
        if (frame_idx + 1) % fps == 0:
            print(f"  {frame_idx + 1}/{total_frames} フレーム完了 ({(frame_idx+1)/total_frames*100:.1f}%)")
    
    out.release()
    print(f"\n✅ 動画生成完了: {output_path}")
    print(f"\n次のコマンドでスリットスキャンを試せます:")
    print(f"  python3 slit_scan_goal.py {output_path}")
    print(f"  python3 slit_scan_interactive.py {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='テスト用サンプル動画生成',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
動画タイプ:
  simple        - シンプルな円が左から右に移動
  multi         - 3つの円が異なる速度で移動
  gradient      - グラデーション背景 + 移動する線
  runner        - ランナー風（棒人間が走る）
  color-wave    - カラフルな波

使用例:
  # ランナー動画（5秒、60fps）
  python3 create_test_video.py -t runner -d 5
  
  # マルチオブジェクト（10秒、30fps）
  python3 create_test_video.py -t multi -d 10 --fps 30
  
  # カスタムサイズ（1280x720、3秒）
  python3 create_test_video.py -t simple -w 1280 -h 720 -d 3
        """
    )
    
    parser.add_argument('-t', '--type', 
                       choices=['simple', 'multi', 'gradient', 'runner', 'color-wave'],
                       default='runner',
                       help='動画タイプ（デフォルト: runner）')
    parser.add_argument('-o', '--output', default='test_video.mp4',
                       help='出力ファイル名（デフォルト: test_video.mp4）')
    parser.add_argument('-w', '--width', type=int, default=1920,
                       help='動画の幅（デフォルト: 1920）')
    parser.add_argument('-H', '--height', type=int, default=1080,
                       help='動画の高さ（デフォルト: 1080）')
    parser.add_argument('--fps', type=int, default=60,
                       help='フレームレート（デフォルト: 60）')
    parser.add_argument('-d', '--duration', type=int, default=5,
                       help='動画の長さ（秒、デフォルト: 5）')
    
    args = parser.parse_args()
    
    create_test_video(
        args.output,
        video_type=args.type,
        width=args.width,
        height=args.height,
        fps=args.fps,
        duration=args.duration
    )
    
    print("\n📝 推奨される次のステップ:")
    print("1. 生成された動画でスリットスキャンを試す:")
    print(f"   python3 slit_scan_goal.py {args.output} -p 0.5 --preview")
    print("\n2. インタラクティブツールで最適な位置を探す:")
    print(f"   python3 slit_scan_interactive.py {args.output}")
    print("\n3. 高度な効果を試す:")
    print(f"   python3 slit_scan_advanced.py {args.output} -m dynamic -e wave")


if __name__ == '__main__':
    main()
