# Apache Superset Setup Guide

## What is Apache Superset?

Apache Superset is a modern, enterprise-ready business intelligence web application that makes it easy to:

- Create interactive dashboards and visualizations
- Explore data with powerful SQL Lab interface
- Support multiple database connections
- Share insights with your team
- Built by Apache Software Foundation (same team as Airflow)

## Why Superset?

| Feature             | Superset             | Other Tools      |
| ------------------- | -------------------- | ---------------- |
| Visualization Types | 40+ chart types      | Limited          |
| SQL Lab             | Advanced SQL editor  | Basic/None       |
| Caching             | Built-in             | Limited          |
| Security            | Enterprise-grade     | Basic            |
| Community           | Apache Foundation    | Varies           |
| Integration         | Native Airflow sync  | Manual           |
| Customization       | Highly customizable  | Limited          |
| Ideal For           | Production analytics | Quick dashboards |

**For your weather data project, Superset provides production-ready analytics!**

## Access Information

- **URL**: http://localhost:8088
- **Username**: `admin`
- **Password**: `admin`
- **Database**: PostgreSQL weather_db (needs to be configured)
- **Port**: 8088

## First Time Setup

### 1. Start Superset

```bash
cd /Users/balde/Desktop/Guinea/weatherData
docker-compose up -d superset
```

Wait 2-3 minutes for Superset to initialize and create the admin user.

### 2. Open Superset

Open your browser to: **http://localhost:8088**

### 3. Login

- **Username**: `admin`
- **Password**: `admin`

The admin user is automatically created during the first startup.

## Configure Database Connection

### 1. Navigate to Database Settings

- Click on **Settings** (⚙️) in the top right
- Select **Database Connections**
- Click **+ Database** button

### 2. Add PostgreSQL Connection

**Option A: Using UI Form**

1. Select **PostgreSQL** from the supported databases
2. Fill in the connection details:
   ```
   Host: postgres
   Port: 5432
   Database: weather_db
   Username: airflow
   Password: airflow
   Display Name: Weather Database
   ```
3. Click **Test Connection**
4. Click **Connect**

**Option B: Using SQLAlchemy URI**

```
postgresql://airflow:airflow@postgres:5432/weather_db
```

### 3. Configure Advanced Settings (Optional)

- Enable **SQL Lab**: Check "Expose in SQL Lab"
- Enable **CSV Upload**: Check "Allow CSV Upload"
- Set **Cache Timeout**: 3600 (1 hour)
- Check **Asynchronous Query Execution**

## Create Your First Dashboard

### Step 1: Create a Dataset

1. Go to **Data** → **Datasets**
2. Click **+ Dataset**
3. Select:
   - **Database**: Weather Database
   - **Schema**: raw (or analytics for transformed data)
   - **Table**: weather_data
4. Click **Create Dataset and Create Chart**

### Step 2: Create a Chart

**Example 1: Temperature Trends Over Time**

1. **Chart Type**: Line Chart
2. **Time Column**: observation_time
3. **Metrics**:
   - Click **+ Metric**
   - Column: temperature
   - Aggregate: AVG
   - Label: "Average Temperature"
4. **Group by**: city
5. Click **Update Chart**
6. Click **Save** → Name: "Temperature Trends by City"

**Example 2: Current Weather Conditions**

1. **Chart Type**: Table
2. **Columns**:
   - city
   - temperature
   - weather_descriptions
   - humidity
   - wind_speed
3. **Filters**:
   - observation_time = Latest
4. Click **Update Chart**
5. Click **Save** → Name: "Current Weather"

**Example 3: Temperature Heatmap**

1. **Chart Type**: Heatmap
2. **X Axis**: city
3. **Y Axis**: DATE(observation_time)
4. **Metric**: AVG(temperature)
5. Click **Update Chart**
6. Click **Save** → Name: "Temperature Heatmap"

### Step 3: Create a Dashboard

1. Go to **Dashboards**
2. Click **+ Dashboard**
3. Name: "Weather Analytics Dashboard"
4. Click **Save**
5. Click **Edit Dashboard**
6. Click **+ Add Chart**
7. Select your saved charts
8. Drag and resize charts to arrange them
9. Click **Save**

## SQL Lab - Interactive Query Editor

### Access SQL Lab

- Click **SQL** → **SQL Lab** in the top menu

### Example Queries

**Query 1: Latest Weather Data**

```sql
SELECT
    city,
    temperature,
    weather_descriptions,
    humidity,
    wind_speed,
    observation_time
FROM raw.weather_data
WHERE observation_time = (
    SELECT MAX(observation_time)
    FROM raw.weather_data
)
ORDER BY city;
```

**Query 2: Average Temperature by City (Last 30 Days)**

```sql
SELECT
    city,
    ROUND(AVG(temperature)::numeric, 2) as avg_temp,
    ROUND(MIN(temperature)::numeric, 2) as min_temp,
    ROUND(MAX(temperature)::numeric, 2) as max_temp,
    COUNT(*) as observations
FROM raw.weather_data
WHERE observation_time >= NOW() - INTERVAL '30 days'
GROUP BY city
ORDER BY avg_temp DESC;
```

**Query 3: Guinea Cities Weather Summary**

```sql
SELECT
    city,
    temperature,
    feels_like,
    weather_descriptions,
    humidity,
    pressure,
    wind_speed,
    TO_CHAR(observation_time, 'YYYY-MM-DD HH24:MI') as observed_at
FROM raw.weather_data
WHERE city IN ('Conakry', 'Kindia', 'Kankan', 'Nzerekore', 'Labe')
    AND observation_time >= NOW() - INTERVAL '7 days'
ORDER BY observation_time DESC, city;
```

**Query 4: Temperature Trends**

```sql
SELECT
    DATE(observation_time) as date,
    city,
    AVG(temperature) as avg_temp
FROM raw.weather_data
GROUP BY DATE(observation_time), city
ORDER BY date DESC, city;
```

### Save Queries

1. Write your query in SQL Lab
2. Click **Save** (💾)
3. Name your query
4. Now you can reuse it anytime

## Pre-built Dashboard Examples

### Dashboard 1: Weather Overview

**Charts:**

1. **Big Number**: Latest Average Temperature (all cities)
2. **Line Chart**: Temperature trends (last 7 days)
3. **Table**: Current conditions for all cities
4. **Bar Chart**: Average humidity by city

### Dashboard 2: Guinea Focus

**Charts:**

1. **Map**: Guinea cities with temperature markers
2. **Multi-line Chart**: Temperature comparison (5 Guinea cities)
3. **Heatmap**: Daily temperature patterns
4. **Pie Chart**: Weather conditions distribution

### Dashboard 3: Analytics Deep Dive

**Charts:**

1. **Scatter Plot**: Temperature vs Humidity
2. **Box Plot**: Temperature distribution by city
3. **Area Chart**: Wind speed over time
4. **Sankey Diagram**: Weather condition flows

## Advanced Features

### 1. Filters and Parameters

Add dashboard-level filters:

- Click **Edit Dashboard**
- Click **+ Add Filter**
- Select filter type (Time Range, City, etc.)
- Configure scope (which charts it affects)
- Save

### 2. Alerts and Reports

Set up automated email reports:

1. Go to **Settings** → **Alerts & Reports**
2. Click **+ Alert**
3. Configure:
   - Dashboard/Chart to send
   - Schedule (daily, weekly, etc.)
   - Recipients
   - Trigger conditions
4. Save

### 3. Custom CSS

Customize dashboard appearance:

1. Edit Dashboard
2. Click **Properties**
3. Add custom CSS
4. Example:

```css
.dashboard-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}
```

### 4. Row Level Security

Restrict data access by user:

1. Go to **Settings** → **Row Level Security**
2. Create rules based on user roles
3. Apply filters automatically

## Integration with Airflow

Since you're using Airflow and Superset together, they can share metadata:

1. **Trigger Refreshes**: After DAG runs, refresh Superset cache
2. **Dashboard URLs**: Link from Airflow to specific dashboards
3. **Shared Database**: Both use the same PostgreSQL instance

## Troubleshooting

### Issue 1: Can't Connect to Database

**Solution:**

```bash
# Check if postgres is running
docker-compose ps postgres

# Check connection from Superset container
docker exec -it weather_superset psql -h postgres -U airflow -d weather_db
```

### Issue 2: Superset Won't Start

**Solution:**

```bash
# Check logs
docker-compose logs superset

# Restart Superset
docker-compose restart superset
```

### Issue 3: Charts Not Loading

**Solution:**

1. Clear browser cache
2. In Superset: **Settings** → **List Cached Keys** → **Delete All**
3. Refresh the dashboard

### Issue 4: Permission Denied

**Solution:**

1. Go to **Settings** → **Roles**
2. Edit **Admin** role
3. Ensure all permissions are granted

## Performance Tips

### 1. Enable Caching

```python
# In superset_config.py (if customizing)
CACHE_CONFIG = {
    'CACHE_TYPE': 'redis',
    'CACHE_DEFAULT_TIMEOUT': 3600,
    'CACHE_KEY_PREFIX': 'superset_',
    'CACHE_REDIS_HOST': 'redis',
    'CACHE_REDIS_PORT': 6379,
}
```

### 2. Use Materialized Views

Instead of querying raw tables, create views in PostgreSQL:

```sql
CREATE MATERIALIZED VIEW analytics.daily_weather_summary AS
SELECT
    DATE(observation_time) as date,
    city,
    AVG(temperature) as avg_temp,
    AVG(humidity) as avg_humidity,
    AVG(wind_speed) as avg_wind_speed
FROM raw.weather_data
GROUP BY DATE(observation_time), city;

-- Refresh periodically
REFRESH MATERIALIZED VIEW analytics.daily_weather_summary;
```

### 3. Optimize Queries

- Use proper indexes on PostgreSQL
- Limit date ranges in filters
- Aggregate data before visualization
- Use EXPLAIN to analyze query performance

## Security Best Practices

### 1. Change Default Credentials

After initial setup, change the admin password:

1. Go to **Settings** → **User Info**
2. Click **Edit User**
3. Change password
4. Save

### 2. Create Role-Based Access

1. **Settings** → **List Roles**
2. Create roles: Viewer, Analyst, Admin
3. Assign appropriate permissions
4. Add users to roles

### 3. Enable HTTPS

For production, configure SSL:

- Use a reverse proxy (nginx)
- Add SSL certificates
- Force HTTPS redirects

## Useful Shortcuts

| Action                   | Shortcut     |
| ------------------------ | ------------ |
| Run SQL Query            | Ctrl + Enter |
| Save Dashboard           | Ctrl + S     |
| Toggle Fullscreen        | F            |
| Refresh Chart            | Ctrl + R     |
| Open SQL Lab             | Alt + S      |
| Search Charts/Dashboards | Ctrl + K     |

## Resources

- **Official Docs**: https://superset.apache.org/docs/intro
- **Gallery**: https://superset.apache.org/gallery
- **Community**: https://github.com/apache/superset
- **Chart Types**: https://superset.apache.org/docs/creating-charts-dashboards/chart-types

## Quick Reference

### Connection String Format

```
postgresql://[username]:[password]@[host]:[port]/[database]
```

### Your Connection

```
postgresql://airflow:airflow@postgres:5432/weather_db
```

### Available Schemas

- `raw`: Raw weather data from API
- `analytics`: Transformed dbt models
- `staging`: Intermediate dbt models

### Key Tables

- `raw.weather_data`: All weather observations
- `analytics.weather_daily_avg`: Daily averages
- `analytics.weather_city_stats`: City-level statistics
- `analytics.weather_trends`: Temperature trends

## Next Steps

1. ✅ Login to Superset at http://localhost:8088
2. ✅ Configure PostgreSQL connection
3. ✅ Create your first dataset from raw.weather_data
4. ✅ Build a simple chart (temperature over time)
5. ✅ Create your first dashboard
6. ✅ Explore SQL Lab for custom queries
7. ✅ Set up scheduled reports (optional)

---

**Need Help?**

- Check Superset logs: `docker-compose logs superset`
- Verify database connection: `docker exec -it weather_superset superset db upgrade`
- Restart Superset: `docker-compose restart superset`

Happy Analyzing! 📊
