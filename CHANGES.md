#  Summary: MinIO Integration & Guinea Focus

## What Changed?

Your weather data pipeline has been updated to:

1. **Use MinIO for object storage** (S3-compatible local storage)
2. **Focus on Guinea cities** (8 cities instead of global cities)
3. **Save raw API responses** as JSON files in addition to PostgreSQL

---

##  New Features

### 1. MinIO Object Storage

- **Service**: MinIO running on ports 9000 (API) and 9001 (Console)
- **Purpose**: Store raw JSON weather data as a data lake
- **Access**: http://localhost:9001 (minioadmin / minioadmin123)

### 2. Guinea-Focused Data Collection

**Previous**: 10 cities globally (Paris, New York, London, Tokyo, Sydney, etc.)

**Now**: 8 cities in Guinea 

- Conakry (Capital)
- Kindia
- Kankan
- Nzerekore
- Labe
- Mamou
- Boke
- Siguiri

### 3. Dual Storage Strategy

- **MinIO**: Raw JSON files (original API responses)
- **PostgreSQL**: Structured data (transformed and indexed)

---

##  Modified Files

| File                                    | Changes                                      |
| --------------------------------------- | -------------------------------------------- |
| `docker-compose.yml`                    |  Added MinIO service (ports 9000, 9001)    |
| `.env`                                  |  Added MinIO credentials and configuration |
| `requirements.airflow.txt`              |  Added `minio==7.2.5` package              |
| `scripts/fetch_weather_data.py`         |  Added MinIO integration, saves raw JSON   |
| `airflow/dags/weather_ingestion_dag.py` |  Updated CITIES list to Guinea only        |
| `airflow/dags/minio_setup_dag.py`       |  NEW: DAG to initialize MinIO buckets      |
| `scripts/init_minio.py`                 |  NEW: MinIO initialization script          |
| `MINIO_GUIDE.md`                        |  NEW: Complete MinIO documentation         |
| `verify.sh`                             |  NEW: Quick verification script            |

---

##  Updated Data Flow

### Before:

```
Weatherstack API → Airflow → PostgreSQL → dbt → Analytics
```

### After:

```
Weatherstack API
    ↓
Airflow (fetch data)
    ├─→ MinIO (save raw JSON)
    └─→ PostgreSQL (save structured data)
         ↓
       dbt (transformations)
         ↓
    Analytics (JupyterLab/Superset)
```

---

##  MinIO Storage Structure

```
weather-data/                    # Bucket
└── raw/                         # Raw API responses
    └── 2024/                    # Year
        └── 01/                  # Month
            └── 15/              # Day
                ├── Conakry_20240115_120000.json
                ├── Kindia_20240115_120000.json
                ├── Kankan_20240115_120000.json
                └── ...
```

Each JSON file contains the complete API response from Weatherstack.

---

##  How to Use

### Step 1: Access Services

All services are now running:

| Service           | URL                   | Credentials                |
| ----------------- | --------------------- | -------------------------- |
| **MinIO Console** | http://localhost:9001 | minioadmin / minioadmin123 |
| **Airflow**       | http://localhost:8080 | admin / admin              |
| **JupyterLab**    | http://localhost:8888 | Check logs for token       |
| **PostgreSQL**    | localhost:5432        | airflow / airflow          |

### Step 2: Initialize MinIO (First Time)

1. Open Airflow: http://localhost:8080
2. Find the `minio_setup` DAG
3. Click the "Play" button to trigger it
4. Verify in MinIO Console that `weather-data` bucket was created

### Step 3: Start Data Collection

1. In Airflow UI, find `weather_data_ingestion` DAG
2. Enable the DAG (toggle switch on the right)
3. Trigger manually with the Play button, or wait for hourly schedule

### Step 4: Verify Data

**In MinIO Console:**

1. Open http://localhost:9001
2. Click on `weather-data` bucket
3. Navigate to `raw/YYYY/MM/DD/` folders
4. Download and view JSON files

**In PostgreSQL:**

```bash
docker-compose exec postgres psql -U airflow -d weather_db -c \
  "SELECT location, observation_time, temperature, weather_descriptions
   FROM raw.weather_data
   ORDER BY observation_time DESC
   LIMIT 10;"
```

---

##  Why These Changes?

### Benefits of MinIO

1. **Data Preservation**: Original API responses saved forever
2. **Reprocessing**: Can reprocess historical data without API calls
3. **Cost Savings**: Reduces need for repeated API requests
4. **Compliance**: Audit trail of raw data sources
5. **Flexibility**: Easy to analyze with different tools (Pandas, Spark, etc.)

### Benefits of Guinea Focus

1. **Relevance**: Data specific to your region of interest
2. **API Efficiency**: Fewer API calls (8 vs 10 cities)
3. **Cost Effective**: Stay within free tier limits (100 requests/month)
4. **Regional Analysis**: Better insights into Guinea's climate patterns

---

##  Data Collection Rate

- **Frequency**: Every 3 days at noon UTC  **OPTIMIZED FOR FREE TIER**
- **Cities**: 8 cities per run
- **API Calls**: 8 per run × ~10 runs/month = **~80 API calls/month**

 **Perfect for Free Tier**:

- Free tier allows 100 requests/month
- Current usage: ~80 calls/month
- **20 calls remaining** for testing and manual runs
- Safe margin to avoid hitting limits

**Schedule**: `'0 12 */3 * *'` (Runs on day 1, 4, 7, 10, 13, 16, 19, 22, 25, 28 of each month)

---

##  Quick Commands

### Check Service Status

```bash
docker-compose ps
```

### View Airflow Logs

```bash
docker-compose logs -f airflow-scheduler
```

### Access MinIO CLI

```bash
# List buckets
docker-compose exec minio mc ls local/

# List objects
docker-compose exec minio mc ls local/weather-data/raw --recursive
```

### Query PostgreSQL

```bash
docker-compose exec postgres psql -U airflow -d weather_db
```

### Restart Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart airflow-scheduler
```

---

##  Documentation

- **Complete Guide**: `MINIO_GUIDE.md`
- **Quick Start**: `QUICKSTART.md`
- **Main README**: `README.md`
- **Architecture**: `ARCHITECTURE.md`

---

##  Troubleshooting

### MinIO Console Not Accessible

```bash
# Check MinIO container
docker-compose logs minio

# Restart MinIO
docker-compose restart minio
```

### DAG Not Appearing in Airflow

```bash
# Check scheduler logs
docker-compose logs airflow-scheduler

# Restart scheduler
docker-compose restart airflow-scheduler
```

### Import Error: minio module not found

```bash
# Rebuild Airflow image
docker-compose build airflow-webserver

# Restart all Airflow services
docker-compose restart airflow-webserver airflow-scheduler airflow-worker
```

---

##  Next Steps

1. **Run the pipeline** and verify data in both MinIO and PostgreSQL
2. **Explore MinIO Console** to see your weather data files
3. **Use JupyterLab** to analyze the data
4. **Build dbt models** for Guinea-specific analytics
5. **Create dashboards** in Superset

---

## 📞 Need Help?

- Check `MINIO_GUIDE.md` for detailed MinIO documentation
- Review logs: `docker-compose logs [service-name]`
- Run verification: `./verify.sh`

---

**Your weather data pipeline is now optimized for Guinea! **

Enjoy collecting and analyzing weather data with:

-  Object storage (MinIO)
-  Structured database (PostgreSQL)
-  Automated orchestration (Airflow)
-  Data transformations (dbt)
-  Interactive analysis (JupyterLab)
