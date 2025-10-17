# Quick Start: Superset + Weather Data (2 Minutes)

## Step 1: Open Superset

```
http://localhost:8088
```

**Login**: `admin` / `admin`

---

## Step 2: Add Database (30 seconds)

1. Click **Settings** (gear) → **Database Connections**
2. Click **"+ Database"**
3. Select **PostgreSQL**
4. Paste this connection string:

```
postgresql://airflow:airflow@postgres:5432/weather_db
```

5. Click **"Test Connection"**
6. Click **"Connect"**

---

## Step 3: Add Dataset (20 seconds)

1. Go to **Datasets** tab
2. Click **"+ Dataset"**
3. Select:
   - **Database**: Weather Database
   - **Schema**: `raw`
   - **Table**: `weather_data`
4. Click **"Add"**

---

## Step 4: Create Your First Chart (60 seconds)

1. Click on **"weather_data"** dataset
2. Chart Type: **Table**
3. Columns to show:

   - `location`
   - `temperature`
   - `heat_index`
   - `comfort_index`
   - `guinea_season`
   - `main_condition`

4. Click **"Run Query"** >
5. Click **"Save"** → Name it **"Weather Overview"**

---

## Done! You're now visualizing your data!

### Next Chart Ideas:

**Bar Chart - Temperature by City**

- Visualization: Bar Chart
- X-axis: `location`
- Metric: `AVG(temperature)`

**Pie Chart - Weather Conditions**

- Visualization: Pie Chart
- Dimension: `main_condition`
- Metric: `COUNT(*)`

**Box Plot - Comfort Index**

- Visualization: Box Plot
- Columns: `location`
- Metric: `comfort_index`

---

## 📊 Create a Dashboard (30 seconds)

1. Go to **Dashboards**
2. Click **"+ Dashboard"**
3. Name it: **"Guinea Weather"**
4. Drag your saved charts onto the dashboard
5. Click **"Save"**

---

## 🔍 Try These SQL Queries (in SQL Lab)

### See All Your Data

```sql
SELECT * FROM raw.weather_data
ORDER BY ingestion_timestamp DESC
LIMIT 20;
```

### Hottest Cities

```sql
SELECT location, temperature, heat_index
FROM raw.weather_data
ORDER BY temperature DESC;
```

### Average by Season

```sql
SELECT
    guinea_season,
    AVG(temperature) as avg_temp,
    AVG(comfort_index) as avg_comfort
FROM raw.weather_data
GROUP BY guinea_season;
```

---

## 📚 Full Guide

See **SUPERSET_SETUP.md** for:

- Detailed instructions
- Advanced queries
- Dashboard templates
- Troubleshooting

---

**Happy Visualizing!** 📈🇬🇳
