#  Quick Start Guide

## Overview

This is a complete weather data analytics platform using modern data engineering tools, all running in Docker containers.

## What's Included?

### Services

- **PostgreSQL**: Database for storing weather data
- **Apache Airflow**: Workflow orchestration
- **dbt**: Data transformation
- **Apache Superset**: Business intelligence and dashboards
- **JupyterLab**: Interactive data analysis
- **Redis**: Airflow task queue

### Features

- Automated weather data collection from Weatherstack API
- Data quality checks
- Scheduled data transformations
- Pre-built analytics models
- Real-time dashboards
- Jupyter notebooks for analysis

## Installation (5 Minutes)

### Prerequisites

1. **Docker Desktop** - [Download here](https://www.docker.com/products/docker-desktop/)
2. **Weatherstack API Key** - [Get free key](https://weatherstack.com/) (250-1000 requests/month)

### Step 1: Get Your API Key

```
1. Go to https://weatherstack.com/
2. Sign up for free account
3. Copy your API access key
```

### Step 2: Setup

```bash
# Navigate to project
cd /Users/balde/Desktop/Guinea/weatherData

# Run setup script (Fish shell)
./setup.fish

# OR for Bash/Zsh
./setup.sh
```

The script will:

-  Check Docker installation
-  Create environment file
-  Build Docker images
-  Start all services
-  Initialize databases

### Step 3: Add API Key

Edit the `.env` file:

```bash
nano .env
```

Replace `your_api_key_here` with your actual Weatherstack API key.

## Access Your Services

| Service        | URL                   | Credentials       |
| -------------- | --------------------- | ----------------- |
| **Airflow**    | http://localhost:8080 | admin / admin     |
| **Superset**   | http://localhost:8088 | admin / admin     |
| **JupyterLab** | http://localhost:8888 | (no password)     |
| **PostgreSQL** | localhost:5432        | airflow / airflow |

## First Steps

### 1. Start Data Collection (Airflow)

1. Open Airflow: http://localhost:8080
2. Login with `admin` / `admin`
3. Find these DAGs:

   - `weather_data_ingestion` - Collects data hourly
   - `dbt_weather_transformation` - Transforms data every 6 hours
   - `weather_master_pipeline` - Orchestrates everything

4. Enable DAGs by toggling the switch ⏵
5. Click ▶ to trigger `weather_master_pipeline` manually

6. Monitor progress:
   - Click on DAG name
   - View "Graph" or "Tree" view
   - Green = Success, Red = Failed

### 2. Explore Data (JupyterLab)

1. Open JupyterLab: http://localhost:8888
2. Open: `work/weather_analysis.ipynb`
3. Run cells to:
   - Load weather data
   - Create visualizations
   - Analyze patterns
   - Export results

### 3. Create Dashboard (Superset)

1. Open Superset: http://localhost:8088
2. Login with `admin` / `admin`

3. **Add Database Connection:**

   - Go to: Data → Databases → + Database
   - Select: PostgreSQL
   - URI: `postgresql://airflow:airflow@postgres:5432/weather_db`
   - Click "Test Connection" → Save

4. **Create Datasets:**

   - Go to: Data → Datasets → + Dataset
   - Database: `weather_db`
   - Schema: `analytics`
   - Tables to add:
     - `weather_daily_summary`
     - `weather_location_summary`
     - `weather_hourly_summary`
     - `weather_trends`

5. **Create Charts:**

   - Go to: Charts → + Chart
   - Select dataset: `weather_daily_summary`
   - Chart type: Line Chart
   - X-axis: `date`
   - Y-axis: `avg_temperature`
   - Group by: `location`
   - Click "Update Chart" → Save

6. **Build Dashboard:**
   - Go to: Dashboards → + Dashboard
   - Add your saved charts
   - Arrange and resize
   - Save dashboard

## Data Flow

```
Weatherstack API
       ↓
   [Python Script]
       ↓
   [PostgreSQL - raw.weather_data]
       ↓
   [dbt Transformations]
       ↓
   [Analytics Tables]
       ├─ weather_daily_summary
       ├─ weather_hourly_summary
       ├─ weather_location_summary
       └─ weather_trends
       ↓
   [Superset / JupyterLab]
```

## Tracked Cities

Default cities (edit in `airflow/dags/weather_ingestion_dag.py`):

- **Guinea**: Conakry, Kindia, Kankan, Nzerekore, Labe
- **International**: Paris, New York, London, Tokyo, Sydney

## Analytics Tables

### 1. weather_daily_summary

Daily aggregated weather by location:

- Average, min, max temperature
- Humidity, wind speed, pressure
- Total precipitation
- Most common weather condition

### 2. weather_hourly_summary

Hourly weather aggregations for recent data

### 3. weather_location_summary

Overall statistics per location:

- All-time averages
- Temperature extremes
- Total observations

### 4. weather_trends

Time-series analysis with:

- 7-day moving averages
- 30-day moving averages
- Day-over-day changes

## Common Commands

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f airflow-webserver
docker-compose logs -f postgres

# Last 50 lines
docker-compose logs --tail=50 airflow-scheduler
```

### Restart Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart airflow-webserver
docker-compose restart superset
```

### Stop Everything

```bash
# Stop services (keeps data)
docker-compose down

# Stop and remove all data
docker-compose down -v
```

### Access Database

```bash
# PostgreSQL CLI
docker-compose exec postgres psql -U airflow -d weather_db

# Run SQL query
docker-compose exec postgres psql -U airflow -d weather_db -c "SELECT COUNT(*) FROM raw.weather_data;"
```

### Run dbt Manually

```bash
# Enter dbt container
docker-compose exec dbt bash

# Run models
dbt run --profiles-dir /usr/app/dbt

# Run tests
dbt test --profiles-dir /usr/app/dbt

# Generate docs
dbt docs generate --profiles-dir /usr/app/dbt
```

## Troubleshooting

### Services Won't Start

```bash
# Check Docker is running
docker info

# Check available resources
docker stats

# Rebuild images
docker-compose build --no-cache
docker-compose up -d
```

### Airflow Issues

```bash
# Reset Airflow database
docker-compose down
docker-compose up airflow-init
docker-compose up -d
```

### Out of Memory

- Increase Docker memory in Docker Desktop settings
- Recommended: 8GB+ RAM for Docker

### DAG Not Appearing

- Check syntax: `docker-compose exec airflow-webserver airflow dags list`
- View import errors in Airflow UI
- Check logs: `docker-compose logs airflow-scheduler`

### Database Connection Failed

- Verify postgres is running: `docker-compose ps postgres`
- Check credentials in `.env` file
- Restart postgres: `docker-compose restart postgres`

## Customization

### Add More Cities

Edit `airflow/dags/weather_ingestion_dag.py`:

```python
CITIES = [
    "Conakry",
    "YourCity",
    # Add more...
]
```

### Change Schedule

Edit DAG files:

- `@hourly` - Every hour
- `@daily` - Daily at midnight
- `0 */6 * * *` - Every 6 hours
- `0 0 * * 0` - Weekly on Sunday

### Add Custom dbt Model

1. Create file: `dbt_project/models/marts/my_model.sql`
2. Write SQL using `{{ ref('stg_weather_data') }}`
3. Run: `docker-compose exec dbt dbt run`

## Best Practices

### 1. API Usage

- Free tier: 250-1000 requests/month
- Hourly schedule = ~720 requests/month per city
- Monitor usage on Weatherstack dashboard

### 2. Data Management

- Raw data grows quickly
- Consider data retention policy
- Archive old data regularly

### 3. Security

- Change default passwords in production
- Use secrets management for API keys
- Don't commit `.env` file to git

### 4. Monitoring

- Check Airflow daily for failed tasks
- Set up email alerts for failures
- Monitor disk space usage

## Next Steps

1.  **Run your first pipeline**
2.  **Explore data in JupyterLab**
3.  **Create your first Superset dashboard**
4.  Add more cities to track
5.  Create custom dbt models
6.  Set up automated reports
7.  Add data quality tests

## Resources

- [Weatherstack API Docs](https://weatherstack.com/documentation)
- [Airflow Documentation](https://airflow.apache.org/docs/)
- [dbt Documentation](https://docs.getdbt.com/)
- [Superset Documentation](https://superset.apache.org/docs/intro)

## Need Help?

1. Check logs: `docker-compose logs -f`
2. Review Airflow task logs in UI
3. Verify environment variables in `.env`
4. Ensure Docker has enough resources
5. Check README.md for detailed documentation

---

**Happy Weather Tracking! **
