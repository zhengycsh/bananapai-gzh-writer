#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
media_manifest.py — 一手高清素材 SHA-256 去重、ffprobe 检验与溯源映射表生成器（V4.0 STEP 1）

用法：
    python scripts/media_manifest.py img1.png clip1.mp4 [--meta meta.json] [--out manifest.md]

meta.json 格式示例（可选）：
{
  "img1.png": {"url": "https://x.com/...", "claim": "官方发布 302.8 万浏览原帖"},
  "clip1.mp4": {"url": "https://youtube.com/...", "claim": "同题横评实拍原片"}
}
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_media(path: str) -> str:
    try:
        out = subprocess.check_output(
            [
                "ffprobe", "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=width,height,r_frame_rate",
                "-of", "json", path,
            ],
            stderr=subprocess.DEVNULL,
            text=True,
        )
        data = json.loads(out)
        streams = data.get("streams") or []
        if not streams:
            return "unknown"
        s = streams[0]
        w, h = s.get("width", "?"), s.get("height", "?")
        fps = s.get("r_frame_rate", "?")
        if isinstance(fps, str) and "/" in fps:
            num, den = fps.split("/", 1)
            fps = f"{float(num)/max(1.0, float(den)):.1f}fps"
        return f"{w}x{h} @ {fps}"
    except (FileNotFoundError, subprocess.CalledProcessError, ValueError):
        return "ffprobe_unavailable"


def main() -> None:
    ap = argparse.ArgumentParser(description="生成素材 SHA-256 去重与一手溯源表")
    ap.add_argument("files", nargs="+", help="本地图片/GIF/视频文件路径")
    ap.add_argument("--meta", default="", help="可选 meta.json（映射文件名 -> url/claim）")
    ap.add_argument("--out", default="", help="可选输出 Markdown 文件路径")
    args = ap.parse_args()

    meta = {}
    if args.meta and os.path.isfile(args.meta):
        with open(args.meta, encoding="utf-8") as f:
            meta = json.load(f)

    seen_hashes = {}
    rows = []
    dups = []

    for idx, path in enumerate(args.files, start=1):
        if not os.path.isfile(path):
            print(f"ERROR: 找不到素材 {path}")
            sys.exit(1)
        digest = sha256_file(path)
        if digest in seen_hashes:
            dups.append((path, seen_hashes[digest], digest[:12]))
            continue
        seen_hashes[digest] = path
        base = os.path.basename(path)
        info = meta.get(path) or meta.get(base) or {}
        size_mb = os.path.getsize(path) / (1024 * 1024)
        spec = probe_media(path)
        rows.append({
            "id": f"M{idx:02d}",
            "file": base,
            "size_mb": f"{size_mb:.2f} MB",
            "spec": spec,
            "sha256": digest[:12],
            "url": info.get("url", "待补一手URL"),
            "claim": info.get("claim", "待补对应论点"),
        })

    lines = [
        "| ID | 文件 | 规格 | 体积 | SHA-256 | 一手 URL | 对应论点 |",
        "| :---: | :--- | :--- | :---: | :---: | :--- | :--- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['id']} | `{r['file']}` | {r['spec']} | {r['size_mb']} | `{r['sha256']}` | {r['url']} | {r['claim']} |"
        )
    table = "\n".join(lines)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(table + "\n")
        print(f"[media_manifest] 已写入: {args.out}")
    else:
        print(table)

    if dups:
        print("\n[WARN] 检测到重复素材（已去重跳过）:")
        for dup_path, orig_path, short_h in dups:
            print(f"  - {dup_path} 与 {orig_path} 哈希相同 ({short_h})")
        sys.exit(1)


if __name__ == "__main__":
    main()
