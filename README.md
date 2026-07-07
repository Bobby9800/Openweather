# 🌍 Signals: Global Weather ELT Pipeline

A lightweight, automated, production-grade ELT pipeline that ingests, cleans, transforms, and aggregates live global weather metrics using **Python, BigQuery, and Dataform**.

---

## 📊 What It Does

Tracks real-time weather data from 5 major global tech hubs (Nairobi, New York, London, Tokyo, Sydney) and processes it through a three-layer data architecture:

- **Bronze Layer**: Raw JSON payloads with lineage metadata
- **Silver Layer**: Cleaned, typed, and de-duplicated records
- **Gold Layer**: Daily aggregated analytics ready for dashboards

---

## 🏗️ Architecture

```
┌─────────────────┐
│  Open-Meteo API │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  Python Ingestion│────▶│  Bronze (Raw)    │────▶│  Silver (Clean)  │
│  fetch_weather.py│     │  JSONL Storage   │     │  Typed Records   │
└─────────────────┘     └──────────────────┘     └────────┬─────────┘
                                                            │
                                                            ▼
                                                   ┌──────────────────┐
                                                   │  Gold (Analytics)│
                                                   │  Daily Summaries │
                                                   └──────────────────┘
```

### Layer Breakdown

| Layer | Purpose | Tech | Key Features |
|-------|---------|------|--------------|
| **Ingestion** | Fetch & land raw data | Python 3 + requests | Batch API calls, metadata tracking |
| **Bronze** | Unaltered storage | JSONL files | Raw payloads, ingestion timestamps |
| **Silver** | Clean & normalize | Dataform SQLX | Type casting, deduplication, window functions |
| **Gold** | Business analytics | Dataform SQLX | Daily aggregations, timezone-aware summaries |

---

## 🛠️ Tech Stack

- **IDE**: Kiro IDE
- **Orchestration**: Dataform (`.sqlx` transformations)
- **Database**: Google Cloud BigQuery
- **Ingestion**: Python 3 with `requests` library
- **API**: Open-Meteo (free, no authentication required)

### Why These Choices?

✅ **Open-Meteo API** - Chosen over other weather APIs for clean, flat JSON structure (no complex nested loops) and high-precision metrics perfect for data quality checks  
✅ **JSON Landing Pattern** - Storing raw payloads in Bronze ensures upstream API changes don't break ingestion  
✅ **Dataform SQLX** - SQL-based transformations with built-in testing and version control  
✅ **Incremental Loading** - Silver layer only processes new records using `_ingested_at` timestamps

---

## 🚀 Quick Start

### Prerequisites

- Python 3.7+
- Google Cloud Platform account with BigQuery enabled
- Dataform CLI or GCP Dataform service

### 1. Run Ingestion

```bash
cd ingestion
python fetch_weather.py
```

This fetches current weather for all 5 cities and appends to `data/bronze_weather.jsonl`.

### 2. Load Bronze to BigQuery

Upload the JSONL file to BigQuery:

```bash
bq load --source_format=NEWLINE_DELIMITED_JSON \
  your-project:weather_bronze.raw_weather_records \
  ingestion/data/bronze_weather.jsonl
```

### 3. Run Dataform Transformations

```bash
cd dataform
dataform run
```

This executes:
1. **Silver layer**: Parses JSON, casts types, deduplicates
2. **Gold layer**: Creates daily summaries with min/max/avg temperatures

---

## 📈 Data Quality Assertions

The pipeline includes **3 built-in quality checks** that fail loudly on anomalies:

| Assertion | Layer | Purpose |
|-----------|-------|---------|
| **Unique Key** | Silver | Prevents duplicate records for same timestamp + location |
| **Non-Null Values** | Silver & Gold | Ensures critical fields (timestamps, coordinates, temperature) are never null |
| **Row Count** | Gold | Validates daily aggregations produce expected output |

If any assertion fails, Dataform stops execution and surfaces the error.

---

## 📁 Project Structure

```
Openweather/
├── ingestion/
│   ├── fetch_weather.py          # Python script to fetch API data
│   └── data/
│       └── bronze_weather.jsonl  # Raw data landing zone
├── dataform/
│   ├── dataform.json             # Dataform configuration
│   ├── definitions/
│   │   ├── sources.js            # Bronze layer source declaration
│   │   ├── 1_silver/
│   │   │   └── clean_weather.sqlx       # Clean & deduplicate
│   │   └── 2_gold/
│   │       └── daily_weather_summary.sqlx  # Daily aggregations
│   └── package.json
└── README.md
```

---

## 🔮 Production Readiness: Running for a Year

If this pipeline were to run continuously in production for 12 months, I would implement:

### 1. **Automated Orchestration**
- Replace manual Python execution with **Google Cloud Scheduler** triggering a **Cloud Function** every hour
- Schedule Dataform runs after ingestion completes using Cloud Workflows

### 2. **Monitoring & Alerts**
- Connect to **GCP Cloud Logging** with log-based metrics
- Set up **Alerting Policies** for:
  - Dataform assertion failures → Slack/Email
  - API ingestion errors → PagerDuty
  - Data freshness SLA breaches (no new data in 3+ hours)

### 3. **Data Quality Expansion**
- Add range checks: temperature between -50°C and 60°C
- Validate API response structure hasn't changed
- Track row count trends to detect anomalies

### 4. **Cost Optimization**
- Partition BigQuery tables by `ingestion_date`
- Archive Bronze data older than 90 days to Cloud Storage
- Use BigQuery slots reservation for predictable costs

### 5. **State Management**
- Move from local JSONL to **BigQuery streaming inserts** or **Cloud Storage** with **Pub/Sub**
- Implement idempotency keys to handle retries safely

---

## 📊 Sample Queries

### Get latest weather snapshot:
```sql
SELECT * FROM weather_silver.clean_weather
ORDER BY reading_timestamp DESC
LIMIT 5;
```

### Find hottest day per city last 30 days:
```sql
SELECT 
  summary_date,
  latitude,
  longitude,
  max_temperature
FROM weather_gold.daily_weather_summary
WHERE summary_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
ORDER BY max_temperature DESC;
```

---

## 🤝 Contributing

This is a portfolio/demonstration project. Feel free to fork and adapt for your own use cases.

---

## 📝 License

MIT License - use freely with attribution.

---