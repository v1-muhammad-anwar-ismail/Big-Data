<div align="center">

# Big Data — Praktikum Sistem Terdistribusi & Proyek Akhir (UNESA)

Repositori praktikum mata kuliah **Big Data** (S1 Teknik Informatika, Universitas Negeri Surabaya) yang mencakup klaster terdistribusi **Apache Hadoop 3.4.3 (HDFS & YARN)**, **MapReduce**, **Apache Spark 3.5.6**, serta proyek akhir **Analisis "Issue Attention Cycle"** pada skala 40.000+ artikel/postingan.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)](LICENSE)
[![Hadoop](https://img.shields.io/badge/Apache%20Hadoop-3.4.3-FFCC00?style=flat-square&logo=apachehadoop&logoColor=black)](Minggu%20ke-7/spark-praktikum)
[![Spark](https://img.shields.io/badge/Apache%20Spark-3.5.6-E25A1C?style=flat-square&logo=apachespark&logoColor=white)](Minggu%20ke-7/spark-praktikum)
[![Python](https://img.shields.io/badge/Python-PySpark%20%26%20Crawler-3776AB?style=flat-square&logo=python&logoColor=white)](UAS)

</div>

---

## Ringkasan Isi Repositori

### 1. Praktikum Mingguan (Minggu ke-3 s.d. ke-7)
*Panduan lengkap klaster, perintah CLI, dan pola penyelesaian soal terangkum di [`SemuaMetode_Mingguke3SampaiMingguke7.md`](SemuaMetode_Mingguke3SampaiMingguke7.md).*

| Folder | Topik Praktikum |
|---|---|
| [`Minggu ke-3/`](Minggu%20ke-3) | Fondasi HDFS (`bigdata-hadoop`) & manipulasi berkas terdistribusi |
| [`Minggu ke-4/`](Minggu%20ke-4) | Komputasi MapReduce Java (`mapreduce-wordcount`, `praktikum3`) & orkestrasi YARN |
| [`Minggu ke-5/`](Minggu%20ke-5) | Karakteristik block HDFS, replikasi, dan *data locality* |
| [`Minggu ke-6/`](Minggu%20ke-6) | Analisis komparasi MapReduce vs Apache Spark |
| [`Minggu ke-7/`](Minggu%20ke-7) | Klaster terpadu 9 kontainer Docker (`namenode`, `datanode1-2`, `resourcemanager`, `nodemanager1-2`, `spark-master`, `spark-worker-1-2`) & operasi RDD |

### 2. Proyek Akhir (UAS): *"Issue Attention Cycle"* ([`UAS/`](UAS))
Mengimplementasikan studi *Computational Social Science* berbasis teori **Anthony Downs (1972)** untuk mengklasifikasikan dan memprediksi durasi sorotan isu berita/media sosial (5 topik dataset di `UAS/Dataset/`):
- **`UAS/jinwoo-crawl/`**: Pipeline multi-platform crawler (*GDELT, YouTube, TikTok, Instagram, Facebook*) beserta antarmuka web (`frontend/` + `backend/`).
- **`UAS/scripts/`**: Otomasi pembangun dataset (`build_dataset_40k.py`), pipeline Spark SQL & MLlib (`uas_spark_pipeline.py`), verifikasi MongoDB (`mongo_load_verify.js`), serta generator grafik & slide (`build_uas_visuals.py`, `build_uas_ppt.py`, `build_ijadis_article.py`).
- **`UAS/Figures/` & `UAS/Screenshots/`**: Hasil eksekusi klaster HDFS, Spark SQL, MLlib benchmark, dan kurva evaluasi.
- **`UAS/Analisis.md`**: Roadmap metodologis, perumusan fitur, dan evaluasi model.

## Cara Menjalankan Klaster Praktikum (Docker)
```bash
cd "Minggu ke-7/spark-praktikum"
docker compose up -d
docker ps
```
Akses UI monitoring:
- **HDFS NameNode:** `http://localhost:9870`
- **YARN ResourceManager:** `http://localhost:8088`
- **Spark Master:** `http://localhost:8080`

## Lisensi
Repositori ini dirilis di bawah **[MIT License](LICENSE)** untuk keperluan pembelajaran dan riset akademik.
