#!/usr/bin/env python3
"""og.png 再生成スクリプト（哲学マップ専用）

data.json の実データ（ノード／エッジ）から力学レイアウトでネットワークを描き、
現行デザイン（問いの灯火／思想と哲学の関連地図／タレスからフーコーまで）を踏襲して
1200x630 の og.png を生成する。規模表記は data.json から自動で拾うため、
データが増えてもこのスクリプトを再実行するだけで数字が追随する。

使い方: python3 tools/make_og.py
前提: pillow, numpy / Noto Serif CJK・Noto Sans CJK フォント
"""
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 630
BG = (7, 10, 20)
GOLD = (232, 163, 61)
GOLD_LIGHT = (255, 209, 102)
TEXT = (240, 238, 232)
SUB = (200, 198, 210)
FOOT = (150, 148, 165)


def font(kind, size):
    def find(pat):
        out = subprocess.run(["fc-match", "-f", "%{file}", pat],
                             capture_output=True, text=True).stdout.strip()
        return out
    if kind == "serif":
        path = find(f"Noto Serif CJK JP:weight=200:size={size}")
    else:
        path = find(f"Noto Sans CJK JP:size={size}")
    return ImageFont.truetype(path, size)


def main():
    data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    nodes = data["nodes"]
    edges = data["edges"]
    palette = data["palette"]["groups"]
    n_nodes, n_edges = len(nodes), len(edges)
    print(f"data: {n_nodes} nodes, {n_edges} edges")

    ids = [n["id"] for n in nodes]
    idx = {nid: i for i, nid in enumerate(ids)}
    deg = np.zeros(len(ids))
    pairs = []
    for e in edges:
        s, t = idx[e["s"]], idx[e["t"]]
        pairs.append((s, t))
        deg[s] += 1
        deg[t] += 1

    # --- 力学レイアウト (Fruchterman-Reingold, numpy) ---
    rng = np.random.default_rng(42)
    area_w, area_h = 560.0, 560.0
    pos = rng.random((len(ids), 2)) * [area_w, area_h]
    k = math.sqrt(area_w * area_h / len(ids)) * 0.9
    temp = area_w / 8
    iters = 600
    E = np.array(pairs)
    for it in range(iters):
        delta = pos[:, None, :] - pos[None, :, :]
        dist = np.linalg.norm(delta, axis=2) + 1e-6
        rep = (k * k / dist)
        np.fill_diagonal(rep, 0)
        disp = np.einsum("ij,ijk->ik", rep, delta / dist[:, :, None])
        # 引力（エッジ）
        dvec = pos[E[:, 0]] - pos[E[:, 1]]
        dlen = np.linalg.norm(dvec, axis=1) + 1e-6
        force = (dlen ** 2 / k)
        fvec = (dvec / dlen[:, None]) * force[:, None]
        np.add.at(disp, E[:, 0], -fvec)
        np.add.at(disp, E[:, 1], fvec)
        # 中心へ弱く引く（外れ値の飛び出し防止）
        center = np.array([area_w / 2, area_h / 2])
        disp += (center - pos) * 0.012
        step = np.linalg.norm(disp, axis=1) + 1e-6
        pos += (disp / step[:, None]) * np.minimum(step, temp)[:, None]
        temp = max(temp * 0.97, 1.0)

    # レイアウト結果を右側エリアへ正規化して収める（外れ値に引っ張られないよう
    # パーセンタイルで範囲を決め、はみ出しは端へ寄せる）
    lo = np.percentile(pos, 1, axis=0)
    hi = np.percentile(pos, 99, axis=0)
    span = np.where(hi - lo == 0, 1, hi - lo)
    pos = np.clip((pos - lo) / span, 0, 1)
    pos[:, 0] = 615 + pos[:, 0] * 570
    pos[:, 1] = 5 + pos[:, 1] * 600

    img = Image.new("RGB", (W, H), BG)
    # 星屑
    star = Image.new("RGB", (W, H), BG)
    sd = ImageDraw.Draw(star)
    rnd = random.Random(7)
    for _ in range(260):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        b = rnd.randint(28, 80)
        sd.point((x, y), fill=(b, b, int(b * 1.15)))
    img = Image.blend(img, star, 0.9)
    draw = ImageDraw.Draw(img, "RGBA")

    # エッジ
    for s, t in pairs:
        x1, y1 = pos[s]
        x2, y2 = pos[t]
        draw.line((x1, y1, x2, y2), fill=(200, 200, 220, 46), width=1)

    # ノード（グロー付き）
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i, n in enumerate(nodes):
        c = palette.get(n["group"], "#cccccc")
        col = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5))
        r = 2.2 + min(deg[i], 14) * 0.55
        x, y = pos[i]
        gd.ellipse((x - r * 2.6, y - r * 2.6, x + r * 2.6, y + r * 2.6), fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    img = Image.fromarray(np.clip(np.asarray(img, dtype=int) +
                                  (np.asarray(glow, dtype=int) // 3), 0, 255).astype("uint8"))
    draw = ImageDraw.Draw(img, "RGBA")
    for i, n in enumerate(nodes):
        c = palette.get(n["group"], "#cccccc")
        col = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5))
        r = 2.2 + min(deg[i], 14) * 0.55
        x, y = pos[i]
        draw.ellipse((x - r, y - r, x + r, y + r), fill=col + (235,))

    # --- 左テキスト ---
    d = ImageDraw.Draw(img, "RGBA")
    amber = (245, 166, 35)
    d.ellipse((52, 96, 84, 128), fill=amber)
    d.ellipse((63, 107, 73, 117), fill=(255, 205, 110))
    d.text((100, 94), "問いの灯火", font=font("sans", 34), fill=(245, 178, 80))
    d.line((54, 168, 566, 168), fill=GOLD + (200,), width=2)

    f_title = font("serif", 108)
    d.text((50, 196), "思想と哲学の", font=f_title, fill=TEXT)
    d.text((50, 318), "関連地図", font=f_title, fill=TEXT)
    d.text((54, 452), "タレスからフーコーまで、問いの系譜をたどる",
           font=font("sans", 27), fill=SUB)

    label = f"{n_nodes} ノード ・ {n_edges} エッジ"
    f_badge = font("sans", 26)
    tw = d.textlength(label, font=f_badge)
    bx, by = 54, 506
    d.rounded_rectangle((bx, by, bx + tw + 44, by + 46), radius=23,
                        outline=GOLD_LIGHT + (255,), width=2)
    d.text((bx + 22, by + 8), label, font=f_badge, fill=GOLD_LIGHT)

    d.text((54, 578), "西洋古代 ・ 中世 ・ 近世 ・ 近代 ・ 現代 ／ インド ・ 中国 ・ 日本",
           font=font("sans", 20), fill=FOOT)

    out = ROOT / "og.png"
    img.save(out)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    sys.exit(main())
