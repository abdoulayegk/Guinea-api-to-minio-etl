# 🔍 Alternative Ways to View Your Weather Database

## 🎯 Quick Summary

You have **4 easy options** to view your weather data:

| Method                  | Difficulty      | Best For                     | Access                |
| ----------------------- | --------------- | ---------------------------- | --------------------- |
| **JupyterLab**          | ⭐ Easy         | Interactive analysis, charts | http://localhost:8888 |
| **Command Line (psql)** | ⭐⭐ Medium     | Quick queries                | Terminal              |
| **DBeaver**             | ⭐⭐ Medium     | Professional GUI             | Desktop app           |
| **Superset**            | ⭐⭐⭐ Advanced | Dashboards, sharing          | http://localhost:8088 |

---

## ✅ Option 1: JupyterLab (RECOMMENDED - EASIEST!)

### Access:

```
http://localhost:8888
```

### Steps:

1. Open JupyterLab in your browser
2. Navigate to: `notebooks/View_Weather_Data.ipynb`
3. Click "Run" → "Run All Cells"
4. See beautiful charts and tables instantly! 📊

### What you get:

- ✅ Interactive visualizations
- ✅ Temperature maps
- ✅ Charts and graphs
- ✅ Export to CSV
- ✅ No database knowledge needed!

---

## ✅ Option 2: Command Line (psql) - FASTEST!

### Quick View (One Command):

```bash
docker exec -it weather_postgres psql -U airflow -d weather_db -c "
SELECT
    location,
    temperature,
    heat_index,
    comfort_index,
    guinea_season,
    main_condition
FROM raw.weather_data
ORDER BY temperature DESC
LIMIT 10;"
```

### Interactive Mode:

```bash
# Enter PostgreSQL shell
docker exec -it weather_postgres psql -U airflow -d weather_db

# Now you can run any SQL query:
```

**Useful Queries:**

```sql
-- See all data
SELECT * FROM raw.weather_data;

-- Count records
SELECT COUNT(*) FROM raw.weather_data;

-- Hottest cities
SELECT location, temperature, heat_index
FROM raw.weather_data
ORDER BY temperature DESC
LIMIT 5;

-- Weather by season
SELECT guinea_season, AVG(temperature) as avg_temp, COUNT(*)
FROM raw.weather_data
GROUP BY guinea_season;

-- Exit psql
\q
```

---

## ✅ Option 3: DBeaver (Professional Desktop GUI)

### Install DBeaver:

- **Download**: https://dbeaver.io/download/
- **Free** and open-source
- Works on Mac, Windows, Linux

### Connection Settings:

```
Host: localhost
Port: 5432
Database: weather_db
Username: airflow
Password: airflow
```

### Steps:

1. Install DBeaver
2. Click "New Connection" → PostgreSQL
3. Enter connection details above
4. Click "Test Connection" → "Finish"
5. Browse your tables visually!

### Features:

- ✅ Visual query builder
- ✅ Data export (CSV, Excel, JSON)
- ✅ ERD diagrams
- ✅ SQL editor with autocomplete

---

## ✅ Option 4: Superset (Advanced Dashboards)

**Status**: You already tried this - let's fix it!

### The Issue:

Superset needs the PostgreSQL driver properly configured.

### Alternative: Use Built-in Chart in JupyterLab Instead!

JupyterLab gives you the same visualizations without the connection hassles.

---

## 📊 Quick Data Export Options

### Export to CSV (Command Line):

```bash
docker exec -it weather_postgres psql -U airflow -d weather_db -c "
COPY (SELECT * FROM raw.weather_data) TO STDOUT WITH CSV HEADER
" > weather_data.csv
```

### Export to JSON (Command Line):

```bash
docker exec -it weather_postgres psql -U airflow -d weather_db -c "
SELECT json_agg(t) FROM (
    SELECT * FROM raw.weather_data ORDER BY ingestion_timestamp DESC
) t;
" > weather_data.json
```

### Export via JupyterLab:

Already included in the notebook - just run the last cell!

---

## 🎨 Data Visualization Quick Commands

### See Temperature Chart (Terminal):

```bash
docker exec -it weather_postgres psql -U airflow -d weather_db -c "
SELECT
    location,
    LPAD('█', (temperature::int / 2), '█') as temp_bar,
    temperature || '°C' as temp
FROM raw.weather_data
ORDER BY temperature DESC;
"
```

### Weather Condition Summary:

```bash
docker exec -it weather_postgres psql -U airflow -d weather_db -c "
SELECT
    main_condition,
    COUNT(*) as cities,
    ROUND(AVG(temperature), 1) as avg_temp
FROM raw.weather_data
GROUP BY main_condition
ORDER BY cities DESC;
"
```

---

## 🚀 My Recommendation: Start with JupyterLab!

### Why JupyterLab is Best:

1. ✅ **Already running** - no setup needed
2. ✅ **Beautiful charts** - automatic visualizations
3. ✅ **Interactive** - change queries and see results instantly
4. ✅ **Export ready** - save to CSV with one click
5. ✅ **No database knowledge** - just run the notebook!

### Get Started Now:

```bash
# 1. Open in browser:
open http://localhost:8888

# 2. Navigate to:
notebooks/View_Weather_Data.ipynb

# 3. Click: Run → Run All Cells

# 4. Enjoy your data! 🎉
```

---

## 📚 Cheat Sheet: Quick Queries

### See Latest Data:

```sql
SELECT * FROM raw.weather_data
ORDER BY ingestion_timestamp DESC LIMIT 10;
```

### Find Hottest City:

```sql
SELECT location, temperature FROM raw.weather_data
ORDER BY temperature DESC LIMIT 1;
```

### Most Comfortable City:

```sql
SELECT location, comfort_index, temperature, humidity
FROM raw.weather_data
ORDER BY comfort_index DESC LIMIT 1;
```

### All ML Features:

```sql
SELECT
    location,
    temperature, heat_index, wind_chill, dew_point,
    comfort_index, pressure_category,
    guinea_season, season, temp_category,
    main_condition, is_severe
FROM raw.weather_data;
```

### Count by Weather Condition:

```sql
SELECT main_condition, COUNT(*), AVG(temperature)
FROM raw.weather_data
GROUP BY main_condition;
```

---

## 🔧 Troubleshooting

### Can't access JupyterLab?

```bash
# Check if running
docker ps | grep jupyter

# Restart if needed
docker-compose restart jupyterlab

# Wait 10 seconds, then try again
```

### PostgreSQL not responding?

```bash
# Check status
docker ps | grep postgres

# Restart if needed
docker-compose restart postgres
```

### Want to see container logs?

```bash
# JupyterLab logs
docker logs weather_jupyterlab

# PostgreSQL logs
docker logs weather_postgres
```

---

## 💡 Pro Tips

1. **Use JupyterLab** for exploration and analysis
2. **Use psql** for quick checks and debugging
3. **Export to CSV** for sharing with non-technical people
4. **Create dashboards** later once you have more historical data
5. **Bookmark queries** you use often

---

## 🎯 Next Steps

1. ✅ **Open JupyterLab**: http://localhost:8888
2. ✅ **Run the notebook**: `View_Weather_Data.ipynb`
3. ✅ **Explore your data** with beautiful charts
4. ✅ **Collect more data** (let DAG run for days/weeks)
5. ✅ **Build ML models** (once you have historical data)

---

**Happy Data Exploring! 🇬🇳 📊 🚀**
