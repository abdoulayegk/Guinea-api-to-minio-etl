# Quick Start: ML-Ready Weather Data

## 🎯 What Changed?

Your weather data platform is now **optimized for machine learning** with **59 features per record** (up from 20).

### New ML Features:

✅ **Derived Meteorological Features** (5):

- `heat_index` - Real-feel temperature in hot weather
- `wind_chill` - Real-feel temperature in cold weather
- `dew_point` - Condensation temperature (fog prediction)
- `comfort_index` - 0-100 comfort score
- `pressure_category` - High/normal/low classification

✅ **Temporal Features** (10):

- `hour`, `day_of_week`, `month`, `year`, `quarter`
- `season` (winter/spring/summer/autumn)
- `guinea_season` (rainy/dry) 🇬🇳
- `is_weekend`, `week_of_year`, `day_of_month`

✅ **Weather Classification** (5):

- `main_condition` (thunderstorm, rain, clear, etc.)
- `is_severe` (dangerous weather flag)
- `temp_category` (cold/mild/warm/hot)
- `wind_category` (calm/light/moderate/strong/gale)
- `precip_category` (none/light/moderate/heavy)

---

## 🚀 Start Collecting ML Data

### Step 1: Trigger the DAG

```bash
# Option 1: Via Airflow UI
# 1. Open http://localhost:8080
# 2. Login: admin/admin
# 3. Find "weather_data_ingestion" DAG
# 4. Click the ▶️ Play button

# Option 2: Via CLI
docker exec -it weather_airflow_scheduler airflow dags trigger weather_data_ingestion
```

### Step 2: Verify Data Collection

```bash
# Check data in PostgreSQL
docker exec -it weather_postgres psql -U airflow -d weather_db -c "
SELECT
    location,
    temperature,
    heat_index,
    comfort_index,
    guinea_season,
    temp_category,
    main_condition,
    is_severe
FROM raw.weather_data
ORDER BY ingestion_timestamp DESC
LIMIT 5;
"
```

### Step 3: Export for ML Training

```bash
# Export to CSV
docker exec -it weather_postgres psql -U airflow -d weather_db -c "
COPY (
    SELECT * FROM raw.weather_data
    WHERE ingestion_timestamp >= NOW() - INTERVAL '30 days'
) TO STDOUT WITH CSV HEADER
" > weather_ml_data.csv

echo "✅ Data exported to weather_ml_data.csv"
```

---

## 📊 ML Use Cases

### 1. Temperature Prediction (Regression)

**Features**: humidity, pressure, wind_speed, cloudcover, hour, month, guinea_season
**Target**: temperature (next 6-24 hours)
**Model**: Random Forest, XGBoost, LSTM

```python
# Example
from sklearn.ensemble import RandomForestRegressor
model = RandomForestRegressor()
model.fit(X_train[features], y_train['temperature'])
```

### 2. Rain Prediction (Classification)

**Features**: humidity, dew_point, pressure, cloudcover, guinea_season
**Target**: will_rain (binary: yes/no)
**Model**: XGBoost, Logistic Regression

```python
# Create target
df['will_rain'] = (df['precip'] > 0.1).astype(int)
```

### 3. Climate Zone Clustering

**Features**: temp_avg, humidity_avg, precip_sum, latitude, longitude
**Target**: None (unsupervised)
**Model**: K-Means, Hierarchical Clustering

```python
# Cluster cities by climate
from sklearn.cluster import KMeans
kmeans = KMeans(n_clusters=4)  # Coastal, Highland, Forest, Savanna
```

### 4. Comfort Prediction

**Features**: temperature, humidity, wind_speed, heat_index
**Target**: comfort_index (0-100 score)
**Model**: Neural Network, Gradient Boosting

### 5. Anomaly Detection

**Features**: All meteorological features
**Target**: Unusual weather events
**Model**: Isolation Forest, One-Class SVM

---

## 📈 Data Collection Strategy

### Current Setup:

- **Frequency**: Every 3 days at midnight
- **Cities**: 20 locations across Guinea
- **API Calls**: 200/month (0.67% of 30,000 limit)
- **Features**: 59 per record

### Building Historical Dataset:

| Timeline  | Records | ML Capability                                  |
| --------- | ------- | ---------------------------------------------- |
| 1 month   | ~200    | Basic analysis                                 |
| 3 months  | ~600    | Simple models (linear regression)              |
| 6 months  | ~1,200  | Good models (RF, XGBoost)                      |
| 12 months | ~2,400  | Advanced models (LSTM, seasonal decomposition) |

**Recommendation**: Start collecting now! After 3-6 months, you'll have enough data for meaningful ML models.

---

## 🔬 Feature Importance

### Most Predictive Features:

**For Temperature**:

1. `hour` (diurnal cycle) ⭐⭐⭐⭐⭐
2. `month` / `guinea_season` ⭐⭐⭐⭐⭐
3. `humidity` (inverse correlation) ⭐⭐⭐⭐
4. `pressure` ⭐⭐⭐
5. `cloudcover` ⭐⭐⭐

**For Rainfall**:

1. `humidity` (>80% → rain likely) ⭐⭐⭐⭐⭐
2. `dew_point` (near temp = saturation) ⭐⭐⭐⭐⭐
3. `pressure` (low = unstable) ⭐⭐⭐⭐
4. `guinea_season` (rainy vs dry) ⭐⭐⭐⭐
5. `cloudcover` ⭐⭐⭐

---

## 🧮 Feature Engineering Tips

### 1. Create Lag Features

```python
# Previous values for time-series
df['temp_lag_1'] = df.groupby('location')['temperature'].shift(1)
df['temp_lag_2'] = df.groupby('location')['temperature'].shift(2)
```

### 2. Rolling Statistics

```python
# 7-day moving average
df['temp_7d_avg'] = df.groupby('location')['temperature'].rolling(7).mean()
df['humidity_7d_avg'] = df.groupby('location')['humidity'].rolling(7).mean()
```

### 3. Interaction Features

```python
# Combined effects
df['temp_humidity'] = df['temperature'] * df['humidity']
df['wind_temp'] = df['wind_speed'] * df['temperature']
```

### 4. Rate of Change

```python
# How fast conditions are changing
df['temp_change'] = df.groupby('location')['temperature'].diff()
df['pressure_change'] = df.groupby('location')['pressure'].diff()
```

---

## 📦 Data Access

### PostgreSQL Connection:

```python
import psycopg2
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="weather_db",
    user="airflow",
    password="airflow"
)
```

### Pandas Integration:

```python
import pandas as pd
df = pd.read_sql("SELECT * FROM raw.weather_data", conn)
print(f"Shape: {df.shape}")
print(f"Features: {df.columns.tolist()}")
```

### MinIO Access:

- Console: http://localhost:9001
- Credentials: minioadmin / minioadmin123
- Bucket: `weather-data`
- Parquet files: `processed/parquet/`

---

## 🎓 Learning Resources

### Datasets & Examples:

1. **ML_FEATURES_GUIDE.md** - Comprehensive feature documentation
2. **notebooks/** - Jupyter notebooks for analysis
3. **Superset** (http://localhost:8088) - Visual exploration

### ML Workflows:

```bash
# Start JupyterLab for interactive analysis
# Access: http://localhost:8888
# Token: Check docker logs
docker logs weather_jupyterlab 2>&1 | grep token
```

---

## ⚡ Quick Commands

```bash
# Check data collection status
docker exec -it weather_postgres psql -U airflow -d weather_db -c "
SELECT location, COUNT(*) as records, MAX(ingestion_timestamp) as latest
FROM raw.weather_data
GROUP BY location
ORDER BY location;
"

# Get feature statistics
docker exec -it weather_postgres psql -U airflow -d weather_db -c "
SELECT
    AVG(temperature) as avg_temp,
    AVG(humidity) as avg_humidity,
    AVG(comfort_index) as avg_comfort,
    COUNT(*) as total_records
FROM raw.weather_data;
"

# Check Guinea seasons
docker exec -it weather_postgres psql -U airflow -d weather_db -c "
SELECT guinea_season, COUNT(*) as records
FROM raw.weather_data
GROUP BY guinea_season;
"

# Restart everything
docker-compose restart
```

---

## 🎯 Next Steps

1. **Collect Data** ✅ (Trigger DAG now)
2. **Wait 3-6 months** (Build historical dataset)
3. **Explore in Jupyter** (notebooks for EDA)
4. **Train Models** (After sufficient data)
5. **Deploy Predictions** (Integrate back into pipeline)

---

## 📞 Support

- Full Documentation: **ML_FEATURES_GUIDE.md**
- Troubleshooting: **TROUBLESHOOTING_FIX.md**
- API Details: **OPENWEATHER_MIGRATION.md**
- City Coverage: **GUINEA_CITIES_UPDATE.md**

---

**Your weather data is now ML-ready! 🚀🤖**

Start collecting data today to have a rich training dataset in 3-6 months.
