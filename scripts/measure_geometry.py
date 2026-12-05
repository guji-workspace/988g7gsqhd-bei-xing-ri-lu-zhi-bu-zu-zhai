# -*- coding: utf-8 -*-
"""量筒子页的版框与界行几何：版框四沿、全高竖线位置、列距、版心位置。

`books/bxgb.yaml` 里的 `pitch_prior` / `expected_cols` / 框内范围都出自这里，
左右分页要用的版心定位线索也靠它。产物写 `reports/bxgb/geometry.json`。

    python scripts/measure_geometry.py [--pages 3-56]

口径：
- 二值化门槛固定 192（这批扫描是暖色纸转灰度，正文墨远低于此）；
- 版框上下沿 = 整行墨 > 0.45×页宽 的行段，取最上与最下；
- 全高竖线 = 框内（上下各内缩 30px）整列墨 > 0.80×框高 的列段，含版框左右沿与界行；
- 列距 = 相邻全高竖线中心距的中位数（只取 100～140px 的那些，排除版心与版框）。
"""
from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
elif hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

WS = Path(__file__).resolve().parent.parent
SCANS = WS / "data_full" / "bxgb_scan"
OUT = WS / "reports" / "bxgb"
THR = 192


def runs(mask: np.ndarray, minlen: int = 1) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    s: int | None = None
    for i, v in enumerate(mask):
        if v and s is None:
            s = i
        elif not v and s is not None:
            if i - s >= minlen:
                out.append((s, i - 1))
            s = None
    if s is not None and len(mask) - s >= minlen:
        out.append((s, len(mask) - 1))
    return out


def measure(path: Path) -> dict:
    a = np.asarray(Image.open(path).convert("L"))
    H, W = a.shape
    ink = a < THR
    rec: dict = {"w": W, "h": H, "ink": round(float(ink.mean()), 4)}

    # ⚠️ 不能直接取「第一段宽墨行段」当上框：有 4 页（33/37/44/51）扫描时上缘
    # 带一条整幅的暗边，就在 y=0~3，比真版框还宽。排掉贴着页边 40px 以内的行段。
    rr = [r for r in runs(ink.sum(axis=1) > 0.45 * W, minlen=3)
          if r[0] > 40 and r[1] < H - 40]
    if not rr or rr[-1][0] - rr[0][1] < 800:
        rec["frame"] = None
        return rec
    ytop, ybot = rr[0][1], rr[-1][0]
    rec["frame_y"] = [int(ytop), int(ybot)]

    band = ink[ytop + 30:ybot - 30, :]
    h = band.shape[0]
    cr = [r for r in runs(band.sum(axis=0) > 0.80 * h, minlen=2)]
    cen = [int((s + e) // 2) for s, e in cr]
    rec["vlines"] = cen
    if len(cen) < 3:
        rec["frame_x"] = None
        return rec
    rec["frame_x"] = [cen[0], cen[-1]]
    gaps = np.diff(cen)
    col_gaps = [int(g) for g in gaps if 100 <= g <= 140]
    rec["col_gaps"] = col_gaps
    rec["pitch_median"] = float(np.median(col_gaps)) if col_gaps else None
    # 版心：中间一带里明显窄于列距的相邻间距对
    mid_lo, mid_hi = cen[0] + 0.35 * (cen[-1] - cen[0]), cen[0] + 0.65 * (cen[-1] - cen[0])
    narrow = [(int(cen[i]), int(g)) for i, g in enumerate(gaps)
              if g < 95 and mid_lo <= cen[i] <= mid_hi]
    rec["center_candidates"] = narrow
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", default="3-56")
    args = ap.parse_args()

    sel: list[int] = []
    for part in args.pages.split(","):
        a, _, b = part.partition("-")
        sel.extend(range(int(a), int(b or a) + 1))

    recs = {}
    for p in sel:
        f = SCANS / f"{p}.png"
        if not f.exists():
            continue
        recs[p] = measure(f)

    pitches = [r["pitch_median"] for r in recs.values() if r.get("pitch_median")]
    fx = [r["frame_x"] for r in recs.values() if r.get("frame_x")]
    fy = [r["frame_y"] for r in recs.values() if r.get("frame_y")]
    summary = {
        "n_pages": len(recs),
        "n_with_frame": len(fx),
        "pitch_median": round(float(np.median(pitches)), 2) if pitches else None,
        "pitch_p10_p90": [round(float(np.percentile(pitches, 10)), 1),
                          round(float(np.percentile(pitches, 90)), 1)] if pitches else None,
        "frame_x_median": [int(np.median([f[0] for f in fx])), int(np.median([f[1] for f in fx]))] if fx else None,
        "frame_y_median": [int(np.median([f[0] for f in fy])), int(np.median([f[1] for f in fy]))] if fy else None,
        "pages_without_frame": [p for p, r in recs.items() if not r.get("frame_x")],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "geometry.json").write_text(
        json.dumps({"summary": summary, "pages": recs}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("→", OUT / "geometry.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
