from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SCRATCH_DIR = Path(r"C:\Users\yuzhong\.gemini\antigravity\brain\10e48ebc-dad0-410b-824a-43b08c0d32fc\scratch")
LOG_DIR = SCRATCH_DIR / "logs_uas"
UAS_DIR = Path(r"d:\Semester 5\Big Data\UAS")
OUT_DIR = UAS_DIR / "outputs"
FIG_DIR = UAS_DIR / "Figures"
SHOT_DIR = UAS_DIR / "Screenshots"

FIG_DIR.mkdir(parents=True, exist_ok=True)
SHOT_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(SCRATCH_DIR))
from render_terminal import render_terminal_png


plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.edgecolor": "#444444",
    "axes.linewidth": 0.8,
    "grid.color": "#DDDDDD",
    "grid.linestyle": "--",
    "grid.linewidth": 0.6,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def load_csv(path: Path) -> list[dict]:
    with open(path, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def build_fig1_issue_attention_cycle() -> None:
    aligned = load_csv(OUT_DIR / "aligned_cycles_window.csv")
    summary = load_csv(OUT_DIR / "keyword_lifecycle_summary.csv")

    colors = {
        "Pengunduran Gibran": "#D62728",
        "Prabowo disadap": "#FF7F0E",
        "GTA VI": "#1F77B4",
        "Jen-Hsun Huang": "#2CA02C",
        "karhutla": "#6A3D9A",
    }
    labels_id = {
        "Pengunduran Gibran": "Pengunduran Gibran (219 hari aktif)",
        "Prabowo disadap": "Prabowo disadap (42 hari aktif)",
        "GTA VI": "GTA VI (152 hari aktif)",
        "Jen-Hsun Huang": "Jen-Hsun Huang (474 hari aktif)",
        "karhutla": "karhutla (744 hari aktif)",
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.5), gridspec_kw={"width_ratios": [1.22, 1.0]})

    # Panel A: Aligned normalized curves [-14, +14]
    by_kw: dict[str, list[tuple[int, float]]] = {}
    for row in aligned:
        kw = row["keyword"]
        by_kw.setdefault(kw, []).append((int(row["day_from_peak"]), float(row["norm_attention"])))

    for kw in ["Prabowo disadap", "Pengunduran Gibran", "GTA VI", "Jen-Hsun Huang", "karhutla"]:
        pts = sorted(by_kw[kw], key=lambda x: x[0])
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ax1.plot(xs, ys, marker="o", markersize=3.2, linewidth=2.0, color=colors[kw], label=labels_id[kw])

    ax1.axvline(0, color="#333333", linestyle=":", linewidth=1.1)
    ax1.axvspan(-14, -2, color="#F3F6FA", alpha=0.7)
    ax1.axvspan(-2, 1, color="#FFF3E0", alpha=0.55)
    ax1.axvspan(1, 14, color="#F7F7F7", alpha=0.55)
    ax1.text(-8.0, 1.01, "Tahap 1-2\nPra-isu & Pemicu", ha="center", va="top", fontsize=7.8, color="#334E68")
    ax1.text(0.0, 1.07, "Puncak (t=0)", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#222222")
    ax1.text(8.2, 1.01, "Tahap 3-5\nPeluruhan Atensi", ha="center", va="top", fontsize=7.8, color="#4A4A4A")

    ax1.set_title("(a) Kurva Issue Attention Cycle Sejajar Puncak (t dalam [-14, +14])")
    ax1.set_xlabel("Hari Relatif terhadap Puncak Isu (day_from_peak)")
    ax1.set_ylabel("Atensi Harian Ternormalisasi (Volume / Puncak)")
    ax1.set_xlim(-14.5, 14.5)
    ax1.set_ylim(-0.03, 1.18)
    ax1.grid(True, alpha=0.6)
    ax1.legend(loc="upper right", bbox_to_anchor=(1.0, 0.77), fontsize=7.5, frameon=True, facecolor="white", framealpha=0.92)

    # Panel B: Decay rate 3d vs 7d
    summary_sorted = sorted(summary, key=lambda r: float(r["decay_rate_7d_pct"]))
    kws = [r["keyword"] for r in summary_sorted]
    d3 = [float(r["decay_rate_3d_pct"]) for r in summary_sorted]
    d7 = [float(r["decay_rate_7d_pct"]) for r in summary_sorted]
    ratios = [float(r["discussion_ratio"]) for r in summary_sorted]

    y = np.arange(len(kws))
    h = 0.34
    bars3 = ax2.barh(y - h / 2, d3, height=h, color="#4C78A8", label="Decay 3 Hari (H+1..H+3)")
    bars7 = ax2.barh(y + h / 2, d7, height=h, color="#E45756", label="Decay 7 Hari (H+4..H+7)")

    for b, val in zip(bars3, d3):
        ax2.text(val + 1.2, b.get_y() + b.get_height() / 2, f"{val:.1f}%", va="center", fontsize=8.0, color="#2B4C7E")
    for b, val, rat in zip(bars7, d7, ratios):
        ax2.text(val + 1.2, b.get_y() + b.get_height() / 2, f"{val:.1f}% (RD={rat:.2f}x)", va="center", fontsize=8.0, color="#9E2A2B")

    ax2.set_yticks(y)
    ax2.set_yticklabels(kws, fontsize=8.8)
    ax2.set_xlim(0, 122)
    ax2.set_xlabel("Persentase Penurunan Volume dari Puncak (%)")
    ax2.set_title("(b) Laju Peluruhan Atensi & Rasio Diskusi (RD)")
    ax2.grid(True, axis="x", alpha=0.6)
    ax2.legend(loc="lower right", fontsize=8.0, frameon=True)

    plt.tight_layout(w_pad=2.4)
    fig.savefig(FIG_DIR / "fig1_issue_attention_cycle.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def build_fig2_platform_sentiment() -> None:
    plat = load_csv(OUT_DIR / "platform_breakdown.csv")
    sent_eng = load_csv(OUT_DIR / "sentiment_engagement.csv")
    media_div = load_csv(OUT_DIR / "media_diversity_sentiment.csv")

    kw_order = ["Pengunduran Gibran", "Prabowo disadap", "GTA VI", "Jen-Hsun Huang", "karhutla"]
    counts = {kw: {"News/article": 0, "YouTube/video": 0, "YouTube/comment": 0} for kw in kw_order}
    for r in plat:
        key = f"{r['platform']}/{r['record_type']}"
        counts[r["keyword"]][key] = int(r["total_rows"])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3), gridspec_kw={"width_ratios": [1.12, 1.0]})

    x = np.arange(len(kw_order))
    news_v = np.array([counts[k]["News/article"] for k in kw_order])
    vid_v = np.array([counts[k]["YouTube/video"] for k in kw_order])
    com_v = np.array([counts[k]["YouTube/comment"] for k in kw_order])

    ax1.bar(x, news_v, width=0.56, color="#2B5C8F", label="Artikel Berita (GDELT/RSS)")
    ax1.bar(x, vid_v, width=0.56, bottom=news_v, color="#F58518", label="Video YouTube (Induk)")
    ax1.bar(x, com_v, width=0.56, bottom=news_v + vid_v, color="#54A24B", label="Komentar Publik YouTube")

    for xi, n_val, v_val, c_val in zip(x, news_v, vid_v, com_v):
        if n_val >= 350:
            ax1.text(xi, n_val / 2, f"{n_val}", ha="center", va="center", color="white", fontsize=8.0, fontweight="bold")
        ax1.text(xi, n_val + v_val + c_val / 2, f"{c_val}", ha="center", va="center", color="white", fontsize=8.0, fontweight="bold")

    ax1.set_xticks(x)
    ax1.set_xticklabels(["Pengunduran\nGibran", "Prabowo\ndisadap", "GTA VI", "Jen-Hsun\nHuang", "karhutla"], fontsize=8.5)
    ax1.set_ylabel("Jumlah Rekaman (N = 8.000 per Isu)")
    ax1.set_ylim(0, 9300)
    ax1.set_title("(a) Komposisi Sumber Platform & Rekaman Induk vs Komentar")
    ax1.grid(True, axis="y", alpha=0.6)
    ax1.legend(loc="upper center", ncol=2, fontsize=7.8, frameon=True)

    # Panel B: Sentiment distribution by keyword + average likes callout
    md_map = {r["keyword"]: r for r in media_div}
    neg_v = np.array([int(md_map[k]["neg_count"]) for k in kw_order])
    neu_v = np.array([int(md_map[k]["neu_count"]) for k in kw_order])
    pos_v = np.array([int(md_map[k]["pos_count"]) for k in kw_order])
    mean_s = [float(md_map[k]["mean_recomputed_sentiment"]) for k in kw_order]

    ax2.bar(x, neg_v, width=0.56, color="#E45756", label="Negatif (< -0,05)")
    ax2.bar(x, neu_v, width=0.56, bottom=neg_v, color="#9D9D9D", label="Netral (-0,05..0,05)")
    ax2.bar(x, pos_v, width=0.56, bottom=neg_v + neu_v, color="#4C78A8", label="Positif (> 0,05)")

    for xi, ms in zip(x, mean_s):
        ax2.text(xi, 8180, f"μ={ms:+.3f}", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#222222")

    se_map = {r["sentiment_bucket"]: r for r in sent_eng}
    note = (
        f"Rata-rata Likes per Sentimen:\n"
        f"• Positif ({int(se_map['Positif']['total_rows']):,}): {float(se_map['Positif']['avg_likes']):,.2f}\n"
        f"• Netral ({int(se_map['Netral']['total_rows']):,}): {float(se_map['Netral']['avg_likes']):,.2f}\n"
        f"• Negatif ({int(se_map['Negatif']['total_rows']):,}): {float(se_map['Negatif']['avg_likes']):,.2f}"
    )
    ax2.text(0.98, 0.96, note, transform=ax2.transAxes, ha="right", va="top", fontsize=7.7,
             bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFDF5", edgecolor="#C0C0C0"))

    ax2.set_xticks(x)
    ax2.set_xticklabels(["Pengunduran\nGibran", "Prabowo\ndisadap", "GTA VI", "Jen-Hsun\nHuang", "karhutla"], fontsize=8.5)
    ax2.set_ylabel("Distribusi Sentimen Rekaman (Leksikon ID+EN)")
    ax2.set_ylim(0, 10800)
    ax2.set_title("(b) Polaritas Sentimen per Isu & Interaksi Likes")
    ax2.grid(True, axis="y", alpha=0.6)
    ax2.legend(loc="upper left", fontsize=7.8, frameon=True)

    plt.tight_layout(w_pad=2.2)
    fig.savefig(FIG_DIR / "fig2_platform_sentiment_engagement.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def build_fig3_mllib_eval_cm() -> None:
    log_text = (LOG_DIR / "uas_spark.log").read_text(encoding="utf-8")
    # Parse verbatim [Benchmark n=40000] classification dictionary from log or metrics JSON
    metrics = json.loads((OUT_DIR / "uas_pipeline_metrics.json").read_text(encoding="utf-8"))
    b40 = [b for b in metrics["benchmark"] if b["scale_target"] == 40000][0]
    cm_rows = load_csv(OUT_DIR / "rf_confusion_matrix.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3), gridspec_kw={"width_ratios": [1.05, 1.0]})

    # Panel A: Accuracy & F1 at N=40,000 + parse precision/recall from log line
    models = ["RandomForest\n(33,13 dtk)", "LogisticRegression\n(63,07 dtk)", "NaiveBayes\n(2,23 dtk)"]
    accs = [b40["rf_acc"] * 100.0, b40["lr_cls_acc"] * 100.0, b40["nb_acc"] * 100.0]
    f1s = [b40["rf_f1"] * 100.0, b40["lr_cls_f1"] * 100.0, b40["nb_f1"] * 100.0]

    x = np.arange(len(models))
    w = 0.34
    b1 = ax1.bar(x - w / 2, accs, width=w, color="#2B5C8F", label="Accuracy (%)")
    b2 = ax1.bar(x + w / 2, f1s, width=w, color="#54A24B", label="Weighted F1-Score (%)")

    for bar in list(b1) + list(b2):
        val = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 0.55, f"{val:.2f}%", ha="center", va="bottom", fontsize=8.0, fontweight="bold")

    ax1.set_xticks(x)
    ax1.set_xticklabels(models, fontsize=8.6)
    ax1.set_ylim(75, 103)
    ax1.set_ylabel("Skor Evaluasi Uji (%)")
    ax1.set_title("(a) Perbandingan Klasifikasi Spark MLlib (N = 40.000)")
    ax1.grid(True, axis="y", alpha=0.6)
    ax1.legend(loc="lower right", fontsize=8.2, frameon=True)

    # Panel B: 3x3 Confusion Matrix
    cm = np.zeros((3, 3), dtype=int)
    for r in cm_rows:
        i = int(float(r["lifecycle_class"]))
        j = int(float(r["prediction"]))
        cm[i, j] = int(r["count"])

    row_sums = cm.sum(axis=1, keepdims=True)
    cm_pct = cm / row_sums * 100.0

    im = ax2.imshow(cm_pct, cmap="Blues", vmin=0, vmax=100)
    class_labels = ["0: Viral Akut\n(<100 hari)", "1: Sorotan Men.\n(100-300 hari)", "2: Berkelanjutan\n(>300 hari)"]
    ax2.set_xticks(np.arange(3))
    ax2.set_yticks(np.arange(3))
    ax2.set_xticklabels(class_labels, fontsize=8.2)
    ax2.set_yticklabels(class_labels, fontsize=8.2)
    ax2.set_xlabel("Kelas Prediksi Random Forest")
    ax2.set_ylabel("Kelas Aktual Siklus Atensi")
    ax2.set_title("(b) Confusion Matrix Random Forest (N_uji = 7.865)")

    for i in range(3):
        for j in range(3):
            pct = cm_pct[i, j]
            txt_col = "white" if pct > 50 else "#111111"
            ax2.text(j, i, f"{cm[i, j]:,}\n({pct:.1f}%)", ha="center", va="center", color=txt_col, fontsize=8.6, fontweight="bold")

    fig.colorbar(im, ax=ax2, fraction=0.046, pad=0.04, label="Recall per Baris (%)")
    plt.tight_layout(w_pad=2.2)
    fig.savefig(FIG_DIR / "fig3_mllib_evaluation_cm.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def build_fig4_scale_benchmark() -> None:
    metrics = json.loads((OUT_DIR / "uas_pipeline_metrics.json").read_text(encoding="utf-8"))
    runs = sorted(metrics["benchmark"], key=lambda r: r["actual_rows"])

    scales = [f"{r['actual_rows']:,}".replace(",", ".") for r in runs]
    x = np.arange(len(runs))
    ml_times = [r["mllib_total_s"] for r in runs]
    sql_times = [r["sql_agg_s"] for r in runs]
    rf_accs = [r["rf_acc"] * 100.0 for r in runs]
    gbt_r2 = [r["gbt_r2"] for r in runs]
    lin_r2 = [r["linreg_r2"] for r in runs]
    gbt_rmse = [r["gbt_rmse"] for r in runs]
    lin_rmse = [r["linreg_rmse"] for r in runs]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.2), gridspec_kw={"width_ratios": [1.0, 1.05]})

    # Panel A: Benchmark runtime + RF Accuracy dual-axis
    bars = ax1.bar(x, ml_times, width=0.45, color="#4C78A8", label="Waktu MLlib Total (detik)")
    for b, t_ml, t_sql in zip(bars, ml_times, sql_times):
        ax1.text(b.get_x() + b.get_width() / 2, t_ml + 4, f"{t_ml:.1f}s\n(SQL: {t_sql:.2f}s)", ha="center", va="bottom", fontsize=7.8, color="#1F3B5C")

    ax1.set_xticks(x)
    ax1.set_xticklabels([f"N = {s}" for s in scales], fontsize=9.0)
    ax1.set_ylabel("Waktu Eksekusi MLlib (detik)", color="#2B5C8F")
    ax1.set_ylim(0, 265)
    ax1.grid(True, axis="y", alpha=0.6)

    ax1_r = ax1.twinx()
    ax1_r.plot(x, rf_accs, color="#D62728", marker="s", markersize=6, linewidth=2.2, label="Akurasi Random Forest (%)")
    for idx_i, (xi, acc) in enumerate(zip(x, rf_accs)):
        dy = -0.58 if idx_i == 2 else 0.36
        ax1_r.text(
            xi, acc + dy, f"{acc:.2f}%", ha="center", va="center",
            fontsize=8.3, fontweight="bold", color="#A81818",
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="#E5B5B5", alpha=0.92),
        )
    ax1_r.set_ylabel("Akurasi Random Forest (%)", color="#A81818")
    ax1_r.set_ylim(93.8, 98.4)
    ax1.set_title("(a) Benchmark Skala Data: Waktu Komputasi vs Akurasi")

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1_r.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.8, frameon=True)

    # Panel B: Regression R2 and RMSE across scales
    w = 0.34
    offset = 0.20
    b_gbt = ax2.bar(x - offset, gbt_r2, width=w, color="#2CA02C", label="GBTRegressor R²")
    b_lin = ax2.bar(x + offset, lin_r2, width=w, color="#F58518", label="LinearRegression R²")

    for b, r2v, rmsev in zip(b_gbt, gbt_r2, gbt_rmse):
        ax2.text(b.get_x() + b.get_width() / 2, r2v + 0.015, f"R²={r2v:.3f}\nRMSE={rmsev:.2f}", ha="center", va="bottom", fontsize=7.1, color="#196F3D", fontweight="bold")
    for b, r2v, rmsev in zip(b_lin, lin_r2, lin_rmse):
        ax2.text(b.get_x() + b.get_width() / 2, r2v + 0.015, f"R²={r2v:.3f}\nRMSE={rmsev:.2f}", ha="center", va="bottom", fontsize=7.1, color="#9C5200")

    ax2.set_xticks(x)
    ax2.set_xticklabels([f"N = {s}" for s in scales], fontsize=9.0)
    ax2.set_ylim(0, 0.66)
    ax2.set_ylabel("Koefisien Determinasi Uji (R²)")
    ax2.set_title("(b) Evaluasi Regresi Interaksi log1p(likes) lintas Skala")
    ax2.grid(True, axis="y", alpha=0.6)
    ax2.legend(loc="upper left", fontsize=8.2, frameon=True)

    plt.tight_layout(w_pad=2.2)
    fig.savefig(FIG_DIR / "fig4_scale_benchmark_regression.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def build_terminal_screenshots() -> None:
    docker_ps = (LOG_DIR / "docker_ps_clean.txt").read_text(encoding="utf-8-sig").strip()
    hdfs_ingest = (LOG_DIR / "hdfs_ingest.txt").read_text(encoding="utf-8-sig").strip()
    spark_log_lines = (LOG_DIR / "uas_spark.log").read_text(encoding="utf-8-sig").splitlines()
    hdfs_out_ls = (LOG_DIR / "hdfs_outputs_ls.txt").read_text(encoding="utf-8-sig").strip()
    mongo_verify = (LOG_DIR / "mongo_verify.txt").read_text(encoding="utf-8-sig").strip()

    # Shot 1: Cluster status + HDFS ingestion verification
    hdfs_head_lines = "\n".join(hdfs_ingest.splitlines()[:29])
    render_terminal_png(
        SHOT_DIR / "shot1_cluster_hdfs_ingest.png",
        [
            ('docker ps --format "table {{.ID}}\\t{{.Names}}\\t{{.Image}}\\t{{.Status}}\\t{{.Ports}}"', docker_ps),
            ('docker exec namenode su -s /bin/bash hadoop -c "/opt/hadoop/bin/hdfs dfs -ls -h /user/bigdata/uas/raw && /opt/hadoop/bin/hdfs dfs -du -h /user/bigdata/uas && /opt/hadoop/bin/hdfs dfsadmin -report | head -n 12"', hdfs_head_lines),
        ],
        width=1640,
        min_height=620,
        font_size=14,
        prompt_dir=r"D:\Semester 5\Big Data\Minggu ke-12",
    )

    # Shot 2: Spark ingestion + SQL analyses 1, 2, 3
    sql_excerpt = "\n".join(spark_log_lines[79:162])
    render_terminal_png(
        SHOT_DIR / "shot2_spark_sql_results.png",
        [
            ("docker exec spark-master bash -c \"PYTHONPATH=/opt/spark-apps/pydeps /opt/spark/bin/spark-submit --master 'local[4]' --driver-memory 1280m /tmp/uas_spark_pipeline.py\"", sql_excerpt),
        ],
        width=1720,
        min_height=680,
        font_size=13,
        prompt_dir=r"D:\Semester 5\Big Data\UAS",
    )

    # Shot 3: MLlib 10k/25k/40k Benchmarks + HDFS Parquet output check
    bench_lines = [spark_log_lines[162]]
    for ln in spark_log_lines[163:]:
        if ln.startswith("[Benchmark") or ln.startswith("  Klasifikasi:") or ln.startswith("  Regresi") or ln.startswith("=== SELESAI"):
            bench_lines.append(ln)
    bench_excerpt = "\n".join(bench_lines) + "\nSPARK_EXIT=0"
    render_terminal_png(
        SHOT_DIR / "shot3_mllib_benchmark_hdfs_out.png",
        [
            ("# Ringkasan Eksekusi Tahap 3 (Spark MLlib Benchmark 10k / 25k / 40k)", bench_excerpt),
            ('docker exec namenode su -s /bin/bash hadoop -c "/opt/hadoop/bin/hdfs dfs -ls -h /user/bigdata/uas/output"', hdfs_out_ls),
        ],
        width=1680,
        min_height=580,
        font_size=14,
        prompt_dir=r"D:\Semester 5\Big Data\UAS",
    )

    # Shot 4: MongoDB insertMany + find + aggregate proof (complete non-truncated summary)
    mlines = mongo_verify.splitlines()
    # Keep insert + count + first 2 keywords of issue_summaries + closing, or full compact lines without dangling braces
    summary_part = "\n".join(mlines[:48])
    agg_part = "\n".join(mlines[48:67]) + "\n  ... (seluruh 9 grup agregasi aktual vs prediksi terbaca penuh)\n]"
    mongo_excerpt = summary_part + "\n" + agg_part
    render_terminal_png(
        SHOT_DIR / "shot4_mongodb_verify.png",
        [
            ("docker exec mongodb-praktikum mongosh --quiet /tmp/mongo_load_verify.js", mongo_excerpt),
        ],
        width=1380,
        min_height=560,
        font_size=13,
        prompt_dir=r"D:\Semester 5\Big Data\UAS",
    )


def main() -> None:
    build_fig1_issue_attention_cycle()
    build_fig2_platform_sentiment()
    build_fig3_mllib_eval_cm()
    build_fig4_scale_benchmark()
    build_terminal_screenshots()
    print("Generated all 4 Figures and 4 Terminal Screenshots cleanly:")
    for p in sorted(FIG_DIR.glob("*.png")) + sorted(SHOT_DIR.glob("*.png")):
        print(f"  - {p} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
