# -*- coding: utf-8 -*-
"""sprite 切幀工具:banana3 生產迴圈的後製步。

輸入:banana3 生的大圖(兩個小人並排、#FF00FF 純底)。
輸出:192×96 兩幀 RGBA sheet(stand|walk),腳底貼 y94、各幀置中。
用法:
    python scripts/cut_sprite_sheet.py <src大圖> <out.png> [--anchor feet|head]
"""
import argparse
import math
import sys

from PIL import Image

THR = 70          # 距背景色視為前景
BG_KEY = (255, 0, 255)
FEET_Y = 95       # 腳底最後一列 = y94
HEAD_CX, HEAD_CY = 48, 26   # 頭心錨點


def dist(a, b):
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))


def find_segments(px, W, H):
    """逐欄前景統計 → 自動找出兩個人物區段。"""
    cols = []
    for x in range(W):
        n = sum(1 for y in range(0, H, 2) if dist(px[x, y], BG_KEY) > THR)
        cols.append(n)
    segs, s = [], None
    for x, n in enumerate(cols):
        if n > 2 and s is None:
            s = x
        if n <= 2 and s is not None:
            if x - s > 30:
                segs.append((s, x))
            s = None
    if s is not None and W - s > 30:
        segs.append((s, W))
    if len(segs) != 2:
        sys.exit(f"找到 {len(segs)} 個人物區段 {segs},預期 2 個——檢查來源圖")
    return segs


def bbox(px, W, H, x0, x1):
    mnx, mny, mxx, mxy = x1, H, x0, 0
    for y in range(H):
        for x in range(x0, x1):
            if dist(px[x, y], BG_KEY) > THR:
                mnx, mxx = min(mnx, x), max(mxx, x)
                mny, mxy = min(mny, y), max(mxy, y)
    return mnx, mny, mxx, mxy


def cut_frame(im, px, bb, s):
    crop = im.crop(bb).convert("RGBA")
    nw, nh = max(1, round(crop.width * s)), max(1, round(crop.height * s))
    crop = crop.resize((nw, nh), Image.LANCZOS)
    cp = crop.load()
    for y in range(nh):
        for x in range(nw):
            r, g, b, a = cp[x, y]
            if dist((r, g, b), BG_KEY) <= THR:
                cp[x, y] = (r, g, b, 0)
            elif a < 255:
                cp[x, y] = (r, g, b, 255)
    return crop, nw, nh


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--anchor", choices=["feet", "head"], default="feet",
                    help="feet=全身件(腳底 y94);head=頭部件(頭心 48,26)")
    ap.add_argument("--head-h", type=float, default=36.0,
                    help="head 模式目標高度(px),hair/hat 約 36")
    a = ap.parse_args()

    im = Image.open(a.src).convert("RGB")
    W, H = im.size
    px = im.load()
    segs = find_segments(px, W, H)
    b0 = bbox(px, W, H, *segs[0])
    src_h = b0[3] - b0[1]
    if a.anchor == "feet":
        s = 91.0 / src_h
    else:
        s = a.head_h / src_h

    sheet = Image.new("RGBA", (192, 96), (0, 0, 0, 0))
    for i, seg in enumerate(segs):
        bb = bbox(px, W, H, *seg)
        crop, nw, nh = cut_frame(im, px, bb, s)
        if a.anchor == "feet":
            fx, fy = i * 96 + (48 - nw // 2), FEET_Y - nh
        else:
            fx, fy = i * 96 + (HEAD_CX - nw // 2), HEAD_CY - nh // 2
        sheet.alpha_composite(crop, (fx, fy))
        print(f"frame{i}: {nw}x{nh} at ({fx},{fy})")

    sp = sheet.load()
    cov = lambda x0, x1, y: sum(1 for x in range(x0, x1) if sp[x, y][3] > 0)
    if a.anchor == "feet":
        feet = [cov(0, 96, y) for y in range(93, 96)]
        if feet[1] == 0:
            sys.exit("驗證失敗:腳底 y94 無像素")
        print("feet y93-95:", feet)
    mag = sum(1 for y in range(96) for x in range(192)
              if sp[x, y][3] > 0 and dist(sp[x, y][:3], BG_KEY) < 90)
    print(f"near-magenta: {mag}")

    sheet.save(a.out)
    print("saved", a.out)


if __name__ == "__main__":
    main()
