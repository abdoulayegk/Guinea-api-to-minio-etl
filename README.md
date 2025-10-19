# Weather Data Analytics Project

A comprehensive data engineering project for collecting, processing, and visualizing weather data using Docker, Apache Airflow, dbt, PostgreSQL, and Apache Superset.

## Project Overview

This project implements a complete data pipeline that:

1. Fetches weather data from the OpenWeatherMap API
2. Stores raw data in PostgreSQL
3. Transforms data using dbt
4. Orchestrates workflows with Apache Airflow
5. Visualizes insights using Apache Superset
6. Provides JupyterLab for ad-hoc analysis

## Architecture

```
OpenWeatherMap API
      ↓
[Data Ingestion (Python)]
      ↓
[PostgreSQL Database]
      ↓
[dbt Transformations]
      ↓
[Analytics Tables]
      ↓
[Apache Superset Dashboard]
      ↓
[Apache Airflow (Orchestration)]
```

## Prerequisites

- Docker Desktop for Mac (latest version)
- OpenWeatherMap API key (free tier available at https://openweathermap.org/)
- At least 8GB RAM allocated to Docker
- At least 20GB free disk space

## Installation & Setup

### 1. Install Docker Desktop for macOS

1. Download Docker Desktop from https://www.docker.com/products/docker-desktop/
2. Install and launch Docker Desktop
3. Verify installation:
   ```bash
   docker --version
   docker-compose --version
   ```

### 2. Clone and Setup Project

```bash
# Navigate to project directory
cd /Users/balde/Desktop/Guinea/weatherData

# Create environment file
cp .env.example .env

# Edit .env and add your OpenWeatherMap API key
nano .env
# Replace 'your_api_key_here' with your actual API key
```

### 3. Get OpenWeatherMap API Key

1. Visit https://openweathermap.org/
2. Sign up for a free account
3. Copy your API access key
4. Add it to your `.env` file:
   ```
   OPENWEATHER_API_KEY=your_actual_api_key_here
   ```

### 4. Build and Start Services

```bash
# Build Docker images
docker-compose build

# Start all services
docker-compose up -d

# Check service status
docker-compose ps
```

### 5. Initialize Services

Wait for all services to start (this may take 5-10 minutes on first run):

```bash
# Check Airflow initialization
docker-compose logs -f airflow-init

# Once complete, verify services are healthy
docker-compose ps
```

## Accessing Services

### Apache Airflow

- **URL**: http://localhost:8080
- **Username**: `admin`
- **Password**: `admin`
- **Purpose**: Workflow orchestration and monitoring

### Apache Superset

- **URL**: http://localhost:8088
- **Username**: `admin`
- **Password**: `admin`
- **Purpose**: Data visualization and dashboards

### JupyterLab

- **URL**: http://localhost:8888
- **Password**: None (token-free access)
- **Purpose**: Ad-hoc data analysis

### PostgreSQL Database

- **Host**: `localhost`
- **Port**: `5432`
- **Database**: `weather_db`
- **Username**: `airflow`
- **Password**: `airflow`

## Project Structure

```
weatherData/
├── docker-compose.yml          # Docker services configuration
├── Dockerfile.airflow          # Airflow container
├── Dockerfile.dbt             # dbt container
├── Dockerfile.superset        # Superset container
├── requirements.airflow.txt   # Python dependencies
├── .env.example              # Environment variables template
├── airflow/
│   └── dags/
│       ├── weather_ingestion_dag.py      # Data ingestion DAG
│       ├── dbt_transformation_dag.py     # dbt transformation DAG
│       └── master_pipeline_dag.py        # Master orchestration DAG
├── dbt_project/
│   ├── dbt_project.yml        # dbt project configuration
│   ├── profiles.yml           # dbt connection profiles
│   ├── models/
│   │   ├── sources.yml        # Source definitions
│   │   ├── staging/
│   │   │   └── stg_weather_data.sql
│   │   └── marts/
│   │       ├── weather_daily_summary.sql
│   │       ├── weather_hourly_summary.sql
│   │       ├── weather_location_summary.sql
│   │       └── weather_trends.sql
├── scripts/
│   ├── init-db.sh            # Database initialization
│   ├── fetch_weather_data.py # Weather API client
│   └── ingest_to_postgres.py # Data ingestion script
└── notebooks/                 # JupyterLab notebooks
```

## Using the Pipeline

### 1. Enable and Run DAGs in Airflow

1. Open Airflow UI: http://localhost:8080
2. Log in with admin/admin
3. Enable the following DAGs:
   - `weather_data_ingestion` - Runs hourly
   - `dbt_weather_transformation` - Runs every 6 hours
   - `weather_master_pipeline` - Orchestrates full pipeline every 6 hours

4. Manually trigger the master pipeline:
   - Click on `weather_master_pipeline`
   - Click the "Play" button to trigger
   - Monitor progress in the Graph view

### 2. Run dbt Models Manually

```bash
# Enter dbt container
docker-compose exec dbt bash

# Run dbt commands
dbt run --profiles-dir /usr/app/dbt
dbt test --profiles-dir /usr/app/dbt
dbt docs generate --profiles-dir /usr/app/dbt
```

### 3. Create Superset Dashboard

1. Open Superset: http://localhost:8088
2. Log in with admin/admin
3. Add database connection:
   - Go to Data → Databases → + Database
   - Select PostgreSQL
   - SQLAlchemy URI: `postgresql://airflow:airflow@postgres:5432/weather_db`
   - Test connection and Save

4. Create datasets:
   - Go to Data → Datasets → + Dataset
   - Select `weather_db` database
   - Select schema: `analytics`
   - Select tables:
     - `weather_daily_summary`
     - `weather_hourly_summary`
     - `weather_location_summary`
     - `weather_trends`

5. Create charts and dashboard:
   - Go to Charts → + Chart
   - Select dataset and visualization type
   - Configure and save chart
   - Add charts to a new dashboard

### 4. Use JupyterLab for Analysis

1. Open JupyterLab: http://localhost:8888
2. Create a new Python notebook
3. Example analysis:

```python
import pandas as pd
from sqlalchemy import create_engine

# Connect to database
engine = create_engine('postgresql://airflow:airflow@postgres:5432/weather_db')

# Query data
df = pd.read_sql('SELECT * FROM analytics.weather_daily_summary', engine)

# Analyze
print(df.describe())
print(df.groupby('location')['avg_temperature'].mean())
```

## DAG Dependencies

The master pipeline orchestrates the following workflow:

```
pipeline_start
      ↓
trigger_weather_ingestion (Runs hourly)
      ├─ fetch_weather_data
      ├─ ingest_to_postgres
      └─ check_data_quality
      ↓
wait_for_ingestion
      ↓
trigger_dbt_transformation (Runs every 6 hours)
      ├─ check_source_data
      ├─ dbt_deps
      ├─ dbt_seed
      ├─ dbt_run
      ├─ dbt_test
      └─ dbt_docs_generate
      ↓
wait_for_transformation
      ↓
pipeline_complete
```

## dbt Models

### Staging Layer

- **stg_weather_data**: Cleaned and standardized raw weather data

### Marts Layer (Analytics)

- **weather_daily_summary**: Daily aggregated weather metrics by location
- **weather_hourly_summary**: Hourly aggregated weather metrics
- **weather_location_summary**: Overall statistics per location
- **weather_trends**: Time-series analysis with moving averages

## Monitoring & Troubleshooting

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f airflow-webserver
docker-compose logs -f postgres
docker-compose logs -f superset

# Last 100 lines
docker-compose logs --tail=100 airflow-scheduler
```

### Check Service Health

```bash
# Check running containers
docker-compose ps

# Check resource usage
docker stats

# Restart a service
docker-compose restart airflow-webserver
```

### Common Issues

1. **Airflow webserver not starting**
   - Check logs: `docker-compose logs airflow-webserver`
   - Wait longer for database initialization
   - Restart: `docker-compose restart airflow-webserver`

2. **DAG import errors**
   - Check DAG syntax: `docker-compose exec airflow-webserver airflow dags list`
   - View parsing errors in Airflow UI

3. **Database connection issues**
   - Verify postgres is healthy: `docker-compose ps postgres`
   - Check credentials in `.env` file
   - Restart postgres: `docker-compose restart postgres`

4. **Out of memory**
   - Increase Docker memory allocation in Docker Desktop settings
   - Reduce number of Airflow workers

## Stopping and Cleaning Up

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (deletes all data)
docker-compose down -v

# Remove images
docker-compose down --rmi all
```

## Customization

### Add More Cities

Edit `airflow/dags/weather_ingestion_dag.py`:

```python
CITIES = [
    "Conakry",
    "YourCity",
    # Add more cities...
]
```

### Change Schedule

Edit DAG files and modify `schedule_interval`:

- `@hourly` - Every hour
- `@daily` - Every day at midnight
- `0 */6 * * *` - Every 6 hours
- `0 0 * * *` - Daily at midnight

### Add Custom dbt Models

1. Create new SQL file in `dbt_project/models/marts/`
2. Reference existing models using `{{ ref('model_name') }}`
3. Run: `docker-compose exec dbt dbt run`

## Best Practices

1. **API Usage**: Free OpenWeatherMap tier has limits (1,000 requests/day, 60/minute)
2. **Data Retention**: Implement data retention policies for raw data
3. **Monitoring**: Set up Airflow email alerts for failures
4. **Security**: Change default passwords in production
5. **Backups**: Regularly backup PostgreSQL data

## Resources

- [OpenWeatherMap API Documentation](https://openweathermap.org/api)
- [Apache Airflow Documentation](https://airflow.apache.org/docs/)
- [dbt Documentation](https://docs.getdbt.com/)
- [Apache Superset Documentation](https://superset.apache.org/docs/intro)
- [Docker Documentation](https://docs.docker.com/)

## Support

For issues and questions:

1. Check logs using `docker-compose logs`
2. Review Airflow UI for DAG errors
3. Verify environment variables in `.env`
4. Ensure Docker has sufficient resources

## License

This project is open source and available for educational purposes.
