#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gif_compress.py — 两遍 FFmpeg 1.0x 原速高清 GIF 压制脚本（V4.0 STEP 4）

默认值严格对齐 SOP V4.0：
- 保持 1.0x 原生倍速
- palettegen（96–128 色，stats_mode=diff）
- paletteuse（bayer 抖动，diff_mode=rectangle）
- 宽 440–480px，8–10fps，flags=lanczos
- 目标单张体积 0.7–1.1 MB

用法：
    python scripts/gif_compress.py input.mp4 output.gif --start 00:00:05 --duration 2.5 --width 460 --fps 9 --colors 112
"""

import argparse
import os
import subprocess
import sys
import tempfile


def main() -> None:
    ap = argparse.ArgumentParser(description="两遍 FFmpeg 压制 1.0x 原速高清 GIF")
    ap.add_argument("input", help="输入视频路径")
    ap.add_argument("output", help="输出 GIF 路径")
    ap.add_argument("--start", default="00:00:00", help="起始时间（如 00:00:05）")
    ap.add_argument("--duration", type=float, default=2.5, help="截取时长秒数（建议 2–3s）")
    ap.add_argument("--width", type=int, default=460, help="宽度像素（建议 440–480）")
    ap.add_argument("--fps", type=int, default=9, help="帧率（建议 8–10）")
    ap.add_argument("--colors", type=int, default=112, help="调色板颜色数（建议 96–128）")
    args = ap.parse_args()

    if not os.path.isfile(args.input):
        print(f"ERROR: 找不到输入视频 {args.input}")
        sys.exit(1)

    colors = max(64, min(256, args.colors))
    vf_base = f"fps={args.fps},scale={args.width}:-1:flags=lanczos"

    with tempfile.TemporaryDirectory() as tmp:
        palette = os.path.join(tmp, "palette.png")
        cmd1 = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-ss", str(args.start), "-t", str(args.duration),
            "-i", args.input,
            "-vf", f"{vf_base},palettegen=max_colors={colors}:stats_mode=diff",
            palette,
        ]
        cmd2 = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-ss", str(args.start), "-t", str(args.duration),
            "-i", args.input, "-i", palette,
            "-lavfi", f"{vf_base} [x]; [x][1:v] paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle",
            args.output,
        ]
        try:
            subprocess.run(cmd1, check=True)
            subprocess.run(cmd2, check=True)
        except FileNotFoundError:
            print("ERROR: 本机未找到 ffmpeg，请先安装并加入 PATH。")
            sys.exit(1)
        except subprocess.CalledProcessError as exc:
            print(f"ERROR: ffmpeg 执行失败（返回码 {exc.returncode}）")
            sys.exit(1)

    size_mb = os.path.getsize(args.output) / (1024 * 1024)
    print(f"[gif_compress] 已生成: {args.output}")
    print(f"  参数: 1.0x 原速 ｜ {args.width}px ｜ {args.fps}fps ｜ {colors} 色 ｜ {args.duration}s")
    print(f"  体积: {size_mb:.2f} MB（SOP 推荐 0.70–1.10 MB）")
    if size_mb > 1.10:
        print("  [WARN] 超过 1.10 MB，建议微调 --duration / --fps / --width / --colors")
    elif size_mb < 0.70:
        print("  [INFO] 小于 0.70 MB，如画面细节充足可直接保留")


if __name__ == "__main__":
    main()
