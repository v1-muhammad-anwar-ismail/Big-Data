from __future__ import annotations
import csv
from decimal import Decimal
import json
import time
from pathlib import Path
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.functions import (
    avg, col, coalesce, concat_ws, count, countDistinct, datediff, expr,
    hour, length, lit, log1p, lower, max as spark_max, min as spark_min,
    round as spark_round, size, split, sum as spark_sum, to_date, to_timestamp,
    trim, when
)
from pyspark.ml import Pipeline
from pyspark.ml.classification import LogisticRegression, NaiveBayes, RandomForestClassifier
from pyspark.ml.evaluation import MulticlassClassificationEvaluator, RegressionEvaluator
from pyspark.ml.feature import HashingTF, IDF, StandardScaler, StringIndexer, Tokenizer, VectorAssembler
from pyspark.ml.regression import GBTRegressor, LinearRegression

OUT_DIR = Path("/tmp/uas_out")
OUT_DIR.mkdir(parents=True, exist_ok=True)

POS_WORDS = [
    "bagus", "hebat", "mantap", "setuju", "sukses", "dukung", "keren", "bangga",
    "baik", "maju", "stabil", "cepat", "solusi", "untung", "positif", "aman",
    "win", "best", "great", "amazing", "love", "hype", "launch", "strong",
    "growth", "champion", "inovasi", "unggul", "lancar", "resmi"
]
NEG_WORDS = [
    "korup", "gagal", "mundur", "sadap", "ancam", "bencana", "karhutla", "asap",
    "bakar", "rusak", "marah", "kecewa", "parah", "buruk", "bohong", "mahal",
    "krisis", "darurat", "tunda", "hancur", "takut", "benci", "hoax", "konflik",
    "bad", "fail", "worst", "scam", "hate", "angry", "delay", "controversy",
    "spy", "wiretap", "resign", "crash", "crisis", "fire"
]


def save_df_csv(df: DataFrame, path: Path) -> list[dict]:
    cols = df.columns
    rows = []
    for r in df.collect():
        d = {}
        for k, v in zip(cols, r):
            d[k] = v.isoformat() if hasattr(v, "isoformat") else v
        rows.append(d)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return rows


def build_sentiment_expr(text_col_name: str = "clean_text"):
    pos_terms = " + ".join(
        f"CASE WHEN instr({text_col_name}, '{w}') > 0 THEN 1 ELSE 0 END" for w in POS_WORDS
    )
    neg_terms = " + ".join(
        f"CASE WHEN instr({text_col_name}, '{w}') > 0 THEN 1 ELSE 0 END" for w in NEG_WORDS
    )
    return expr(f"(({pos_terms}) - ({neg_terms})) / (({pos_terms}) + ({neg_terms}) + 1.0)")


def preprocess_df(df_raw: DataFrame) -> DataFrame:
    df = (
        df_raw
        .dropDuplicates(["canonical_url"])
        .dropna(subset=["keyword", "published_at", "content"])
        .withColumn("published_ts", to_timestamp(col("published_at")))
        .withColumn("pub_date", to_date(col("published_ts")))
        .withColumn("pub_hour", hour(col("published_ts")))
        .withColumn("record_type", coalesce(col("raw_data.type"), lit("article")))
        .withColumn("is_parent", when(col("record_type") != lit("comment"), lit(1)).otherwise(lit(0)))
        .withColumn("views", coalesce(col("metrics.views").cast("double"), lit(0.0)))
        .withColumn("likes", coalesce(col("metrics.likes").cast("double"), lit(0.0)))
        .withColumn("comments_cnt", coalesce(col("metrics.comments").cast("double"), lit(0.0)))
        .withColumn("shares", coalesce(col("metrics.shares").cast("double"), lit(0.0)))
        .withColumn("orig_sentiment", coalesce(col("metrics.sentiment_tone").cast("double"), lit(0.0)))
        .withColumn("headline_length", length(coalesce(col("title"), lit(""))))
        .withColumn("content_length", length(coalesce(col("content"), lit(""))))
        .withColumn("word_count", size(split(trim(coalesce(col("content"), lit(""))), "\\s+")))
        .withColumn("clean_text", lower(trim(concat_ws(" ", coalesce(col("title"), lit("")), coalesce(col("content"), lit(""))))))
        .withColumn("recomputed_sentiment", build_sentiment_expr("clean_text"))
        .withColumn(
            "sentiment_bucket",
            when(col("recomputed_sentiment") > 0.05, lit("Positif"))
            .when(col("recomputed_sentiment") < -0.05, lit("Negatif"))
            .otherwise(lit("Netral"))
        )
        .withColumn("log_likes", log1p(col("likes")))
        .withColumn("log_views", log1p(col("views")))
        .withColumn("sentiment_nonneg", (col("recomputed_sentiment") + lit(1.0)) / lit(2.0))
        .withColumn("log_headline_len", log1p(col("headline_length")))
        .withColumn("log_content_len", log1p(col("content_length")))
        .withColumn("log_word_count", log1p(col("word_count")))
        .withColumn("hour_norm", col("pub_hour") / lit(24.0))
        .filter(col("pub_date").isNotNull())
    )
    return df


def add_lifecycle_labels(df: DataFrame) -> tuple[DataFrame, DataFrame]:
    """Attach empirical active_days & 3-class Issue Attention Cycle target."""
    kw_span = df.groupBy("keyword").agg(
        count("*").alias("total_records"),
        countDistinct("pub_date").alias("active_days"),
        spark_min("pub_date").alias("first_date"),
        spark_max("pub_date").alias("last_date"),
    )
    labeled = (
        df.join(kw_span.select("keyword", "active_days"), on="keyword", how="left")
        .withColumn(
            "lifecycle_class",
            when(col("active_days") < 100, lit(0))       # Viral Akut Singkat (<100 hari aktif)
            .when(col("active_days") <= 300, lit(1))    # Sorotan Menengah (100-300 hari aktif)
            .otherwise(lit(2))                          # Isu Berkelanjutan (>300 hari aktif)
        )
        .withColumn(
            "lifecycle_label_name",
            when(col("lifecycle_class") == 0, lit("Viral Akut Singkat"))
            .when(col("lifecycle_class") == 1, lit("Sorotan Menengah"))
            .otherwise(lit("Berkelanjutan"))
        )
    )
    return labeled, kw_span


def run_sql_analyses(spark: SparkSession, df_clean: DataFrame) -> dict:
    df_clean.createOrReplaceTempView("issues")

    daily_df = spark.sql("""
        SELECT
            keyword,
            pub_date,
            COUNT(*) AS daily_total,
            SUM(is_parent) AS parent_posts,
            SUM(CASE WHEN is_parent = 0 THEN 1 ELSE 0 END) AS public_comments,
            ROUND(AVG(recomputed_sentiment), 4) AS avg_sentiment,
            ROUND(SUM(views), 0) AS total_views,
            ROUND(SUM(likes), 0) AS total_likes
        FROM issues
        GROUP BY keyword, pub_date
    """)
    daily_df.createOrReplaceTempView("daily_counts")

    peaks_df = spark.sql("""
        SELECT keyword, pub_date AS peak_date, daily_total AS peak_volume
        FROM (
            SELECT keyword, pub_date, daily_total,
                   ROW_NUMBER() OVER (PARTITION BY keyword ORDER BY daily_total DESC, pub_date ASC) AS rn
            FROM daily_counts
        ) t
        WHERE rn = 1
    """)
    peaks_df.createOrReplaceTempView("kw_peaks")

    aligned_df = spark.sql("""
        SELECT
            d.keyword,
            d.pub_date,
            p.peak_date,
            p.peak_volume,
            DATEDIFF(d.pub_date, p.peak_date) AS day_from_peak,
            d.daily_total,
            d.parent_posts,
            d.public_comments,
            ROUND(d.daily_total / CAST(p.peak_volume AS DOUBLE), 4) AS norm_attention,
            d.avg_sentiment
        FROM daily_counts d
        JOIN kw_peaks p ON d.keyword = p.keyword
        ORDER BY d.keyword, d.pub_date
    """)
    aligned_df.createOrReplaceTempView("aligned_cycles")

    lifecycle_df = spark.sql("""
        SELECT
            a.keyword,
            COUNT(DISTINCT a.pub_date) AS active_days,
            MIN(a.pub_date) AS first_date,
            MAX(a.pub_date) AS last_date,
            MAX(a.peak_date) AS peak_date,
            MAX(a.peak_volume) AS peak_volume,
            SUM(a.daily_total) AS total_records,
            SUM(a.parent_posts) AS parent_posts,
            SUM(a.public_comments) AS public_comments,
            ROUND(SUM(a.public_comments) / NULLIF(CAST(SUM(a.parent_posts) AS DOUBLE), 0), 2) AS discussion_ratio,
            ROUND(AVG(CASE WHEN a.day_from_peak BETWEEN 1 AND 3 THEN a.daily_total END), 2) AS avg_vol_d1_3,
            ROUND(AVG(CASE WHEN a.day_from_peak BETWEEN 4 AND 7 THEN a.daily_total END), 2) AS avg_vol_d4_7,
            ROUND((1.0 - COALESCE(AVG(CASE WHEN a.day_from_peak BETWEEN 1 AND 3 THEN a.daily_total END), 0) / MAX(a.peak_volume)) * 100.0, 2) AS decay_rate_3d_pct,
            ROUND((1.0 - COALESCE(AVG(CASE WHEN a.day_from_peak BETWEEN 4 AND 7 THEN a.daily_total END), 0) / MAX(a.peak_volume)) * 100.0, 2) AS decay_rate_7d_pct
        FROM aligned_cycles a
        GROUP BY a.keyword
        ORDER BY peak_volume DESC
    """)

    platform_df = spark.sql("""
        SELECT
            keyword,
            platform,
            record_type,
            COUNT(*) AS total_rows,
            COUNT(DISTINCT author_or_source) AS unique_authors,
            ROUND(AVG(views), 2) AS avg_views,
            ROUND(AVG(likes), 2) AS avg_likes,
            ROUND(AVG(recomputed_sentiment), 4) AS avg_sentiment,
            ROUND(AVG(headline_length), 1) AS avg_headline_len,
            ROUND(AVG(content_length), 1) AS avg_content_len
        FROM issues
        GROUP BY keyword, platform, record_type
        ORDER BY keyword, platform, record_type
    """)

    media_div_df = spark.sql("""
        SELECT
            keyword,
            COUNT(DISTINCT CASE WHEN is_parent = 1 THEN author_or_source END) AS unique_parent_media,
            COUNT(DISTINCT author_or_source) AS total_unique_accounts,
            ROUND(AVG(CASE WHEN is_parent = 1 THEN views END), 2) AS avg_parent_views,
            ROUND(AVG(CASE WHEN is_parent = 1 THEN likes END), 2) AS avg_parent_likes,
            ROUND(AVG(recomputed_sentiment), 4) AS mean_recomputed_sentiment,
            SUM(CASE WHEN sentiment_bucket = 'Negatif' THEN 1 ELSE 0 END) AS neg_count,
            SUM(CASE WHEN sentiment_bucket = 'Netral' THEN 1 ELSE 0 END) AS neu_count,
            SUM(CASE WHEN sentiment_bucket = 'Positif' THEN 1 ELSE 0 END) AS pos_count
        FROM issues
        GROUP BY keyword
        ORDER BY unique_parent_media DESC
    """)

    sent_eng_df = spark.sql("""
        SELECT
            sentiment_bucket,
            COUNT(*) AS total_rows,
            ROUND(AVG(likes), 2) AS avg_likes,
            ROUND(AVG(headline_length), 1) AS avg_headline_len,
            ROUND(AVG(content_length), 1) AS avg_content_len
        FROM issues
        GROUP BY sentiment_bucket
        ORDER BY total_rows DESC
    """)

    print("\n=== ANALISIS 1 & 2: RINGKASAN SIKLUS ATENSI & DECAY RATE ANTAR 5 KEYWORD ===")
    lifecycle_df.show(truncate=False)

    print("\n=== ANALISIS 2B: PERBANDINGAN PLATFORM & TIPE REKAMAN ===")
    platform_df.show(30, truncate=False)

    print("\n=== ANALISIS 3A: DIVERSITAS MEDIA INDUK & SENTIMEN PER KEYWORD ===")
    media_div_df.show(truncate=False)

    print("\n=== ANALISIS 3B: KORELASI SENTIMEN TERHADAP INTERAKSI & PANJANG TEKS ===")
    sent_eng_df.show(truncate=False)

    save_df_csv(
        aligned_df.filter((col("day_from_peak") >= -14) & (col("day_from_peak") <= 14)),
        OUT_DIR / "aligned_cycles_window.csv",
    )
    save_df_csv(
        aligned_df.filter(col("pub_date") >= lit("2026-10-01")),
        OUT_DIR / "daily_cycles_2026q4.csv",
    )
    lifecycle_rows = save_df_csv(lifecycle_df, OUT_DIR / "keyword_lifecycle_summary.csv")
    save_df_csv(platform_df, OUT_DIR / "platform_breakdown.csv")
    media_rows = save_df_csv(media_div_df, OUT_DIR / "media_diversity_sentiment.csv")
    sent_rows = save_df_csv(sent_eng_df, OUT_DIR / "sentiment_engagement.csv")

    aligned_df.write.mode("overwrite").parquet("hdfs://namenode:8020/user/bigdata/uas/output/daily_cycles.parquet")
    lifecycle_df.write.mode("overwrite").parquet("hdfs://namenode:8020/user/bigdata/uas/output/keyword_lifecycle.parquet")

    return {"lifecycle": lifecycle_rows, "media": media_rows, "sentiment": sent_rows}


def run_mllib_suite(df_labeled: DataFrame, save_outputs: bool = True) -> dict:
    """Train & evaluate MLlib Classification (RF, LR, NB) and Regression (GBT, LR) pipelines."""
    df_ml = df_labeled.select(
        "id", "keyword", "platform", "record_type", "pub_date",
        "headline_length", "content_length", "word_count",
        "recomputed_sentiment", "pub_hour", "log_views", "log_likes",
        "log_headline_len", "log_content_len", "log_word_count", "sentiment_nonneg", "hour_norm",
        "clean_text", "lifecycle_class", "lifecycle_label_name", "active_days"
    ).cache()
    n_rows = df_ml.count()

    train_df, test_df = df_ml.randomSplit([0.8, 0.2], seed=42)
    train_df.cache()
    test_df.cache()

    tok = Tokenizer(inputCol="clean_text", outputCol="tokens")
    htf = HashingTF(inputCol="tokens", outputCol="tf", numFeatures=512)
    idf = IDF(inputCol="tf", outputCol="tfidf_features", minDocFreq=3)
    idx_plat = StringIndexer(inputCol="platform", outputCol="platform_idx", handleInvalid="keep")
    idx_type = StringIndexer(inputCol="record_type", outputCol="type_idx", handleInvalid="keep")

    num_cols = [
        "platform_idx", "type_idx", "headline_length", "content_length",
        "word_count", "recomputed_sentiment", "pub_hour", "log_views", "log_likes"
    ]
    vec_num = VectorAssembler(inputCols=num_cols, outputCol="num_vec", handleInvalid="keep")
    scaler_std = StandardScaler(inputCol="num_vec", outputCol="scaled_num", withStd=True, withMean=True)
    vec_all_std = VectorAssembler(inputCols=["tfidf_features", "scaled_num"], outputCol="features")

    nb_num_cols = [
        "platform_idx", "type_idx", "log_headline_len", "log_content_len",
        "log_word_count", "sentiment_nonneg", "hour_norm", "log_views", "log_likes"
    ]
    vec_all_nb = VectorAssembler(inputCols=["tfidf_features"] + nb_num_cols, outputCol="features_nb", handleInvalid="keep")

    prep_pipe = Pipeline(stages=[tok, htf, idf, idx_plat, idx_type, vec_num, scaler_std, vec_all_std, vec_all_nb])
    prep_model = prep_pipe.fit(train_df)
    train_feat = prep_model.transform(train_df).cache()
    test_feat = prep_model.transform(test_df).cache()
    train_feat.count()
    test_feat.count()

    eval_acc = MulticlassClassificationEvaluator(labelCol="lifecycle_class", predictionCol="prediction", metricName="accuracy")
    eval_prec = MulticlassClassificationEvaluator(labelCol="lifecycle_class", predictionCol="prediction", metricName="weightedPrecision")
    eval_rec = MulticlassClassificationEvaluator(labelCol="lifecycle_class", predictionCol="prediction", metricName="weightedRecall")
    eval_f1 = MulticlassClassificationEvaluator(labelCol="lifecycle_class", predictionCol="prediction", metricName="f1")

    cls_results = {}
    rf = RandomForestClassifier(labelCol="lifecycle_class", featuresCol="features", numTrees=50, maxDepth=10, seed=42)
    lr_cls = LogisticRegression(labelCol="lifecycle_class", featuresCol="features", maxIter=50, regParam=0.05)
    nb = NaiveBayes(labelCol="lifecycle_class", featuresCol="features_nb", smoothing=1.0)

    rf_preds = None
    for cname, clf in [("RandomForest", rf), ("LogisticRegression", lr_cls), ("NaiveBayes", nb)]:
        t0 = time.perf_counter()
        m = clf.fit(train_feat)
        p = m.transform(test_feat)
        elapsed = round(time.perf_counter() - t0, 3)
        cls_results[cname] = {
            "accuracy": round(eval_acc.evaluate(p), 4),
            "precision": round(eval_prec.evaluate(p), 4),
            "recall": round(eval_rec.evaluate(p), 4),
            "f1": round(eval_f1.evaluate(p), 4),
            "train_eval_s": elapsed,
        }
        if cname == "RandomForest":
            rf_preds = p

    reg_num_cols = [
        "platform_idx", "type_idx", "headline_length", "content_length",
        "word_count", "recomputed_sentiment", "pub_hour", "log_views"
    ]
    reg_vec_num = VectorAssembler(inputCols=reg_num_cols, outputCol="reg_num_vec", handleInvalid="keep")
    reg_scaler = StandardScaler(inputCol="reg_num_vec", outputCol="reg_scaled_num", withStd=True, withMean=True)
    reg_vec_all = VectorAssembler(inputCols=["tfidf_features", "reg_scaled_num"], outputCol="reg_features")

    reg_pipe = Pipeline(stages=[reg_vec_num, reg_scaler, reg_vec_all])
    reg_prep_m = reg_pipe.fit(train_feat)
    train_reg = reg_prep_m.transform(train_feat).cache()
    test_reg = reg_prep_m.transform(test_feat).cache()

    eval_rmse = RegressionEvaluator(labelCol="log_likes", predictionCol="prediction", metricName="rmse")
    eval_mae = RegressionEvaluator(labelCol="log_likes", predictionCol="prediction", metricName="mae")
    eval_r2 = RegressionEvaluator(labelCol="log_likes", predictionCol="prediction", metricName="r2")

    reg_results = {}
    gbt = GBTRegressor(labelCol="log_likes", featuresCol="reg_features", maxIter=30, maxDepth=6, seed=42)
    lr_reg = LinearRegression(labelCol="log_likes", featuresCol="reg_features", maxIter=50, regParam=0.1)

    for rname, reg in [("GBTRegressor", gbt), ("LinearRegression", lr_reg)]:
        t0 = time.perf_counter()
        rm = reg.fit(train_reg)
        rp = rm.transform(test_reg)
        elapsed = round(time.perf_counter() - t0, 3)
        reg_results[rname] = {
            "rmse": round(eval_rmse.evaluate(rp), 4),
            "mae": round(eval_mae.evaluate(rp), 4),
            "r2": round(eval_r2.evaluate(rp), 4),
            "train_eval_s": elapsed,
        }

    if save_outputs and rf_preds is not None:
        cm_df = rf_preds.groupBy("lifecycle_class", "prediction").count().orderBy("lifecycle_class", "prediction")
        save_df_csv(cm_df, OUT_DIR / "rf_confusion_matrix.csv")

        sample_preds = (
            rf_preds.select(
                "id", "keyword", "platform", "record_type", "pub_date",
                "recomputed_sentiment", "lifecycle_label_name",
                col("lifecycle_class").alias("actual_class"),
                col("prediction").cast("int").alias("predicted_class"),
            )
            .limit(250)
        )
        sample_preds.write.mode("overwrite").parquet("hdfs://namenode:8020/user/bigdata/uas/output/rf_predictions_sample.parquet")
        sample_rows = []
        cols_s = sample_preds.columns
        for r in sample_preds.collect():
            d = {
                k: (
                    float(v) if isinstance(v, Decimal)
                    else (v.isoformat() if hasattr(v, "isoformat") else v)
                )
                for k, v in zip(cols_s, r)
            }
            d["model"] = "RandomForestClassifier"
            d["source"] = "Spark MLlib"
            sample_rows.append(d)
        (OUT_DIR / "mongo_ml_predictions.json").write_text(
            json.dumps(sample_rows, indent=2, default=str),
            encoding="utf-8",
        )

    train_feat.unpersist()
    test_feat.unpersist()
    train_reg.unpersist()
    test_reg.unpersist()
    train_df.unpersist()
    test_df.unpersist()
    df_ml.unpersist()

    return {"n_rows": n_rows, "classification": cls_results, "regression": reg_results}


def main() -> None:
    spark = (
        SparkSession.builder
        .appName("UAS_IssueAttentionCycle_40K")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    t_load0 = time.perf_counter()
    print("\n=== TAHAP 1: MEMBACA DATASET UAS 40.000 BARIS DARI HDFS ===")
    df_raw = spark.read.json("hdfs://namenode:8020/user/bigdata/uas/raw/uas_dataset_40k.json")
    df_raw.printSchema()
    raw_count = df_raw.count()
    print(f"Jumlah baris mentah di HDFS: {raw_count}")

    df_clean = preprocess_df(df_raw)
    df_labeled, _ = add_lifecycle_labels(df_clean)
    df_labeled = df_labeled.cache()
    clean_count = df_labeled.count()
    t_prep = round(time.perf_counter() - t_load0, 3)
    print(f"Jumlah baris bersih siap analisis: {clean_count} (waktu ingest + preprocessing: {t_prep}s)")

    df_labeled.select(
        "id", "keyword", "platform", "record_type", "pub_date",
        "headline_length", "recomputed_sentiment", "lifecycle_class", "lifecycle_label_name"
    ).show(10, truncate=False)

    t_sql0 = time.perf_counter()
    sql_summary = run_sql_analyses(spark, df_labeled)
    t_sql = round(time.perf_counter() - t_sql0, 3)
    print(f"Waktu eksekusi seluruh analisis Spark SQL + Parquet HDFS: {t_sql}s")

    mongo_summaries = []
    for row in sql_summary["lifecycle"]:
        row_copy = dict(row)
        row_copy["sumber"] = "Apache Spark SQL"
        mongo_summaries.append(row_copy)
    (OUT_DIR / "mongo_issue_summaries.json").write_text(
        json.dumps(mongo_summaries, indent=2, default=str),
        encoding="utf-8",
    )

    print("\n=== TAHAP 3: EKSPERIMEN MODEL SPARK MLLIB & BENCHMARK SKALA DATA ===")
    benchmark_runs = []
    for scale_n in [10000, 25000, 40000]:
        tb0 = time.perf_counter()
        if scale_n < clean_count:
            frac = min(1.0, (scale_n + 200) / float(clean_count))
            df_sub = df_labeled.sample(False, frac, seed=42).limit(scale_n)
        else:
            df_sub = df_labeled

        t_agg0 = time.perf_counter()
        _ = df_sub.groupBy("keyword", "platform").count().collect()
        t_agg = round(time.perf_counter() - t_agg0, 3)

        t_ml0 = time.perf_counter()
        res = run_mllib_suite(df_sub, save_outputs=(scale_n == 40000))
        t_ml = round(time.perf_counter() - t_ml0, 3)
        t_tot = round(time.perf_counter() - tb0, 3)

        entry = {
            "scale_target": scale_n,
            "actual_rows": res["n_rows"],
            "sql_agg_s": t_agg,
            "mllib_total_s": t_ml,
            "total_benchmark_s": t_tot,
            "rf_acc": res["classification"]["RandomForest"]["accuracy"],
            "rf_f1": res["classification"]["RandomForest"]["f1"],
            "lr_cls_acc": res["classification"]["LogisticRegression"]["accuracy"],
            "lr_cls_f1": res["classification"]["LogisticRegression"]["f1"],
            "nb_acc": res["classification"]["NaiveBayes"]["accuracy"],
            "nb_f1": res["classification"]["NaiveBayes"]["f1"],
            "gbt_rmse": res["regression"]["GBTRegressor"]["rmse"],
            "gbt_mae": res["regression"]["GBTRegressor"]["mae"],
            "gbt_r2": res["regression"]["GBTRegressor"]["r2"],
            "linreg_rmse": res["regression"]["LinearRegression"]["rmse"],
            "linreg_mae": res["regression"]["LinearRegression"]["mae"],
            "linreg_r2": res["regression"]["LinearRegression"]["r2"],
        }
        benchmark_runs.append(entry)
        print(f"\n[Benchmark n={res['n_rows']}] agg={t_agg}s | ml={t_ml}s | total={t_tot}s")
        print("  Klasifikasi:", res["classification"])
        print("  Regresi    :", res["regression"])

    full_summary = {
        "raw_count": raw_count,
        "clean_count": clean_count,
        "ingest_prep_s": t_prep,
        "spark_sql_all_s": t_sql,
        "benchmark": benchmark_runs,
    }
    (OUT_DIR / "uas_pipeline_metrics.json").write_text(
        json.dumps(full_summary, indent=2, default=str),
        encoding="utf-8",
    )
    print("\n=== SELESAI: SELURUH HASIL DISIMPAN KE /tmp/uas_out & HDFS ===")
    spark.stop()


if __name__ == "__main__":
    main()
