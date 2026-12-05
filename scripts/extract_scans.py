# -*- coding: utf-8 -*-
"""把两卷 PDF 里内嵌的 JPEG2000 原图抽成 `data_full/bxgb_scan/<扫描页>.png`。

**为什么不用 `guji import-pdf`**：那条命令走 MuPDF 渲染，不带 `--dpi` 时按页框
1:1 出图——这两个 PDF 的页框是 672×562 pt，而内嵌图像是 2801×2343 px，
渲染出来只有原始分辨率的 1/4.17，一个字身从 71px 缩到 17px，Step3 没法切。
这里直接 `extract_image` 取内嵌码流，拿原生分辨率。

**卷一 p16 的坏码流**：该页 JPEG2000 裸码流共 25 个 tile-part，最后一个的数据
不全（OpenCV 报 `Stream too short / Failed to decode tile 25/25`，MuPDF 直接
给一张全白图、还 exit 0——**静默坏页**）。抢救办法是在最后一个 SOT 标记处截断、
补上 EOC，解出前 24 个 tile；丢掉的那块落在**版框外的右下角白边**，
20 列正文一列不缺。已目视核对。

页号：卷一 → 扫描页 1–38，卷二 → 扫描页 39–56。**扫描页 = 筒子页（整版）**，
每张含两个半叶，还要再走一次左右分页才是逻辑页（见 books/bxgb.yaml）。

    python scripts/extract_scans.py            # 幂等，已存在的页跳过
    python scripts/extract_scans.py --force
"""
from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

import cv2
import fitz
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
elif hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

WS = Path(__file__).resolve().parent.parent
OUT = WS / "data_full" / "bxgb_scan"
PDFS = [
    ("NLC403-312001066864-15647_北行日錄_卷一.pdf", 1),    # 38 页 → 扫描页 1–38
    ("NLC403-312001066864-15646_北行日錄_卷二.pdf", 39),   # 18 页 → 扫描页 39–56
]


def salvage_jpx(raw: bytes) -> bytes:
    """码流尾部 tile 残缺时，在最后一个 SOT 处截断并补 EOC。"""
    sots = []
    i = 0
    while i < len(raw) - 1:
        if raw[i] == 0xFF and raw[i + 1] == 0x90:          # SOT
            lsot = int.from_bytes(raw[i + 2:i + 4], "big")
            sots.append(i)
            i += 2 + lsot
            continue
        i += 1
    if not sots:
        return raw
    return raw[:sots[-1]] + b"\xff\xd9"


def decode(raw: bytes, tmp: Path) -> tuple[np.ndarray | None, bool]:
    """解 JPX 码流 → 灰度图；返回 (图, 是否走了抢救路径)。"""
    tmp.write_bytes(raw)
    img = cv2.imread(str(tmp), cv2.IMREAD_UNCHANGED)
    salvaged = False
    if img is None:
        tmp.write_bytes(salvage_jpx(raw))
        img = cv2.imread(str(tmp), cv2.IMREAD_UNCHANGED)
        salvaged = True
    if img is None:
        return None, salvaged
    if img.ndim == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return img, salvaged


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "_tmp.jp2"
    n_new = n_skip = 0
    problems: list[str] = []

    for name, first in PDFS:
        pdf = WS / "source" / name
        doc = fitz.open(pdf)
        for i in range(doc.page_count):
            scan_no = first + i
            dst = OUT / f"{scan_no}.png"
            if dst.exists() and not args.force:
                n_skip += 1
                continue
            xrefs = doc[i].get_images(full=True)
            if len(xrefs) != 1:
                problems.append(f"扫描页 {scan_no}：内嵌图 {len(xrefs)} 张，预期 1")
                continue
            raw = doc.extract_image(xrefs[0][0])["image"]
            img, salvaged = decode(raw, tmp)
            if img is None:
                problems.append(f"扫描页 {scan_no}：JPX 解不开，抢救也失败")
                continue
            ink = float((img < 192).mean())
            if ink < 0.002 or ink > 0.98:
                problems.append(f"扫描页 {scan_no}：墨占比 {ink:.4f}，疑似空页/坏页")
            if salvaged:
                print(f"  扫描页 {scan_no}：码流残缺，已截断末 tile 抢救（{img.shape[1]}×{img.shape[0]}，墨 {ink:.3f}）")
            cv2.imwrite(str(dst), img)
            n_new += 1
        doc.close()

    tmp.unlink(missing_ok=True)
    print(f"抽出 {n_new} 页，跳过 {n_skip} 页 → {OUT}")
    for p in problems:
        print("  ⚠️ " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
