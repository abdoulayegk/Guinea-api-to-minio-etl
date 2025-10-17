# Superset Setup Guide - Weather Data Visualization

## Quick Access

- **URL**: http://localhost:8088
- **Username**: `admin`
- **Password**: `admin`

---

## Step-by-Step Setup

### Step 1: Access Superset

1. Open your browser and go to: **http://localhost:8088**
2. Login with:
   - Username: `admin`
   - Password: `admin`

### Step 2: Add Database Connection

1. Click **"Settings"** (gear icon) in the top right menu
2. Select **"Database Connections"**
3. Click **"+ Database"** button (top right)
4. Choose **"PostgreSQL"** from the list

5. **Configure the connection**:

   **Basic Settings:**

   ```
   Database Name: Weather Database
   SQLAlchemy URI: postgresql://airflow:airflow@postgres:5432/weather_db
   ```

   **Or use the form:**

   - Host: `postgres`
   - Port: `5432`
   - Database name: `weather_db`
   - Username: `airflow`
   - Password: `airflow`

6. Click **"Test Connection"** to verify
7. Click **"Connect"** to save

### Step 3: Add Dataset

1. Click **"SQL"** → **"SQL Lab"** in the top menu
2. Select your **"Weather Database"** from the dropdown
3. Select schema: **"raw"**
4. You should see the **"weather_data"** table

**Or directly add dataset:**

1. Go to **"Datasets"** tab
2. Click **"+ Dataset"** button
3. Select:
   - Database: **Weather Database**
   - Schema: **raw**
   - Table: **weather_data**
4. Click **"Add"**

### Step 4: Create Your First Chart

1. From the Datasets page, click on **"weather_data"**
2. This opens the chart builder (Explore view)

3. **Try these visualizations:**

#### A. Temperature Map by Location

- Visualization Type: **Table**
- Dimensions: `location`, `guinea_season`
- Metrics: `AVG(temperature)`, `AVG(heat_index)`, `AVG(humidity)`
- Sort: `AVG(temperature)` DESC

#### B. Weather Distribution

- Visualization Type: **Pie Chart**
- Dimension: `main_condition`
- Metric: `COUNT(*)`

#### C. Temperature Categories

- Visualization Type: **Bar Chart**
- Dimension: `temp_category`
- Metric: `COUNT(*)`
- Group by: `guinea_season`

#### D. Comfort Index Analysis

- Visualization Type: **Box Plot**
- Columns: `location`
- Metrics: `comfort_index`

#### E. Time Series (when you have more data)

- Visualization Type: **Time Series Line Chart**
- Dimension: `ingestion_timestamp`
- Metrics: `AVG(temperature)`, `AVG(humidity)`
- Group by: `location`

### Step 5: Create a Dashboard

1. Click **"Dashboards"** tab
2. Click **"+ Dashboard"**
3. Name it: **"Guinea Weather Analytics"**
4. Drag and drop your saved charts onto the dashboard
5. Arrange them in a grid layout
6. Click **"Save"** when done

---

## Useful SQL Queries for SQL Lab

### Query 1: Current Weather Overview

```sql
SELECT
    location,
    temperature,
    heat_index,
    comfort_index,
    humidity,
    main_condition,
    guinea_season,
    temp_category
FROM raw.weather_data
ORDER BY ingestion_timestamp DESC
LIMIT 20;
```

### Query 2: Hottest vs Coolest Cities

```sql
SELECT
    location,
    ROUND(AVG(temperature), 2) as avg_temp,
    ROUND(AVG(heat_index), 2) as avg_heat_index,
    ROUND(AVG(comfort_index), 2) as avg_comfort,
    COUNT(*) as readings
FROM raw.weather_data
GROUP BY location
ORDER BY avg_temp DESC;
```

### Query 3: Weather Conditions Summary

```sql
SELECT
    main_condition,
    COUNT(*) as count,
    ROUND(AVG(temperature), 2) as avg_temp,
    ROUND(AVG(humidity), 2) as avg_humidity
FROM raw.weather_data
GROUP BY main_condition
ORDER BY count DESC;
```

### Query 4: Guinea Seasons Analysis

```sql
SELECT
    guinea_season,
    COUNT(*) as observations,
    ROUND(AVG(temperature), 2) as avg_temp,
    ROUND(AVG(precip), 2) as avg_rainfall,
    ROUND(AVG(comfort_index), 2) as avg_comfort
FROM raw.weather_data
GROUP BY guinea_season;
```

### Query 5: Temperature Categories Distribution

```sql
SELECT
    temp_category,
    wind_category,
    COUNT(*) as count,
    ROUND(AVG(comfort_index), 2) as avg_comfort
FROM raw.weather_data
GROUP BY temp_category, wind_category
ORDER BY count DESC;
```

### Query 6: Regional Analysis (by administrative region)

```sql
SELECT
    region,
    COUNT(DISTINCT location) as cities,
    COUNT(*) as readings,
    ROUND(AVG(temperature), 2) as avg_temp,
    ROUND(MIN(temperature), 2) as min_temp,
    ROUND(MAX(temperature), 2) as max_temp
FROM raw.weather_data
GROUP BY region
ORDER BY avg_temp DESC;
```

---

## 📈 Recommended Dashboard Layout

### Dashboard 1: "Real-Time Weather Overview"

- Map visualization (when you add coordinates)
- Current temperature table by city
- Weather condition pie chart
- Comfort index gauge

### Dashboard 2: "Climate Analysis"

- Temperature trends over time
- Guinea seasons comparison
- Humidity vs Temperature scatter plot
- Regional temperature distribution

### Dashboard 3: "ML Features Dashboard"

- Heat index vs actual temperature
- Comfort index by location
- Pressure categories distribution
- Severe weather alerts (is_severe = true)

---

## 🎨 Chart Customization Tips

### Color Schemes

- Use **Guinea flag colors**: Red, Yellow, Green
- Temp categories: Blue (cold) → Yellow (mild) → Red (hot)
- Guinea seasons: Green (rainy) → Yellow (dry)

### Filters to Add

- Location (multi-select)
- Guinea Season (rainy/dry)
- Date range
- Temperature range
- Main condition

---

## Advanced Features

### 1. Create Virtual Metrics

In SQL Lab, you can create calculated columns:

```sql
-- Temperature difference from comfort zone
SELECT
    location,
    temperature,
    (23 - temperature) as temp_diff_from_ideal,
    CASE
        WHEN temperature BETWEEN 20 AND 26 THEN 'Comfortable'
        WHEN temperature > 26 THEN 'Too Hot'
        ELSE 'Too Cold'
    END as comfort_label
FROM raw.weather_data;
```

### 2. Set Up Automated Refreshes

1. In chart/dashboard settings
2. Enable **"Auto Refresh"**
3. Set interval: 1 hour (to match your data collection schedule)

### 3. Create Alerts (Pro feature)

Set up email alerts when:

- Temperature exceeds 35°C (extreme heat)
- Comfort index drops below 30
- `is_severe = true`

---

## Sample Dashboard Metrics

### KPI Cards to Create:

1. **Current Average Temperature** across all cities
2. **Hottest City** right now
3. **Most Comfortable City** (highest comfort_index)
4. **Total Weather Observations** collected
5. **Current Guinea Season** (rainy/dry)

---

## Troubleshooting

### Can't connect to database?

- Verify PostgreSQL is running: `docker ps | grep postgres`
- Check connection string: `postgresql://airflow:airflow@postgres:5432/weather_db`
- Ensure you're using `postgres` (not `localhost`) as the host

### Dataset not showing?

- Make sure you selected schema **"raw"** (not "public")
- Refresh the schema list in SQL Lab
- Check table exists: Run `\dt raw.*` in psql

### Charts not updating?

- Clear Superset cache: Settings → Cache → Clear All
- Force refresh: Settings → Database → Edit → Advanced → Check "Allow DML"
- Trigger DAG to collect new data

---

## 📚 Next Steps

1. **Collect More Data**: Let the DAG run for 1-2 weeks to gather historical data
2. **Build Time Series**: Create trend charts once you have multiple timestamps
3. **Create Comparisons**: Compare cities, regions, and seasons
4. **ML Dashboards**: Visualize heat_index, comfort_index, and other derived features
5. **Export Reports**: Share dashboards with stakeholders

---

## Quick Win - First Dashboard (5 minutes)

1. Go to http://localhost:8088
2. Add database connection (Step 2 above)
3. Add weather_data dataset (Step 3)
4. Create these 3 charts:
   - **Table**: All weather data
   - **Bar Chart**: Locations by temperature
   - **Pie Chart**: Weather conditions distribution
5. Create dashboard and add all 3 charts
6. **Done!** You now have a weather dashboard

---

## 💡 Pro Tips

- **Use SQL Lab** for ad-hoc analysis and testing queries
- **Save your queries** as "Saved Queries" for reuse
- **Use row-level security** if you want to restrict data by region
- **Enable caching** for better performance on large datasets
- **Export dashboards** as PDF or send via email on schedule

---

## 📞 Resources

- Superset Docs: https://superset.apache.org/docs/intro
- SQL Reference: Your `ML_FEATURES_GUIDE.md` for feature descriptions
- Database Schema: See `setup_ml_schema.fish` for full table structure

---

**Ready to visualize your Guinea weather data!**
