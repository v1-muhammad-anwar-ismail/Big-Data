import csv
import glob
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

RAW_DIR = Path(r"d:\Semester 5\Big Data\UAS\Dataset")
OUT_JSONL = Path(r"d:\Semester 5\Big Data\UAS\uas_dataset_40k.json")
OUT_CSV = Path(r"d:\Semester 5\Big Data\UAS\uas_dataset_40k.csv")

TARGET_PER_KEYWORD = 8000
SEED = 42


def stratified_sample(items: list[dict], target_n: int, rng: random.Random) -> list[dict]:
    """Sample target_n items preserving monthly date proportions."""
    if len(items) <= target_n:
        return list(items)
    by_month: dict[str, list[dict]] = defaultdict(list)
    for row in items:
        ym = str(row.get("published_date") or "unknown")[:7]
        by_month[ym].append(row)

    total = len(items)
    chosen: list[dict] = []
    remainders: list[tuple[float, str, list[dict]]] = []

    for ym in sorted(by_month.keys()):
        bucket = by_month[ym]
        rng.shuffle(bucket)
        exact = (len(bucket) / total) * target_n
        take = int(exact)
        chosen.extend(bucket[:take])
        remainders.append((exact - take, ym, bucket[take:]))

    deficit = target_n - len(chosen)
    remainders.sort(key=lambda x: (-x[0], x[1]))
    idx = 0
    while deficit > 0 and idx < len(remainders):
        _, _, pool = remainders[idx]
        if pool:
            chosen.append(pool.pop(0))
            deficit -= 1
        idx = (idx + 1) % len(remainders)
        if all(not p[2] for p in remainders):
            break

    return chosen[:target_n]


def main() -> None:
    rng = random.Random(SEED)
    files = sorted(RAW_DIR.glob("*.json"))

    seen_urls: set[str] = set()
    by_kw: dict[str, list[dict]] = defaultdict(list)

    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        for row in data:
            url = (row.get("canonical_url") or row.get("url") or "").strip()
            if url and url in seen_urls:
                continue
            if url:
                seen_urls.add(url)
            kw = (row.get("keyword") or "").strip()
            by_kw[kw].append(row)

    final_rows: list[dict] = []
    print("=== STRATIFIED BALANCING KE 40.000 BARIS ===")
    for kw in sorted(by_kw.keys()):
        rows = by_kw[kw]
        news = [r for r in rows if r.get("platform") == "News"]
        videos = [r for r in rows if (r.get("raw_data") or {}).get("type") == "video"]
        comments = [r for r in rows if (r.get("raw_data") or {}).get("type") == "comment"]
        others = [
            r for r in rows
            if r.get("platform") != "News"
            and (r.get("raw_data") or {}).get("type") not in ("video", "comment")
        ]

        # Preserve all videos & others; keep all news if <= 4500 else sample 4000 stratified news
        picked_videos = list(videos)
        picked_others = list(others)
        if len(news) > 4500:
            picked_news = stratified_sample(news, 4000, rng)
        else:
            picked_news = list(news)

        rem_quota = TARGET_PER_KEYWORD - len(picked_videos) - len(picked_news) - len(picked_others)
        picked_comments = stratified_sample(comments, max(0, rem_quota), rng)

        kw_combined = picked_news + picked_videos + picked_others + picked_comments
        # Exact top-up if any rounding deficit
        if len(kw_combined) < TARGET_PER_KEYWORD:
            picked_ids = {id(x) for x in kw_combined}
            pool = [r for r in rows if id(r) not in picked_ids]
            rng.shuffle(pool)
            kw_combined.extend(pool[: TARGET_PER_KEYWORD - len(kw_combined)])
        elif len(kw_combined) > TARGET_PER_KEYWORD:
            kw_combined = kw_combined[:TARGET_PER_KEYWORD]

        final_rows.extend(kw_combined)
        plats = Counter(r.get("platform") for r in kw_combined)
        rtypes = Counter((r.get("raw_data") or {}).get("type") or "article" for r in kw_combined)
        print(f"  {kw:20s}: total={len(kw_combined)} | platform={dict(plats)} | type={dict(rtypes)}")

    rng.shuffle(final_rows)

    # Write NDJSON for distributed Spark ingestion
    with open(OUT_JSONL, "w", encoding="utf-8") as fj:
        for row in final_rows:
            fj.write(json.dumps(row, ensure_ascii=False) + "\n")

    # Write lightweight CSV summary matching tabular audit
    csv_fields = [
        "id", "keyword", "category", "platform", "tool_source", "record_type",
        "title", "content", "author_or_source", "published_date", "published_at",
        "views", "likes", "comments", "shares", "sentiment_tone", "url", "canonical_url",
    ]
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as fc:
        writer = csv.DictWriter(fc, fieldnames=csv_fields)
        writer.writeheader()
        for r in final_rows:
            m = r.get("metrics") or {}
            rd = r.get("raw_data") or {}
            writer.writerow({
                "id": r.get("id", ""),
                "keyword": r.get("keyword", ""),
                "category": r.get("category", ""),
                "platform": r.get("platform", ""),
                "tool_source": r.get("tool_source", ""),
                "record_type": rd.get("type") or "article",
                "title": (r.get("title") or "").replace("\r", " ").replace("\n", " "),
                "content": (r.get("content") or "").replace("\r", " ").replace("\n", " "),
                "author_or_source": r.get("author_or_source", ""),
                "published_date": r.get("published_date", ""),
                "published_at": r.get("published_at", ""),
                "views": m.get("views", 0),
                "likes": m.get("likes", 0),
                "comments": m.get("comments", 0),
                "shares": m.get("shares", 0),
                "sentiment_tone": m.get("sentiment_tone", 0.0),
                "url": r.get("url", ""),
                "canonical_url": r.get("canonical_url", ""),
            })

    print(f"\nSAVED NDJSON: {OUT_JSONL} ({OUT_JSONL.stat().st_size / (1024*1024):.2f} MB), rows={len(final_rows)}")
    print(f"SAVED CSV   : {OUT_CSV} ({OUT_CSV.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
