# Weather Data Pipeline with MinIO Object Storage

## Guinea Weather Data Collection

This project collects weather data specifically for cities in Guinea using Docker, MinIO object storage, PostgreSQL, Apache Airflow, dbt, and JupyterLab.

## 🗺 Guinea Cities Tracked

The pipeline collects weather data for the following cities in Guinea:

1. **Conakry** - Capital and largest city
2. **Kindia** - Kindia Region capital
3. **Kankan** - Kankan Region capital
4. **Nzerekore** - Nzerekore Region capital
5. **Labe** - Labé Region capital
6. **Mamou** - Mamou Region capital
7. **Boke** - Boké Region capital
8. **Siguiri** - Major city in Kankan Region

## 🏗 Architecture

```
┌─────────────────┐
│OpenWeatherMap API│
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────┐
│  Apache Airflow │────▶│    MinIO     │ (Object Storage)
│   (Scheduler)   │     │ weather-data │
└────────┬────────┘     └──────────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────┐
│   PostgreSQL    │◀───│     dbt      │ (Transformations)
│   (Database)    │     └──────────────┘
└─────────────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────┐
│   JupyterLab    │     │   Superset   │ (Analytics)
│   (Analysis)    │     │ (Dashboards) │
└─────────────────┘     └──────────────┘
```

## 📦 What's New: MinIO Integration

MinIO is used as an S3-compatible object storage layer to:

- **Store raw API responses** as JSON files
- **Organize data by date**: `raw/YYYY/MM/DD/location_timestamp.json`
- **Enable data lake architecture** for historical analysis
- **Provide backup** of original API responses
- **Support future analytics** without re-querying the API

### MinIO Storage Structure

```
weather-data/              # Bucket name
├── raw/                   # Raw API responses
│   ├── 2024/
│   │   ├── 01/
│   │   │   ├── 01/
│   │   │   │   ├── Conakry_20240101_120000.json
│   │   │   │   ├── Kindia_20240101_120000.json
│   │   │   │   └── ...
```

## Quick Start

### 1. Start All Services (Including MinIO)

```bash
# Start all Docker containers
docker-compose up -d

# Check service status
docker-compose ps
```

### 2. Access MinIO Console

MinIO Console is available at: **http://localhost:9001**

- **Username**: `minioadmin`
- **Password**: `minioadmin123`

You can browse, upload, and download objects through the web interface.

### 3. Initialize MinIO Storage

Run the MinIO setup DAG once to create the necessary buckets:

1. Go to Airflow UI: http://localhost:8080
2. Login with `admin` / `admin`
3. Find the DAG `minio_setup`
4. Click the "Play" button to trigger it
5. Verify the bucket was created in MinIO Console

### 4. Start Weather Data Collection

The `weather_data_ingestion` DAG now:

1. Fetches weather data from OpenWeatherMap API
2. **Saves raw JSON to MinIO** (NEW!)
3. Transforms and inserts into PostgreSQL
4. Runs quality checks

```bash
# The DAG runs automatically every hour
# Or trigger manually from Airflow UI
```

## Configuration

All MinIO settings are in `.env`:

```bash
# MinIO Configuration
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin123
MINIO_ENDPOINT=minio:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123
MINIO_BUCKET=weather-data
```

## Services & Ports

| Service       | URL                   | Credentials                |
| ------------- | --------------------- | -------------------------- |
| MinIO API     | http://localhost:9000 | minioadmin / minioadmin123 |
| MinIO Console | http://localhost:9001 | minioadmin / minioadmin123 |
| Airflow       | http://localhost:8080 | admin / admin              |
| JupyterLab    | http://localhost:8888 | token (check logs)         |
| PostgreSQL    | localhost:5432        | airflow / airflow          |
| Superset      | http://localhost:8088 | admin / admin              |

## Data Flow

1. **Collection** (Airflow DAG)

   - Fetches weather data every hour for all Guinea cities
   - Saves raw JSON to MinIO: `raw/YYYY/MM/DD/City_timestamp.json`
   - Inserts transformed data into PostgreSQL

2. **Storage**

   - **MinIO**: Raw JSON files (data lake)
   - **PostgreSQL**: Structured relational data

3. **Transformation** (dbt)

   - Creates staging models from raw data
   - Builds analytics models (daily summaries, trends, etc.)

4. **Analysis**
   - **JupyterLab**: Ad-hoc analysis and visualization
   - **Superset**: Interactive dashboards

## Project Structure

```
weatherData/
├── docker-compose.yml          # All services including MinIO
├── .env                        # Environment variables (MinIO creds)
├── airflow/
│   └── dags/
│       ├── minio_setup_dag.py        # MinIO initialization (NEW)
│       ├── weather_ingestion_dag.py   # Data collection (updated)
│       ├── dbt_transformation_dag.py  # dbt transformations
│       └── master_pipeline_dag.py     # Orchestration
├── scripts/
│   ├── fetch_weather_data.py   # MinIO integration (updated)
│   ├── ingest_to_postgres.py   # Database operations
│   ├── init-db.sh              # PostgreSQL setup
│   └── init_minio.py           # MinIO setup script (NEW)
├── dbt_project/
│   └── models/                 # Data transformations
└── notebooks/
    └── weather_analysis.ipynb  # Analysis notebook
```

## Verifying MinIO Storage

### Using MinIO Console (Web UI)

1. Open http://localhost:9001
2. Login with `minioadmin` / `minioadmin123`
3. Click on `weather-data` bucket
4. Browse the `raw/` folder to see stored JSON files

### Using Python

```python
from minio import Minio

client = Minio(
    'localhost:9000',
    access_key='minioadmin',
    secret_key='minioadmin123',
    secure=False
)

# List all objects
objects = client.list_objects('weather-data', recursive=True)
for obj in objects:
    print(f"{obj.object_name} ({obj.size} bytes)")
```

### Using MinIO Client (mc)

```bash
# Install MinIO client
brew install minio/stable/mc  # macOS
# or download from https://min.io/docs/minio/linux/reference/minio-mc.html

# Configure alias
mc alias set local http://localhost:9000 minioadmin minioadmin123

# List buckets
mc ls local

# List objects
mc ls local/weather-data/raw --recursive

# Download a file
mc cp local/weather-data/raw/2024/01/01/Conakry_20240101_120000.json ./
```

## 🧪 Testing the Pipeline

```bash
# 1. Check all containers are running
docker-compose ps

# 2. Initialize MinIO (first time only)
# Go to Airflow UI and trigger 'minio_setup' DAG

# 3. Trigger weather data collection
# Go to Airflow UI and trigger 'weather_data_ingestion' DAG

# 4. Check MinIO for new files
# Open MinIO Console at http://localhost:9001

# 5. Query PostgreSQL to verify data
docker-compose exec postgres psql -U airflow -d weather_db -c \
  "SELECT location, observation_time, temperature FROM raw.weather_data ORDER BY observation_time DESC LIMIT 10;"
```

## Benefits of This Architecture

1. **Data Lake**: Raw JSON files preserved in MinIO for future reprocessing
2. **Cost Efficiency**: Reduce API calls by querying historical data from MinIO
3. **Scalability**: Object storage scales better than relational databases for raw data
4. **Flexibility**: Easy to reprocess data with different transformations
5. **Compliance**: Original data preserved for audit trails
6. **Performance**: PostgreSQL optimized for queries, MinIO for storage

## Maintenance

### Rebuild Airflow with MinIO Support

After updating requirements:

```bash
# Rebuild Airflow image
docker-compose build airflow-webserver

# Restart all Airflow services
docker-compose restart airflow-webserver airflow-scheduler airflow-worker
```

### Clean Up Old Data

```bash
# Clean MinIO data (careful!)
mc rm --recursive --force local/weather-data/raw/2024/01/

# Clean PostgreSQL data
docker-compose exec postgres psql -U airflow -d weather_db -c \
  "TRUNCATE TABLE raw.weather_data;"
```

### Monitor Storage Usage

```bash
# Check MinIO storage
mc du local/weather-data

# Check PostgreSQL size
docker-compose exec postgres psql -U airflow -d weather_db -c \
  "SELECT pg_size_pretty(pg_database_size('weather_db'));"
```

## About Guinea

Guinea is a country in West Africa with diverse geography:

- **Capital**: Conakry (coastal)
- **Climate**: Tropical with rainy and dry seasons
- **Regions**: 8 administrative regions
- **Geography**: Coastal lowlands, highland interior, savanna

Tracking weather across these cities provides insights into:

- Regional climate variations
- Seasonal patterns
- Temperature and precipitation trends
- Humidity and wind patterns

## Contributing

To add more cities or modify data collection:

1. Edit `airflow/dags/weather_ingestion_dag.py`
2. Update the `CITIES` list
3. Restart Airflow services

```python
CITIES = [
    "Conakry",
    "Kindia",
    # Add more cities here
]
```

## Additional Resources

- [OpenWeatherMap API Documentation](https://openweathermap.org/api)
- [MinIO Documentation](https://min.io/docs/minio/linux/index.html)
- [Apache Airflow Documentation](https://airflow.apache.org/docs/)
- [dbt Documentation](https://docs.getdbt.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

## License

This project is for educational and research purposes.

---

**Built with ❤ for Guinea Weather Analysis**
