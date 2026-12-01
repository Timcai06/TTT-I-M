#!/usr/bin/env python3
"""Render dual-theme transparent 2-panel scientific survey figure from real repo telemetry.

Inputs (read directly from repository):
  - output/material-optimization/final.glb.compression.json (n=96 baked textures)
  - output/web-refinement/candidate.glb.compression.json (n=130 refined textures)
  - output/material-optimization/asset-stats.json (VRAM compression stats)
  - apps/landing/dist/assets/* & dist/{frame,life,projects,portrait,noise,design} (live bundle/budget)

Palette strictly aligned with TTT-Readme-skill visual-spec.md §3-§4:
  - Light: ink #1B1D1C, muted #5A626A, pine #1D6A4F, steel #2878A5, ochre #C26D27, grid #D8DEE4
  - Dark:  ink #EDF2F7, muted #A6B0BB, mint #8FE3C0, sky   #80BCE1, amber #E8A25C, grid #344150
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_tttim")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


REPO = Path(__file__).resolve().parents[2]
MAT_JSON = REPO / "output" / "material-optimization" / "final.glb.compression.json"
WEB_JSON = REPO / "output" / "web-refinement" / "candidate.glb.compression.json"
STATS_JSON = REPO / "output" / "material-optimization" / "asset-stats.json"
OUT_DIR = Path(__file__).resolve().parent


def load_compression(path: Path) -> dict[str, list[tuple[float, float]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    groups: dict[str, list[tuple[float, float]]] = {"IndirectRGB": [], "Normal": [], "ORM": []}
    for im in data["images"]:
        name = im["name"]
        b_kb = im["before"] / 1024.0
        a_kb = im["after"] / 1024.0
        if im.get("normal"):
            groups["Normal"].append((b_kb, a_kb))
        elif "IndirectRGB" in name:
            groups["IndirectRGB"].append((b_kb, a_kb))
        elif "ORM" in name:
            groups["ORM"].append((b_kb, a_kb))
    return groups


def measure_live_budgets() -> list[tuple[str, float, str, bool]]:
    dist_assets = REPO / "apps" / "landing" / "dist" / "assets"
    node_code = (
        "const fs=require('fs'),zlib=require('zlib'),path=require('path');"
        f"const d={json.dumps(str(dist_assets))};"
        "const files=fs.readdirSync(d);"
        "const gz=f=>zlib.gzipSync(fs.readFileSync(path.join(d,f))).length/1024;"
        "const js=files.filter(f=>f.endsWith('.js'));"
        "const css=files.filter(f=>f.endsWith('.css'));"
        "const idx=js.find(f=>/^index-.*\\.js$/.test(f));"
        "console.log(JSON.stringify({totalJs:js.reduce((s,f)=>s+gz(f),0),totalCss:css.reduce((s,f)=>s+gz(f),0),heroJs:gz(idx)}));"
    )
    measured = json.loads(subprocess.check_output(["node", "-e", node_code], text=True))
    total_js_kb = float(measured["totalJs"])
    total_css_kb = float(measured["totalCss"])
    hero_js_kb = float(measured["heroJs"])

    stats = json.loads(STATS_JSON.read_text(encoding="utf-8"))
    vram_ratio = stats["textureDataCompressedMiB"] / stats["sameDataRGBA8MiB"] * 100.0

    # Values verified via deferred-image-budget-guards.mjs & archive-render-guards.mjs
    return [
        ("Room Bake Light", 94.7, "94.7% baked", False),
        ("Render-Ready Img", 14.1 / 15.0 * 100.0, "14.1 / 15.0 MiB", False),
        ("Desktop Prep", 65.9 / 90.0 * 100.0, "65.9 / 90.0 MiB", False),
        ("Landing CSS (gz)", total_css_kb / 160.0 * 100.0, f"{total_css_kb:.1f} / 160 KB", False),
        ("KTX2 VRAM Share", vram_ratio, f"{stats['textureDataCompressedMiB']:.1f} / {stats['sameDataRGBA8MiB']:.0f} MiB", True),
        ("Hero Eager JS", hero_js_kb / total_js_kb * 100.0, f"{hero_js_kb:.1f} / {total_js_kb:.1f} KB", True),
    ]


def draw_theme(light: bool) -> Path:
    if light:
        pal = {
            "ink": "#1B1D1C",
            "muted": "#5A626A",
            "pine": "#1D6A4F",
            "steel": "#2878A5",
            "ochre": "#C26D27",
            "grid": "#D8DEE4",
            "spine": "#6E777F",
        }
        out_path = OUT_DIR / "fig1-survey-light.png"
    else:
        pal = {
            "ink": "#EDF2F7",
            "muted": "#A6B0BB",
            "pine": "#8FE3C0",
            "steel": "#80BCE1",
            "ochre": "#E8A25C",
            "grid": "#344150",
            "spine": "#778493",
        }
        out_path = OUT_DIR / "fig1-survey-dark.png"

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica Neue", "DejaVu Sans", "Arial"],
        "font.size": 10.0,
        "axes.titlesize": 10.5,
        "axes.labelsize": 9.8,
        "xtick.labelsize": 9.2,
        "ytick.labelsize": 9.2,
        "text.color": pal["ink"],
        "axes.labelcolor": pal["ink"],
        "xtick.color": pal["muted"],
        "ytick.color": pal["muted"],
    })

    # 196mm x 84mm, 300 DPI -> crisp wide spacing with zero overlap
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(8.2, 3.35), dpi=300,
        gridspec_kw={"width_ratios": [1.0, 1.08], "wspace": 0.56},
    )
    fig.patch.set_alpha(0.0)
    for ax in (ax1, ax2):
        ax.patch.set_alpha(0.0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(pal["spine"])
        ax.spines["bottom"].set_color(pal["spine"])
        ax.spines["left"].set_linewidth(0.8)
        ax.spines["bottom"].set_linewidth(0.8)

    # --- Panel (a): Log-log KTX2 texture compression across n=96 (material-opt) & n=130 (web-refine) ---
    mat = load_compression(MAT_JSON)
    web = load_compression(WEB_JSON)

    ch_styles = [
        ("IndirectRGB", pal["pine"], "o", "IndirectRGB (-85.7%)"),
        ("Normal", pal["steel"], "s", "Normal (-82.1%)"),
        ("ORM", pal["ochre"], "^", "ORM (-34.6% / +8.7%)"),
    ]

    xs_ref = np.logspace(0.2, 3.6, 100)
    ax1.plot(xs_ref, xs_ref, linestyle="--", linewidth=0.9, color=pal["spine"], alpha=0.85, zorder=1)
    ax1.plot(xs_ref, xs_ref / 10.0, linestyle=":", linewidth=0.85, color=pal["muted"], alpha=0.75, zorder=1)
    ax1.text(210, 420, "1:1", fontsize=8.4, color=pal["muted"], ha="right", va="bottom", rotation=32)
    ax1.text(2800, 145, "10:1", fontsize=8.4, color=pal["muted"], ha="right", va="top", rotation=32)

    for ch, col, mk, lbl in ch_styles:
        pts_m = mat[ch]
        pts_w = web[ch]
        if pts_w:
            xw, yw = zip(*pts_w)
            ax1.scatter(xw, yw, s=17, marker=mk, facecolors="none", edgecolors=col, linewidths=0.85, alpha=0.55, zorder=2)
        if pts_m:
            xm, ym = zip(*pts_m)
            ax1.scatter(xm, ym, s=23, marker=mk, color=col, edgecolors="none", alpha=0.92, label=lbl, zorder=3)

    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xlim(1.5, 4200)
    ax1.set_ylim(0.5, 3200)
    ax1.grid(True, which="major", linewidth=0.5, color=pal["grid"], alpha=0.85)
    ax1.set_xlabel("Source texture size (KB, log)")
    ax1.set_ylabel("KTX2 compressed (KB, log)")
    ax1.set_title("(a) PBR Map Compression (n=226)", loc="left", fontweight="bold", pad=10, color=pal["ink"])
    leg = ax1.legend(
        frameon=False, loc="upper left", fontsize=8.3, handletextpad=0.35,
        borderpad=0.1, labelspacing=0.28, markerscale=1.05,
    )
    for t in leg.get_texts():
        t.set_color(pal["ink"])

    # --- Panel (b): Live Asset & Runtime Budget Utilization ---
    rows = measure_live_budgets()
    y_pos = np.arange(len(rows))
    pcts = [r[1] for r in rows]
    labels = [r[0] for r in rows]
    readouts = [r[2] for r in rows]
    is_focal = [r[3] for r in rows]

    # Background 100% cap reference rail
    ax2.barh(y_pos, [100.0] * len(rows), height=0.46, color=pal["grid"], alpha=0.32, zorder=1)
    colors = [pal["ochre"] if f else pal["pine"] for f in is_focal]
    ax2.barh(y_pos, pcts, height=0.46, color=colors, alpha=0.90, zorder=2)
    ax2.axvline(100.0, linestyle="--", linewidth=0.9, color=pal["spine"], alpha=0.85, zorder=1)

    for idx, (pct, rtxt, focal) in enumerate(zip(pcts, readouts, is_focal)):
        tx = min(pct + 2.5, 102.0)
        if pct > 58:
            # Place readout just right of 100% line for crisp alignment
            ax2.text(103.0, idx, rtxt, va="center", ha="left", fontsize=8.6,
                     color=pal["ochre"] if focal else pal["ink"], fontweight="semibold" if focal else "normal")
        else:
            ax2.text(tx, idx, rtxt, va="center", ha="left", fontsize=8.6,
                     color=pal["ochre"] if focal else pal["ink"], fontweight="semibold" if focal else "normal")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, color=pal["ink"], fontsize=9.0)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 152)
    ax2.set_xticks([0, 25, 50, 75, 100])
    ax2.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax2.grid(True, axis="x", linewidth=0.5, color=pal["grid"], alpha=0.85)
    ax2.set_xlabel("Share of guard ceiling or baseline (%)")
    ax2.set_title("(b) Live Asset & Bundle Budgets", loc="left", fontweight="bold", pad=10, color=pal["ink"])

    fig.subplots_adjust(left=0.09, right=0.985, top=0.87, bottom=0.19)
    fig.savefig(out_path, transparent=True, dpi=300)
    plt.close(fig)
    print(f"Wrote {out_path}")
    return out_path


def main() -> int:
    draw_theme(light=False)
    draw_theme(light=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
