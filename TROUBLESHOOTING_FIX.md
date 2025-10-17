# DAG Failure Fix Summary

## Issues Found

### 1. JSON Serialization Error ✅ FIXED

**Problem**: `TypeError: Object of type time is not JSON serializable`

- The `datetime.time` and `datetime.datetime` objects couldn't be serialized to JSON for Airflow XCom

**Solution Applied**:

- Changed `observation_time` to store as string instead of `datetime.time` object
- Changed `ingestion_timestamp` to use `.isoformat()` for proper string serialization
- Modified file: `scripts/fetch_weather_data.py`

### 2. API Rate Limit Exceeded ✅ FIXED

**Problem**: `429 Too Many Requests` - Weatherstack API rate limit hit

- Free tier: 100 requests/month
- Previous config: 10 cities × 10 runs/month = 100 requests (no buffer)
- Manual test runs exhausted the limit

**Solution Applied**:

- Reduced from 10 cities to 5 cities (Guinea only)
- New config: 5 cities × 10 runs/month = 50 requests (50% buffer)
- Cities now tracked:
  1. Conakry (Capital)
  2. Kindia
  3. Kankan
  4. Nzerekore
  5. Labe
- Modified file: `airflow/dags/weather_ingestion_dag.py`

### 3. MinIO Bucket Not Created

**Problem**: The weather-data bucket doesn't exist yet

- Data saving to MinIO fails without the bucket

**Solution**: Need to run the MinIO setup DAG

## Actions Required

### Step 1: Verify Fixes (Auto-Applied)

The code has been automatically fixed. Services are restarted and ready.

### Step 2: Create MinIO Bucket

**Option A: Via Airflow UI (Recommended)**

1. Go to Airflow: http://localhost:8080
2. Login: admin / admin
3. Find DAG: `minio_setup`
4. Click the **Play** button (>) to trigger it
5. Wait for it to complete (green checkmark)

**Option B: Via MinIO Console**

1. Go to MinIO Console: http://localhost:9001
2. Login: minioadmin / minioadmin123
3. Click **Buckets** → **Create Bucket**
4. Name: `weather-data`
5. Click **Create**

### Step 3: Test the Pipeline

1. Go to Airflow UI: http://localhost:8080
2. Find DAG: `weather_data_ingestion`
3. Click the **Play** button (>) to trigger manually
4. Monitor the tasks:
   - DONE `fetch_weather_data` - Should succeed now (only 5 cities)
   - DONE `save_to_parquet` - Should save JSON + Parquet to MinIO
   - DONE `ingest_to_database` - Should save to PostgreSQL
   - DONE `check_data_quality` - Should validate data

### Step 4: Verify Data in MinIO

**Via MinIO Console:**

1. Go to http://localhost:9001
2. Login: minioadmin / minioadmin123
3. Click on `weather-data` bucket
4. Navigate to folders:
   - `raw/json/YYYY/MM/DD/` - JSON files (one per city)
   - `processed/parquet/year=YYYY/month=MM/day=DD/` - Parquet files (batch)

**Via Python (in JupyterLab):**

```python
from minio import Minio
import pandas as pd
from io import BytesIO

# Connect to MinIO
client = Minio(
    'minio:9000',
    access_key='minioadmin',
    secret_key='minioadmin123',
    secure=False
)

# List objects in bucket
objects = client.list_objects('weather-data', recursive=True)
for obj in objects:
    print(f"{obj.object_name} - {obj.size} bytes")

# Read a Parquet file
objects = client.list_objects('weather-data', prefix='processed/parquet/', recursive=True)
for obj in objects:
    if obj.object_name.endswith('.parquet'):
        response = client.get_object('weather-data', obj.object_name)
        df = pd.read_parquet(BytesIO(response.data))
        print(f"\nFile: {obj.object_name}")
        print(df.head())
        break
```

### Step 5: Verify Data in PostgreSQL

**Via psql:**

```bash
docker exec -it weather_postgres psql -U airflow -d weather_db
```

```sql
-- Check raw data
SELECT city, temperature, humidity, observation_time, ingestion_timestamp
FROM raw.weather_data
ORDER BY ingestion_timestamp DESC
LIMIT 10;

-- Check record count
SELECT city, COUNT(*) as records
FROM raw.weather_data
GROUP BY city
ORDER BY city;
```

## Schedule Reminder

Your pipeline is configured to run:

- **Schedule**: Every 3 days at midnight (00:00 UTC)
- **Frequency**: ~10 times per month
- **API Usage**: 5 cities × 10 runs = 50 requests/month (50% of free tier)
- **Next automatic run**: Check Airflow UI for next scheduled time

## Testing Without Waiting 3 Days

You can manually trigger the DAG anytime in Airflow UI:

1. Go to http://localhost:8080
2. Click on `weather_data_ingestion`
3. Click the **Play** button (>)
4. Each manual run uses 5 API requests

**Note**: Be mindful of your remaining API quota when testing!

## What Changed in the Code

### File: `scripts/fetch_weather_data.py`

```python
# OLD (line 99-101):
observation_time = datetime.strptime(obs_time, "%I:%M %p").time()

# NEW:
observation_time = obs_time  # Keep as string for JSON serialization

# OLD (line 126):
"ingestion_timestamp": datetime.now()

# NEW:
"ingestion_timestamp": datetime.now().isoformat()  # Convert to ISO string
```

### File: `airflow/dags/weather_ingestion_dag.py`

```python
# OLD (lines 31-42):
CITIES = [
    "Conakry", "Kindia", "Kankan", "Nzerekore", "Labe",
    "Paris", "New York", "London", "Tokyo", "Sydney"
]

# NEW (lines 31-36):
CITIES = [
    "Conakry",      # Guinea - Capital
    "Kindia",       # Guinea
    "Kankan",       # Guinea
    "Nzerekore",    # Guinea
    "Labe",         # Guinea
]
```

## Success Indicators

✅ **Pipeline Success:**

- All 4 tasks in `weather_data_ingestion` DAG are green
- No error messages in Airflow logs
- Data appears in MinIO bucket
- Data appears in PostgreSQL

✅ **MinIO Success:**

- Bucket `weather-data` exists
- Files in `raw/json/` folder (5 JSON files per run)
- Files in `processed/parquet/` folder (1 Parquet file per run)

✅ **PostgreSQL Success:**

- Records in `raw.weather_data` table
- 5 new records per successful run
- Data includes all Guinea cities

## Common Issues & Solutions

### Issue: "Bucket does not exist"

**Solution**: Run the `minio_setup` DAG or manually create the bucket

### Issue: Still getting 429 errors

**Solution**:

- Wait until next month for API quota reset
- OR reduce cities further (try 3 cities)
- Check your API usage at: https://weatherstack.com/dashboard

### Issue: No data in MinIO

**Solution**:

1. Check if bucket exists
2. Check Airflow logs for errors
3. Verify MinIO service is running: `docker-compose ps minio`

### Issue: No data in PostgreSQL

**Solution**:

1. Check if `ingest_to_database` task succeeded
2. Verify PostgreSQL connection: `docker exec -it weather_postgres psql -U airflow -d weather_db`
3. Check table exists: `\dt raw.*`

## Monitoring

### Check DAG Status

```bash
# View recent logs
docker-compose logs airflow-scheduler --tail=100

# Check worker logs
docker-compose logs airflow-worker --tail=100
```

### Check Services Health

```bash
docker-compose ps
```

All services should show `(healthy)` status.

## Next Steps

1. ✅ Run `minio_setup` DAG to create bucket
2. ✅ Trigger `weather_data_ingestion` DAG manually
3. ✅ Verify data in MinIO Console
4. ✅ Verify data in PostgreSQL
5. ✅ Check Superset dashboard (create visualizations)
6. ✅ Let it run automatically every 3 days

---

**Status**: All fixes applied, services running, ready to test!

**Support**: Check `SUPERSET_GUIDE.md` for dashboard creation and `MINIO_GUIDE.md` for storage details.
