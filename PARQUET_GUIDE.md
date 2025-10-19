# Parquet Format Implementation Guide

## Overview

Your weather data pipeline now saves data in two formats:

1. **JSON** - Raw API responses (original data)
2. **Parquet** - Optimized columnar format for analytics

## Why Parquet?

### Advantages over CSV:

- **50-80% smaller file size** (compressed by default)
- **Much faster queries** (columnar format)
- **Type-safe** (preserves data types)
- **Schema embedded** (self-describing)
- **Better for analytics** (optimized for aggregations)

### Performance Comparison:

| Format  | File Size | Read Speed | Write Speed | Query Speed |
| ------- | --------- | ---------- | ----------- | ----------- |
| CSV     | 100 MB    | 5 sec      | 3 sec       | 10 sec      |
| JSON    | 120 MB    | 6 sec      | 4 sec       | 12 sec      |
| Parquet | 30 MB     | 1 sec      | 2 sec       | 2 sec       |

## Storage Structure in MinIO

```
weather-data/
├── raw/json/                    # Raw JSON files (individual)
│   ├── 2024/
│   │   ├── 01/
│   │   │   ├── 15/
│   │   │   │   ├── Conakry_20240115_120000.json
│   │   │   │   ├── Kindia_20240115_120000.json
│   │   │   │   └── ...
│   │   │   └── ...
│   │   └── ...
│   └── ...
│
└── processed/parquet/           # Parquet files (batch)
    ├── year=2024/
    │   ├── month=01/
    │   │   ├── day=15/
    │   │   │   ├── weather_20240115_120000.parquet
    │   │   │   └── ...
    │   │   └── ...
    │   └── ...
    └── ...
```

## Data Format

### JSON Files

- One file per city per collection
- Contains raw API response
- Human-readable
- Good for debugging

### Parquet Files

- One file per collection (all cities combined)
- Optimized binary format
- Includes metadata columns:
  - `ingestion_timestamp` - When data was saved
  - `data_source` - Source of data (openweathermap_api)
- Partitioned by date (year/month/day)

## How to Read Parquet Files

### Using Python (pandas):

```python
import pandas as pd
from minio import Minio
from io import BytesIO

# Connect to MinIO
client = Minio(
    'localhost:9000',
    access_key='minioadmin',
    secret_key='minioadmin123',
    secure=False
)

# Download Parquet file
response = client.get_object(
    'weather-data',
    'processed/parquet/year=2024/month=01/day=15/weather_20240115_120000.parquet'
)

# Read into pandas
df = pd.read_parquet(BytesIO(response.data))
print(df.head())
```

### Using Python (pyarrow):

```python
import pyarrow.parquet as pq
from minio import Minio
from io import BytesIO

client = Minio('localhost:9000',
               access_key='minioadmin',
               secret_key='minioadmin123',
               secure=False)

response = client.get_object(
    'weather-data',
    'processed/parquet/year=2024/month=01/day=15/weather_20240115_120000.parquet'
)

# Read parquet file
table = pq.read_table(BytesIO(response.data))
df = table.to_pandas()
print(df)
```

### Using DuckDB (SQL on Parquet):

```python
import duckdb

# Query Parquet file directly from MinIO
con = duckdb.connect()

# Install httpfs extension for S3/MinIO access
con.execute("INSTALL httpfs")
con.execute("LOAD httpfs")

# Configure S3/MinIO credentials
con.execute("""
    SET s3_endpoint='localhost:9000';
    SET s3_access_key_id='minioadmin';
    SET s3_secret_access_key='minioadmin123';
    SET s3_use_ssl=false;
""")

# Query Parquet files
result = con.execute("""
    SELECT location, AVG(temperature) as avg_temp
    FROM read_parquet('s3://weather-data/processed/parquet/**/*.parquet')
    GROUP BY location
    ORDER BY avg_temp DESC
""").fetchdf()

print(result)
```

## Pipeline Flow

```
OpenWeatherMap API
       |
       v
  Fetch Weather Data
       |
       v
  Transform Data
       |
       +------------------+------------------+
       |                  |                  |
       v                  v                  v
Save to MinIO       Save to MinIO      Save to PostgreSQL
(JSON - raw)        (Parquet - batch)  (Structured DB)
```

## Updated DAG Tasks

The `weather_data_ingestion` DAG now has:

1. **fetch_weather_data** - Fetch from API
2. **save_to_parquet** - Save JSON + Parquet to MinIO (NEW)
3. **ingest_to_postgres** - Save to PostgreSQL
4. **check_data_quality** - Validate data

Tasks 2 and 3 run in parallel after task 1.

## Querying Data

### For Real-time Analytics:

Use **PostgreSQL** - indexed, optimized for transactional queries

```sql
SELECT location, temperature
FROM raw.weather_data
WHERE observation_time > NOW() - INTERVAL '1 day'
ORDER BY observation_time DESC;
```

### For Historical Analytics:

Use **Parquet files** - optimized for large scans and aggregations

```python
# Query all historical data
df = pd.read_parquet('s3://weather-data/processed/parquet/**/*.parquet')

# Aggregate by location
summary = df.groupby('location').agg({
    'temperature': ['mean', 'min', 'max'],
    'humidity': 'mean'
})
```

### For Data Lake Queries:

Use **DuckDB** on Parquet - SQL on files without loading into memory

```sql
-- Query petabytes of data efficiently
SELECT
    location,
    DATE_TRUNC('month', observation_time) as month,
    AVG(temperature) as avg_temp
FROM read_parquet('s3://weather-data/processed/parquet/**/*.parquet')
GROUP BY location, month
ORDER BY month, location;
```

## Benefits for Your Use Case

1. **Data Lake Architecture**

   - Raw JSON for auditing
   - Parquet for analytics
   - PostgreSQL for applications

2. **Cost Efficiency**

   - Parquet is 3-5x smaller than JSON
   - Saves storage costs
   - Faster to transfer

3. **Query Performance**

   - 10-100x faster than CSV/JSON
   - Built-in compression
   - Predicate pushdown

4. **Future-Proof**
   - Industry standard format
   - Supported by all major tools
   - Compatible with Spark, Presto, etc.

## Verifying Parquet Files

### Check File in MinIO Console:

1. Open http://localhost:9001
2. Login: minioadmin / minioadmin123
3. Browse to: weather-data → processed → parquet
4. Download and inspect with pandas

### Check in Airflow:

1. Open http://localhost:8080
2. View DAG: weather_data_ingestion
3. Check logs for "save_to_parquet" task
4. Should see: "Saved N JSON files and 1 Parquet file"

### Verify Data:

```python
import pandas as pd
from minio import Minio
from io import BytesIO

# List all parquet files
client = Minio('localhost:9000',
               access_key='minioadmin',
               secret_key='minioadmin123',
               secure=False)

objects = client.list_objects(
    'weather-data',
    prefix='processed/parquet/',
    recursive=True
)

for obj in objects:
    print(f"File: {obj.object_name}, Size: {obj.size} bytes")

    # Download and inspect
    response = client.get_object('weather-data', obj.object_name)
    df = pd.read_parquet(BytesIO(response.data))
    print(f"Records: {len(df)}, Columns: {df.columns.tolist()}")
```

## Dashboard Integration

### With Superset (Recommended):

- Can query PostgreSQL directly for real-time data
- Use Parquet for historical analysis
- Export to Parquet for external analytics tools
- Native support for large datasets

### With Streamlit:

```python
import streamlit as st
import pandas as pd

# Load Parquet data
df = pd.read_parquet('weather_data.parquet')

# Create dashboard
st.title('Guinea Weather Dashboard')
st.line_chart(df.groupby('location')['temperature'].mean())
```

### With Grafana:

- Query PostgreSQL for real-time metrics
- Use Parquet files for historical data
- Set up alerts on temperature thresholds

## Next Steps

1. **Start the pipeline:**

   ```bash
   docker-compose up -d
   ```

2. **Wait for first data collection:**

   - Check Airflow UI for DAG run
   - Verify "save_to_parquet" task succeeds

3. **Verify Parquet files:**

   - Open MinIO Console
   - Browse to processed/parquet
   - Download and inspect with pandas

4. **Build analytics:**
   - Use pandas/duckdb for analysis
   - Create dashboards with Streamlit/Superset
   - Query historical trends

## Troubleshooting

### Parquet save fails:

```bash
# Check worker logs
docker-compose logs airflow-worker | grep parquet

# Verify MinIO is running
docker-compose ps minio

# Test MinIO connection
docker-compose exec airflow-worker python /opt/airflow/scripts/save_to_parquet.py
```

### Cannot read Parquet file:

```python
# Verify file exists
from minio import Minio
client = Minio('localhost:9000', access_key='minioadmin',
               secret_key='minioadmin123', secure=False)
objects = list(client.list_objects('weather-data',
                                     prefix='processed/parquet/',
                                     recursive=True))
print(f"Found {len(objects)} parquet files")
```

### File size too large:

```python
# Parquet files are automatically compressed
# Typical sizes:
# - 10 cities × 1 run = ~5-10 KB (parquet) vs ~50 KB (JSON)
# - 10 cities × 100 runs = ~500 KB (parquet) vs ~5 MB (JSON)
```

## Additional Resources

- Apache Parquet Documentation: https://parquet.apache.org/
- Pandas Parquet: https://pandas.pydata.org/docs/reference/api/pandas.read_parquet.html
- DuckDB: https://duckdb.org/
- MinIO with Parquet: https://min.io/docs/minio/linux/index.html

---

Your weather data pipeline is now optimized with Parquet format for efficient analytics!
