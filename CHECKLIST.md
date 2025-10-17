#  Weather Data Project Checklist

## Pre-Setup

- [ ] Docker Desktop installed
- [ ] Docker Desktop running
- [ ] At least 8GB RAM allocated to Docker
- [ ] At least 20GB free disk space
- [ ] Weatherstack account created at https://weatherstack.com/

## Initial Setup

- [ ] Copied API key from Weatherstack
- [ ] Ran setup script: `./setup.fish` or `./setup.sh`
- [ ] Edited `.env` file with actual API key
- [ ] All Docker containers started successfully
- [ ] Verified services with `make status`

## Airflow Setup

- [ ] Accessed Airflow at http://localhost:8080
- [ ] Logged in with admin/admin
- [ ] Located all 3 DAGs:
  - [ ] weather_data_ingestion
  - [ ] dbt_weather_transformation
  - [ ] weather_master_pipeline
- [ ] Enabled all DAGs (toggle switch)
- [ ] Manually triggered weather_master_pipeline
- [ ] Verified first run succeeded (green status)

## Data Verification

- [ ] Checked raw data exists:
  ```bash
  make db-query
  ```
- [ ] Confirmed records in database
- [ ] Verified all tracked cities have data
- [ ] Checked data quality in Airflow logs

## JupyterLab

- [ ] Accessed JupyterLab at http://localhost:8888
- [ ] Opened weather_analysis.ipynb
- [ ] Ran first few cells successfully
- [ ] Connected to database
- [ ] Loaded and visualized data
- [ ] Exported analysis results

## Superset Setup

- [ ] Accessed Superset at http://localhost:8088
- [ ] Logged in with admin/admin
- [ ] Added database connection:
  - [ ] URI: `postgresql://airflow:airflow@postgres:5432/weather_db`
  - [ ] Test connection succeeded
  - [ ] Connection saved
- [ ] Created datasets:
  - [ ] weather_daily_summary
  - [ ] weather_hourly_summary
  - [ ] weather_location_summary
  - [ ] weather_trends
- [ ] Created first chart:
  - [ ] Selected dataset
  - [ ] Configured visualization
  - [ ] Chart displays data
  - [ ] Chart saved
- [ ] Created dashboard:
  - [ ] New dashboard created
  - [ ] Charts added
  - [ ] Layout arranged
  - [ ] Dashboard saved

## dbt

- [ ] Accessed dbt container: `docker-compose exec dbt bash`
- [ ] Ran dbt models: `dbt run --profiles-dir /usr/app/dbt`
- [ ] All models succeeded
- [ ] Ran dbt tests: `dbt test --profiles-dir /usr/app/dbt`
- [ ] All tests passed
- [ ] Generated docs: `dbt docs generate --profiles-dir /usr/app/dbt`

## Customization

- [ ] Added custom cities to CITIES list
- [ ] Modified DAG schedules if needed
- [ ] Created custom dbt model (optional)
- [ ] Set up additional charts in Superset
- [ ] Created analysis notebook (optional)

## Production Readiness

- [ ] Changed default passwords:
  - [ ] Airflow admin password
  - [ ] Superset admin password
  - [ ] PostgreSQL password
- [ ] Set up email alerts in Airflow
- [ ] Configured backup strategy
- [ ] Documented custom changes
- [ ] Set up monitoring

## Daily Operations

- [ ] Check Airflow for failed tasks
- [ ] Review data quality metrics
- [ ] Monitor API usage on Weatherstack
- [ ] Check disk space usage
- [ ] Review Superset dashboards

## Troubleshooting Skills

- [ ] Know how to view logs: `make logs`
- [ ] Can restart services: `make restart`
- [ ] Can query database: `make db-shell`
- [ ] Can run dbt manually: `make dbt-run`
- [ ] Can backup database: `make backup-db`

## Learning Completed

- [ ] Understand the data pipeline flow
- [ ] Can read and modify DAGs
- [ ] Can write dbt models
- [ ] Can create Superset visualizations
- [ ] Can analyze data in JupyterLab
- [ ] Comfortable with Docker commands

## Next Steps

- [ ] Add more data sources
- [ ] Implement data quality rules
- [ ] Create ML prediction models
- [ ] Build automated reports
- [ ] Set up real-time alerts
- [ ] Share dashboards with team

---

## Quick Reference

### Services

- Airflow: http://localhost:8080 (admin/admin)
- Superset: http://localhost:8088 (admin/admin)
- JupyterLab: http://localhost:8888
- PostgreSQL: localhost:5432 (airflow/airflow)

### Essential Commands

```bash
make help           # Show all commands
make init           # Initial setup
make up             # Start services
make down           # Stop services
make status         # Check health
make logs           # View logs
make db-query       # Query data
make dbt-run        # Run transformations
make backup-db      # Backup database
```

### File Locations

- DAGs: `airflow/dags/`
- dbt models: `dbt_project/models/`
- Notebooks: `notebooks/`
- Scripts: `scripts/`
- Logs: `airflow/logs/`

---

**Keep this checklist handy as you set up and learn the system!**
