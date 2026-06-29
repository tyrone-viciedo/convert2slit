#!/usr/bin/env python3
"""
スリットスキャン - インタラクティブプレビューツール
マウスでスリット位置を調整しながらリアルタイムプレビュー
"""

import cv2
import numpy as np
from pathlib import Path
import argparse


class InteractiveSlitScan:
    """インタラクティブなスリットスキャンプレビュー"""
    
    def __init__(self, video_path: str, orientation: str = 'vertical'):
        self.video_path = Path(video_path)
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
        
        # 状態変数
        self.slit_position = 0.5
        self.slit_width = 1
        self.frame_skip = 1
        self.current_preview = None
        self.processing = False
        
        print(f"📹 動画情報: {self.width}x{self.height}, {self.fps}fps, {self.frame_count}フレーム")
    
    def mouse_callback(self, event, x, y, flags, param):
        """マウスイベントのコールバック"""
        if event == cv2.EVENT_MOUSEMOVE or event == cv2.EVENT_LBUTTONDOWN:
            if self.orientation == 'vertical':
                self.slit_position = x / self.width
            else:
                self.slit_position = y / self.height
            
            self.slit_position = max(0.0, min(1.0, self.slit_position))
    
    def generate_preview(self, sample_frames: int = 50) -> np.ndarray:
        """
        サンプルフレームからプレビューを生成
        
        Args:
            sample_frames: プレビューに使用するフレーム数
        """
        # フレームを均等にサンプリング
        frame_indices = np.linspace(0, self.frame_count - 1, 
                                   min(sample_frames, self.frame_count), 
                                   dtype=int)
        
        if self.orientation == 'vertical':
            slit_x = int(self.width * self.slit_position)
            preview = np.zeros((self.height, len(frame_indices), 3), dtype=np.uint8)
            
            for i, frame_idx in enumerate(frame_indices):
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = self.cap.read()
                if ret:
                    slit_data = frame[:, slit_x:slit_x+self.slit_width]
                    if self.slit_width == 1:
                        preview[:, i] = slit_data.squeeze()
                    else:
                        preview[:, i] = slit_data.mean(axis=1).astype(np.uint8)
        else:
            slit_y = int(self.height * self.slit_position)
            preview = np.zeros((len(frame_indices), self.width, 3), dtype=np.uint8)
            
            for i, frame_idx in enumerate(frame_indices):
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = self.cap.read()
                if ret:
                    slit_data = frame[slit_y:slit_y+self.slit_width, :]
                    if self.slit_width == 1:
                        preview[i, :] = slit_data.squeeze()
                    else:
                        preview[i, :] = slit_data.mean(axis=0).astype(np.uint8)
        
        return preview
    
    def create_display_frame(self) -> np.ndarray:
        """表示用のフレームを作成"""
        # 中間フレームを取得
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, self.frame_count // 2)
        ret, frame = self.cap.read()
        
        if not ret:
            return None
        
        # フレームをコピーしてスリット線を描画
        display = frame.copy()
        
        if self.orientation == 'vertical':
            slit_x = int(self.width * self.slit_position)
            # スリット線
            cv2.line(display, (slit_x, 0), (slit_x, self.height), 
                    (0, 255, 0), 2)
            # スリット幅の表示
            if self.slit_width > 1:
                cv2.line(display, (slit_x + self.slit_width, 0), 
                        (slit_x + self.slit_width, self.height), 
                        (0, 255, 0), 1)
        else:
            slit_y = int(self.height * self.slit_position)
            cv2.line(display, (0, slit_y), (self.width, slit_y), 
                    (0, 255, 0), 2)
            if self.slit_width > 1:
                cv2.line(display, (0, slit_y + self.slit_width), 
                        (self.width, slit_y + self.slit_width), 
                        (0, 255, 0), 1)
        
        # 情報テキスト
        info_text = [
            f"Slit Position: {self.slit_position:.3f}",
            f"Slit Width: {self.slit_width}px",
            f"Frame Skip: {self.frame_skip}",
            "",
            "[Controls]",
            "Mouse: スリット位置調整",
            "W/S: スリット幅 +/-",
            "A/D: フレームスキップ +/-",
            "P: プレビュー生成",
            "SPACE: フル処理実行",
            "Q: 終了"
        ]
        
        y = 30
        for text in info_text:
            cv2.putText(display, text, (10, y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, 
                       (0, 255, 0), 2)
            y += 25
        
        return display
    
    def run(self):
        """メインループ"""
        cv2.namedWindow('Slit Scan Preview')
        cv2.setMouseCallback('Slit Scan Preview', self.mouse_callback)
        
        print("\n🎮 インタラクティブモード")
        print("マウスでスリット位置を調整")
        print("P: プレビュー生成 | SPACE: フル処理 | Q: 終了")
        
        while True:
            display = self.create_display_frame()
            if display is None:
                break
            
            cv2.imshow('Slit Scan Preview', display)
            
            key = cv2.waitKey(30) & 0xFF
            
            if key == ord('q'):
                break
            elif key == ord('w'):
                self.slit_width = min(50, self.slit_width + 1)
                print(f"スリット幅: {self.slit_width}px")
            elif key == ord('s'):
                self.slit_width = max(1, self.slit_width - 1)
                print(f"スリット幅: {self.slit_width}px")
            elif key == ord('a'):
                self.frame_skip = max(1, self.frame_skip - 1)
                print(f"フレームスキップ: {self.frame_skip}")
            elif key == ord('d'):
                self.frame_skip = min(10, self.frame_skip + 1)
                print(f"フレームスキップ: {self.frame_skip}")
            elif key == ord('p'):
                print("プレビュー生成中...")
                preview = self.generate_preview(100)
                cv2.imshow('Preview Result', preview)
                print("プレビュー完了（別ウィンドウ）")
            elif key == ord(' '):
                print("\n🚀 フル処理を実行します...")
                self.execute_full_process()
        
        self.cap.release()
        cv2.destroyAllWindows()
    
    def execute_full_process(self):
        """現在の設定でフル処理を実行"""
        output_name = f"{self.video_path.stem}_slitscan_result.jpg"
        
        command = f"python3 slit_scan_goal.py '{self.video_path}' "
        command += f"-p {self.slit_position:.3f} "
        command += f"-w {self.slit_width} "
        command += f"-s {self.frame_skip} "
        command += f"-o {self.orientation} "
        command += f"--output {output_name}"
        
        print(f"\n実行コマンド:")
        print(command)
        print("\n別ターミナルで上記コマンドを実行してください")
        print(f"または、パラメータをメモして後で処理してください:")
        print(f"  位置: {self.slit_position:.3f}")
        print(f"  幅: {self.slit_width}px")
        print(f"  スキップ: {self.frame_skip}")


def main():
    parser = argparse.ArgumentParser(
        description='スリットスキャン - インタラクティブプレビュー'
    )
    parser.add_argument('video', help='入力動画ファイル')
    parser.add_argument('-o', '--orientation', 
                       choices=['vertical', 'horizontal'],
                       default='vertical',
                       help='スリット方向')
    
    args = parser.parse_args()
    
    tool = InteractiveSlitScan(args.video, args.orientation)
    tool.run()


if __name__ == '__main__':
    main()
