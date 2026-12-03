from __future__ import annotations

from pathlib import Path
import json
import collections

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

UAS_DIR = Path(r"d:\Semester 5\Big Data\UAS")
FIG_DIR = UAS_DIR / "Figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def build_downs_curve() -> None:
    """Conceptual 5-stage Issue Attention Cycle curve (Downs, 1972) in clean Indonesian."""
    fig, ax = plt.subplots(figsize=(6.4, 3.7), dpi=300)

    x = np.linspace(0, 10, 400)
    # Smooth realistic attention curve: low baseline -> steep surge at x=3.2 -> gradual stepped decline -> steady post-problem plateau
    y = (
        0.08
        + 0.86 * np.exp(-((x - 3.3) ** 2) / (2 * 0.65 ** 2)) * (x <= 3.3)
        + 0.86 * np.exp(-(x - 3.3) / 1.95) * (x > 3.3)
        + 0.10 * np.exp(-((x - 5.2) ** 2) / (2 * 0.7 ** 2))
    )
    y = np.clip(y, 0.05, 0.96)

    # Shaded stage zones
    zones = [
        (0.0, 2.0, "#F1F5F9", "1. Pra-Masalah"),
        (2.0, 4.1, "#FEF2F2", "2. Lonjakan Pemicu"),
        (4.1, 6.2, "#FFFBEB", "3. Sadar Biaya"),
        (6.2, 8.2, "#EFF6FF", "4. Minat Menurun"),
        (8.2, 10.0, "#ECFDF5", "5. Pasca-Masalah"),
    ]
    for x0, x1, col, _ in zones:
        ax.axvspan(x0, x1, color=col, alpha=0.85, zorder=0)

    ax.fill_between(x, 0, y, color="#1D4ED8", alpha=0.12, zorder=1)
    ax.plot(x, y, color="#1B3B6F", linewidth=2.6, zorder=2)

    # Stage markers on curve
    pts = [
        (1.0, "1", "Pra-Masalah\n(Masih sepi)", (1.0, 0.25), "#475569"),
        (3.3, "2", "Kemunculan Tajam\n(Puncak viral)", (3.3, 1.07), "#B91C1C"),
        (5.1, "3", "Sadar Dampak\n& Kerumitan", (5.2, 0.74), "#B45309"),
        (7.1, "4", "Penurunan Minat\n(Mulai jenuh)", (7.1, 0.46), "#0369A1"),
        (9.1, "5", "Pasca-Masalah\n(Arsip / reda)", (9.1, 0.31), "#0F766E"),
    ]

    for px, num, lbl, (tx, ty), col in pts:
        py = float(np.interp(px, x, y))
        ax.scatter([px], [py], s=70, color=col, edgecolors="white", linewidth=1.6, zorder=4)
        ax.annotate(
            lbl,
            xy=(px, py),
            xytext=(tx, ty),
            ha="center",
            va="center",
            fontsize=7.8,
            fontweight="bold",
            color=col,
            arrowprops=dict(arrowstyle="-", color=col, lw=0.9, shrinkA=2, shrinkB=4),
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor=col, lw=0.8, alpha=0.95),
            zorder=5,
        )

    ax.set_xlim(0, 10)
    ax.set_ylim(0, 1.24)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("Urutan Waktu Berjalannya Isu", fontsize=9, fontweight="bold", color="#334155", labelpad=6)
    ax.set_ylabel("Intensitas Perhatian Publik", fontsize=9, fontweight="bold", color="#334155", labelpad=6)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("bottom", "left"):
        ax.spines[sp].set_color("#94A3B8")
        ax.spines[sp].set_linewidth(1.0)

    ax.set_title("Model Siklus Atensi Anthony Downs (1972)", fontsize=10.5, fontweight="bold", color="#0F172A", pad=10)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "ppt_downs_curve.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def _draw_box(ax, x, y, w, h, title, body, fc="#FFFFFF", ec="#CBD5E1", title_col="#0F172A",
              header_fc=None, title_sz=9.5, body_sz=8.4, lw=1.3, hdr_h=0.13):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.0,rounding_size=0.022",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2
    )
    ax.add_patch(box)
    if header_fc:
        hdr = FancyBboxPatch(
            (x, y + h - hdr_h), w, hdr_h,
            boxstyle="round,pad=0.0,rounding_size=0.022",
            facecolor=header_fc, edgecolor="none", zorder=3
        )
        ax.add_patch(hdr)
        # Flatten bottom corners of header strip
        flat = patches.Rectangle((x, y + h - hdr_h), w, hdr_h * 0.45, facecolor=header_fc, edgecolor="none", zorder=3)
        ax.add_patch(flat)
        ax.text(x + w / 2, y + h - hdr_h / 2, title, ha="center", va="center",
                fontsize=title_sz, fontweight="bold", color="white", zorder=4)
        ax.text(x + w / 2, y + (h - hdr_h) / 2, body, ha="center", va="center",
                fontsize=body_sz, color="#1E293B", linespacing=1.42, zorder=4)
    else:
        ax.text(x + w / 2, y + h * 0.68, title, ha="center", va="center",
                fontsize=title_sz, fontweight="bold", color=title_col, zorder=4)
        ax.text(x + w / 2, y + h * 0.30, body, ha="center", va="center",
                fontsize=body_sz, color="#475569", linespacing=1.35, zorder=4)


def _draw_arrow(ax, x1, y1, x2, y2, col="#64748B", rad=0.0):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>,head_length=6.5,head_width=4.0",
        color=col, linewidth=1.8, zorder=5
    )
    ax.add_patch(arr)


def build_crawl_mechanism() -> None:
    """Visual workflow diagram of how JinwooCrawl gathered the 5 raw JSON files (58,549 rows)."""
    fig, ax = plt.subplots(figsize=(11.8, 3.75), dpi=300)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    # Stage 1: Input Keyword via React/FastAPI
    _draw_box(
        ax, 0.010, 0.20, 0.185, 0.60,
        "1. Input Aplikasi\n(jinwoo-crawl)",
        "Antarmuka React +\nFastAPI (/api/scrape)\n\n5 kata kunci dijalankan\nbertahap pada rentang\nwaktu 5 tahun terakhir",
        fc="#EFF6FF", ec="#3B82F6", header_fc="#1B3B6F", title_sz=9.0, body_sz=8.2, hdr_h=0.145
    )

    # Stage 2A: YouTube Data API v3
    _draw_box(
        ax, 0.235, 0.53, 0.295, 0.44,
        "2A. YouTube Data API v3 (youtube_api)",
        "• search.list: maks 500 video per topik\n"
        "• videos.list: ambil views, likes, commentCount\n"
        "• commentThreads.list (8 thread paralel):\n"
        "  tarik komentar publik -> 49.997 baris",
        fc="#FFF7ED", ec="#F97316", header_fc="#C2410C", title_sz=9.0, body_sz=8.0, hdr_h=0.115
    )

    # Stage 2B: GDELT + Portal Berita ID
    _draw_box(
        ax, 0.235, 0.03, 0.295, 0.44,
        "2B. Agregasi Berita (modul gdelt)",
        "• GDELT 2.0 Master GKG & DOC API\n"
        "• Arsip Detik.com (dipecah per tahun)\n"
        "• Kompas.com, AntaraNews & RSS media ID\n"
        "• Menjaring total 8.552 artikel berita",
        fc="#F0FDF4", ec="#22C55E", header_fc="#0F766E", title_sz=9.0, body_sz=8.0, hdr_h=0.115
    )

    # Stage 3: Quality Gate & Temporary MongoDB
    _draw_box(
        ax, 0.570, 0.18, 0.210, 0.64,
        "3. Saring & Simpan\nSementara",
        "• Hapus komentar judol/spam\n"
        "  (is_spam_or_judol)\n"
        "• Deduplikasi canonical_url\n"
        "  & content_hash MD5\n"
        "• Simpan ke MongoDB lalu\n"
        "  ekspor per kata kunci",
        fc="#F8FAFC", ec="#64748B", header_fc="#334155", title_sz=9.0, body_sz=8.1, hdr_h=0.145
    )

    # Stage 4: 5 Separate JSON Datasets
    _draw_box(
        ax, 0.820, 0.08, 0.170, 0.84,
        "4. Lima File JSON\n(58.549 Baris)",
        "• karhutla:\n  17.369 baris\n"
        "• Peng. Gibran:\n  10.735 baris\n"
        "• GTA VI:\n  10.227 baris\n"
        "• Prabowo disadap:\n  10.206 baris\n"
        "• Jen-Hsun Huang:\n  10.012 baris",
        fc="#FEFCE8", ec="#D97706", header_fc="#B45309", title_sz=9.0, body_sz=8.0, hdr_h=0.145
    )

    # Arrows connecting stages
    _draw_arrow(ax, 0.197, 0.56, 0.233, 0.72, col="#C2410C")
    _draw_arrow(ax, 0.197, 0.44, 0.233, 0.28, col="#0F766E")
    _draw_arrow(ax, 0.532, 0.72, 0.568, 0.56, col="#475569")
    _draw_arrow(ax, 0.532, 0.28, 0.568, 0.44, col="#475569")
    _draw_arrow(ax, 0.782, 0.50, 0.818, 0.50, col="#B45309")

    plt.tight_layout(pad=0.25)
    fig.savefig(FIG_DIR / "ppt_crawl_mechanism.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def build_unify_40k() -> None:
    """Stacked comparison of the 5 raw JSON files (58,549) -> unified balanced 40,000 dataset."""
    topics = ["karhutla", "Pengunduran\nGibran", "GTA VI", "Prabowo\ndisadap", "Jen-Hsun\nHuang"]
    # Exact verified counts from Dataset/*.json
    raw_news = np.array([7369, 737, 228, 206, 12])
    raw_vid = np.array([500, 498, 451, 495, 492])
    raw_cmt = np.array([9500, 9500, 9548, 9505, 9508])
    raw_tot = raw_news + raw_vid + raw_cmt  # [17369, 10735, 10227, 10206, 10012] = 58549

    # Exact verified counts from uas_dataset_40k.json
    fin_news = np.array([4000, 737, 228, 205, 12])
    fin_vid = np.array([500, 498, 451, 494, 492])
    fin_cmt = np.array([3500, 6765, 7321, 7301, 7496])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.9, 4.45), dpi=300, sharey=True)
    y = np.arange(len(topics))[::-1]
    h = 0.56

    c_news = "#1B3B6F"
    c_vid = "#E08E26"
    c_cmt = "#0F766E"

    # Left: Raw 5 files
    ax1.barh(y, raw_news, height=h, color=c_news, label="Artikel Berita")
    ax1.barh(y, raw_vid, left=raw_news, height=h, color=c_vid, label="Video YouTube")
    ax1.barh(y, raw_cmt, left=raw_news + raw_vid, height=h, color=c_cmt, label="Komentar YouTube")
    for yi, tot, nw, vd, cm in zip(y, raw_tot, raw_news, raw_vid, raw_cmt):
        ax1.text(tot + 300, yi, f"{tot:,}".replace(",", "."), va="center", ha="left", fontsize=8.5, fontweight="bold", color="#1E293B")
        if nw >= 2000:
            ax1.text(nw / 2, yi, f"{nw:,}".replace(",", "."), va="center", ha="center", fontsize=7.6, fontweight="bold", color="white")
        ax1.text(nw + vd + cm / 2, yi, f"{cm:,}".replace(",", "."), va="center", ha="center", fontsize=7.5, fontweight="bold", color="white")
    ax1.set_yticks(y)
    ax1.set_yticklabels(topics, fontsize=8.8, fontweight="bold", color="#0F172A")
    ax1.set_xlim(0, 21500)
    ax1.set_xlabel("Jumlah Baris Mentah", fontsize=8.5, color="#334155")
    ax1.set_title("Sebelum Disatukan (5 File = 58.549)", fontsize=9.8, fontweight="bold", color="#0F172A", pad=8)
    ax1.grid(True, axis="x", linestyle="--", alpha=0.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right: Balanced 40,000
    ax2.barh(y, fin_news, height=h, color=c_news, label="Artikel Berita")
    ax2.barh(y, fin_vid, left=fin_news, height=h, color=c_vid, label="Video YouTube")
    ax2.barh(y, fin_cmt, left=fin_news + fin_vid, height=h, color=c_cmt, label="Komentar YouTube")
    ax2.axvline(8000, color="#B91C1C", linestyle="--", linewidth=1.2, alpha=0.8)
    for yi, nw, vd, cm in zip(y, fin_news, fin_vid, fin_cmt):
        ax2.text(8280, yi, "8.000", va="center", ha="left", fontsize=8.5, fontweight="bold", color="#0F766E")
        if nw >= 1200:
            ax2.text(nw / 2, yi, f"{nw:,}".replace(",", "."), va="center", ha="center", fontsize=7.6, fontweight="bold", color="white")
        ax2.text(nw + vd + cm / 2, yi, f"{cm:,}".replace(",", "."), va="center", ha="center", fontsize=7.6, fontweight="bold", color="white")
    ax2.set_xlim(0, 10800)
    ax2.set_xlabel("Jumlah Baris Terkurasi", fontsize=8.5, color="#334155")
    ax2.set_title("Sesudah Stratified Sampling (40.000)", fontsize=9.8, fontweight="bold", color="#0F766E", pad=8)
    ax2.grid(True, axis="x", linestyle="--", alpha=0.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.5, bbox_to_anchor=(0.53, -0.02))
    plt.tight_layout(rect=[0, 0.06, 1, 1], w_pad=1.6)
    fig.savefig(FIG_DIR / "ppt_unify_40k.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def build_architecture_diagram() -> None:
    """Beginner-friendly 4-layer architecture diagram for Slide 6."""
    fig, ax = plt.subplots(figsize=(11.8, 2.95), dpi=300)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    boxes = [
        (0.010, "#1B3B6F", "#EFF6FF", "#3B82F6",
         "1. Sumber Dataset (NDJSON)",
         "uas_dataset_40k.json\nUkuran 46,5 MB (40.000 baris)\nHasil kurasi YouTube + Berita"),
        (0.262, "#0369A1", "#F0F9FF", "#0EA5E9",
         "2. Hadoop HDFS (Gudang File)",
         "NameNode + 2 DataNode (1,97 TB)\nSimpan di /user/bigdata/uas/raw\nTahan gangguan & terdistribusi"),
        (0.514, "#B45309", "#FFFBEB", "#F59E0B",
         "3. Apache Spark (Otak Olah)",
         "Spark SQL + Spark MLlib\nlocal[4], driver-memory 1280m\nSimpan 3 output Parquet ke HDFS"),
        (0.766, "#0F766E", "#ECFDF5", "#10B981",
         "4. MongoDB (Lapisan Baca)",
         "Database uas_bigdata\n5 ringkasan isu + 250 prediksi\nSiap diakses aplikasi / dasbor"),
    ]

    for idx, (bx, hdr_c, fill_c, edge_c, title, body) in enumerate(boxes):
        _draw_box(ax, bx, 0.14, 0.220, 0.80, title, body, fc=fill_c, ec=edge_c, header_fc=hdr_c, title_sz=9.0, body_sz=8.2, hdr_h=0.175)
        if idx < 3:
            _draw_arrow(ax, bx + 0.222, 0.54, bx + 0.260, 0.54, col="#475569")

    # Docker foundation bar across bottom
    dock = FancyBboxPatch(
        (0.010, 0.015), 0.976, 0.085,
        boxstyle="round,pad=0.0,rounding_size=0.015",
        facecolor="#0F172A", edgecolor="none", zorder=2
    )
    ax.add_patch(dock)
    ax.text(
        0.498, 0.057,
        "Fondasi Infrastruktur: Docker Engine 29.8.0 (WSL2, 8 vCPU, 3,45 GiB RAM) — Menjalankan 11 Kontainer Terintegrasi",
        ha="center", va="center", fontsize=8.5, fontweight="bold", color="white", zorder=3
    )

    plt.tight_layout(pad=0.2)
    fig.savefig(FIG_DIR / "ppt_architecture.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def build_active_days_explainer() -> None:
    """Visual explainer comparing Total Active Days vs Oct-Nov 2026 Viral Days & Archive Share."""
    topics = ["karhutla", "Jen-Hsun Huang", "Pengunduran Gibran", "GTA VI", "Prabowo disadap"]
    total_days = [744, 474, 219, 152, 42]
    q4_days = [57, 56, 45, 52, 35]
    q4_pct = [59.5, 81.8, 89.2, 96.7, 99.9]
    pre_pct = [40.5, 18.2, 10.8, 3.3, 0.1]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 3.65), dpi=300, sharey=True, gridspec_kw={"width_ratios": [1.05, 1.0]})
    y = np.arange(len(topics))[::-1]
    h = 0.36

    # Panel A: Active Days Count
    b1 = ax1.barh(y + h / 2, total_days, height=h, color="#1B3B6F", label="Total Hari Aktif (2021-2026)")
    b2 = ax1.barh(y - h / 2, q4_days, height=h, color="#E08E26", label="Hari Aktif Gelombang Okt-Nov 2026")
    for rect, val in zip(b1, total_days):
        ax1.text(val + 12, rect.get_y() + rect.get_height() / 2, f"{val} hr", va="center", fontsize=8.3, fontweight="bold", color="#1B3B6F")
    for rect, val in zip(b2, q4_days):
        ax1.text(val + 12, rect.get_y() + rect.get_height() / 2, f"{val} hr", va="center", fontsize=8.3, fontweight="bold", color="#B45309")

    ax1.set_yticks(y)
    ax1.set_yticklabels(topics, fontsize=9.2, fontweight="bold", color="#0F172A")
    ax1.set_xlim(0, 860)
    ax1.set_xlabel("Jumlah Tanggal Unik (COUNT DISTINCT pub_date)", fontsize=8.6, color="#334155")
    ax1.set_title("(a) Mengapa Angka 'Hari Aktif' Bisa Tinggi?", fontsize=10.0, fontweight="bold", color="#0F172A", pad=8)
    ax1.grid(True, axis="x", linestyle="--", alpha=0.5)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2, fontsize=7.8, frameon=True, facecolor="#F8FAFC")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel B: Composition of Records (Oct-Nov 2026 vs Archive < Oct 2026)
    ax2.barh(y, q4_pct, height=0.54, color="#0F766E", label="Rekaman Okt-Nov 2026 (Gelombang Baru)")
    ax2.barh(y, pre_pct, left=q4_pct, height=0.54, color="#94A3B8", label="Rekaman Arsip (< Okt 2026)")
    for yi, qp, pp in zip(y, q4_pct, pre_pct):
        ax2.text(qp / 2, yi, f"{qp:.1f}%".replace(".", ","), va="center", ha="center", fontsize=8.3, fontweight="bold", color="white")
        if pp >= 15.0:
            ax2.text(qp + pp / 2, yi, f"{pp:.1f}%".replace(".", ","), va="center", ha="center", fontsize=8.1, fontweight="bold", color="#0F172A")
        else:
            ax2.text(101.8, yi, f"Arsip {pp:.1f}%".replace(".", ","), va="center", ha="left", fontsize=7.8, fontweight="bold", color="#475569")

    ax2.set_xlim(0, 124)
    ax2.set_xlabel("Proporsi Rekaman per Topik (%)", fontsize=8.6, color="#334155")
    ax2.set_title("(b) Porsi Gelombang Okt-Nov 2026 vs Arsip Lama", fontsize=10.0, fontweight="bold", color="#0F172A", pad=8)
    ax2.grid(True, axis="x", linestyle="--", alpha=0.5)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2, fontsize=7.8, frameon=True, facecolor="#F8FAFC")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout(w_pad=2.2)
    fig.savefig(FIG_DIR / "ppt_active_days_explainer.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    build_downs_curve()
    build_crawl_mechanism()
    build_unify_40k()
    build_architecture_diagram()
    build_active_days_explainer()
    print("Generated all 5 custom PPT diagrams in Figures/:")
    for p in sorted(FIG_DIR.glob("ppt_*.png")):
        print(f"  - {p.name} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
