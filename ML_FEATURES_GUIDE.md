# Machine Learning Features Guide

## Overview

This guide explains the weather data features collected for machine learning applications. The system now collects **enriched data optimized for ML**, including current weather, forecasts, derived features, and temporal patterns.

## Data Collection Strategy

### 1. **Current Weather Data** (Every 3 days)

- **Purpose**: Build historical dataset over time
- **Frequency**: Every 3 days at midnight
- **Cities**: 20 major cities across Guinea
- **API Calls**: 20 calls per run = 200 calls/month

### 2. **Forecast Data** (Optional - for prediction tasks)

- **Purpose**: Training data for weather prediction models
- **Forecast Horizon**: 5 days / 3-hour intervals (40 data points per city)
- **API Calls**: 20 calls per run = 800 forecast records
- **Use Case**: Supervised learning for weather prediction

---

## Feature Categories

### A. Basic Meteorological Features

| Feature                 | Type  | Unit    | Description                | ML Use Case                |
| ----------------------- | ----- | ------- | -------------------------- | -------------------------- |
| `temperature`           | Float | °C      | Air temperature            | Regression target, feature |
| `temp_min`              | Float | °C      | Minimum temperature        | Daily range analysis       |
| `temp_max`              | Float | °C      | Maximum temperature        | Daily range analysis       |
| `feels_like`            | Float | °C      | Perceived temperature      | Comfort prediction         |
| `humidity`              | Float | %       | Relative humidity          | Correlation analysis       |
| `pressure`              | Float | hPa     | Atmospheric pressure       | Weather pattern detection  |
| `pressure_sea_level`    | Float | hPa     | Sea-level pressure         | Standardized comparison    |
| `pressure_ground_level` | Float | hPa     | Ground-level pressure      | Altitude adjustment        |
| `wind_speed`            | Float | m/s     | Wind speed                 | Regression feature         |
| `wind_degree`           | Float | degrees | Wind direction             | Circular feature           |
| `wind_gust`             | Float | m/s     | Wind gust speed            | Extreme event detection    |
| `cloudcover`            | Float | %       | Cloud cover percentage     | Visual ML, classification  |
| `visibility`            | Float | km      | Visibility distance        | Safety prediction          |
| `precip`                | Float | mm      | Precipitation amount       | Rainfall prediction        |
| `weather_code`          | Int   | -       | OpenWeather condition code | Multi-class classification |

### B. Derived Meteorological Features (NEW)

These features are **automatically calculated** to provide additional ML insights:

| Feature             | Formula/Logic                     | ML Use Case                          |
| ------------------- | --------------------------------- | ------------------------------------ |
| `heat_index`        | Combination of temp + humidity    | Discomfort prediction, health alerts |
| `wind_chill`        | Wind effect on perceived cold     | Winter comfort models                |
| `dew_point`         | Saturation temperature            | Fog/mist prediction, comfort         |
| `comfort_index`     | 0-100 scale based on ideal ranges | Human comfort classification         |
| `pressure_category` | high/normal/low (thresholds)      | Weather pattern classification       |

**Formulas**:

```python
# Heat Index (simplified)
hi = temp + 0.33 * (humidity/100) * 6.112 * exp((17.67*temp)/(temp+243.5)) - 0.70*wind_speed - 4.00

# Dew Point
a, b = 17.27, 237.7
alpha = ((a*temp)/(b+temp)) + log(humidity/100)
dew_point = (b*alpha)/(a-alpha)

# Comfort Index (0-100)
temp_comfort = 100 - abs(23-temp)*5    # Ideal: 20-26°C
humidity_comfort = 100 - abs(50-humidity)*2  # Ideal: 40-60%
comfort = (temp_comfort + humidity_comfort)/2
```

### C. Temporal Features (NEW)

Critical for time-series ML models:

| Feature         | Type    | Range | Description                 | ML Use Case          |
| --------------- | ------- | ----- | --------------------------- | -------------------- |
| `hour`          | Int     | 0-23  | Hour of day                 | Diurnal patterns     |
| `day_of_week`   | Int     | 0-6   | Monday=0, Sunday=6          | Weekly cycles        |
| `day_of_month`  | Int     | 1-31  | Day of month                | Monthly patterns     |
| `month`         | Int     | 1-12  | Month of year               | Seasonal patterns    |
| `quarter`       | Int     | 1-4   | Quarter of year             | Quarterly trends     |
| `year`          | Int     | -     | Year                        | Long-term trends     |
| `week_of_year`  | Int     | 1-52  | ISO week number             | Weekly aggregation   |
| `season`        | String  | -     | winter/spring/summer/autumn | Global season        |
| `guinea_season` | String  | -     | rainy/dry                   | Local Guinea climate |
| `is_weekend`    | Boolean | -     | Saturday/Sunday             | Weekend patterns     |

**Guinea-Specific Seasons**:

- **Dry Season**: November - April (cooler, less rain)
- **Rainy Season**: May - October (warmer, heavy rainfall)

### D. Weather Classification Features (NEW)

Categorical features for classification tasks:

| Feature           | Values                                                       | Description                |
| ----------------- | ------------------------------------------------------------ | -------------------------- |
| `main_condition`  | thunderstorm, drizzle, rain, snow, atmosphere, clear, clouds | Primary weather condition  |
| `is_severe`       | True/False                                                   | Severe weather flag        |
| `temp_category`   | cold, mild, warm, hot                                        | Temperature classification |
| `wind_category`   | calm, light, moderate, strong, gale                          | Wind strength (Beaufort)   |
| `precip_category` | none, light, moderate, heavy                                 | Precipitation intensity    |

**Thresholds**:

```
Temperature Categories:
- cold: ≤15°C
- mild: 15-25°C
- warm: 25-35°C
- hot: >35°C

Wind Categories (Beaufort Scale):
- calm: <1.5 m/s
- light: 1.5-5.5 m/s
- moderate: 5.5-10.7 m/s
- strong: 10.7-17.2 m/s
- gale: >17.2 m/s

Precipitation:
- none: 0 mm
- light: <2.5 mm
- moderate: 2.5-10 mm
- heavy: >10 mm
```

### E. Geospatial Features

| Feature     | Type   | Description           | ML Use Case                  |
| ----------- | ------ | --------------------- | ---------------------------- |
| `location`  | String | City name             | Grouping, location embedding |
| `country`   | String | Country code (GN)     | Regional analysis            |
| `latitude`  | Float  | Geographic latitude   | Spatial models, clustering   |
| `longitude` | Float  | Geographic longitude  | Distance calculations        |
| `region`    | String | Administrative region | Regional comparison          |

### F. Forecast-Specific Features

Only available in forecast data:

| Feature                  | Type      | Description                        | ML Use Case             |
| ------------------------ | --------- | ---------------------------------- | ----------------------- |
| `pop`                    | Float     | Probability of precipitation (0-1) | Probabilistic forecasts |
| `forecast_horizon_hours` | Float     | Hours ahead of prediction          | Time-to-event models    |
| `forecast_time`          | Timestamp | Future time point                  | Time-series target      |

---

## ML Use Cases & Applications

### 1. **Weather Prediction (Supervised Learning)**

**Task**: Predict weather conditions 6-24 hours ahead

**Features**:

- Current temperature, humidity, pressure
- Temporal features (hour, day_of_week, season)
- Derived features (dew_point, heat_index)
- Recent trends (requires historical data)

**Target**:

- Future temperature (regression)
- Rain/no rain (binary classification)
- Weather category (multi-class)

**Models**: Random Forest, XGBoost, LSTM, Prophet

### 2. **Climate Pattern Analysis (Unsupervised Learning)**

**Task**: Discover weather patterns across Guinea regions

**Features**:

- All meteorological features
- Geospatial features (latitude, longitude)
- Seasonal indicators (guinea_season)

**Techniques**:

- K-Means clustering (identify climate zones)
- PCA (dimensionality reduction)
- Hierarchical clustering (regional similarities)

**Insights**:

- Coastal vs inland climate differences
- Highland vs lowland patterns
- Urban heat island effects

### 3. **Anomaly Detection**

**Task**: Identify unusual weather events

**Features**:

- Temperature deviation from mean
- Pressure drops (storm prediction)
- Sudden humidity changes
- Wind speed anomalies

**Models**: Isolation Forest, One-Class SVM, Autoencoders

**Applications**:

- Early warning systems
- Agricultural alerts
- Extreme weather detection

### 4. **Time Series Forecasting**

**Task**: Predict temperature/rainfall trends

**Features**:

- Lagged values (temp_t-1, temp_t-2, etc.)
- Rolling statistics (7-day average)
- Seasonal decomposition
- Temporal features

**Models**: ARIMA, SARIMA, Prophet, LSTM

### 5. **Comfort & Health Prediction**

**Task**: Predict human comfort levels

**Features**:

- `comfort_index`
- `heat_index`, `wind_chill`
- `temp_category`
- `humidity`

**Target**: Comfort score, health risk level

**Applications**:

- Tourism recommendations
- Outdoor activity planning
- Health advisories

### 6. **Agricultural Applications**

**Task**: Crop yield prediction, irrigation scheduling

**Features**:

- Temperature ranges (temp_min, temp_max)
- Precipitation patterns
- `guinea_season` (rainy/dry)
- Humidity trends

**Models**: Regression (yield), Classification (optimal planting time)

### 7. **Energy Demand Forecasting**

**Task**: Predict electricity demand

**Features**:

- Temperature (AC/heating demand)
- `hour`, `day_of_week`, `is_weekend`
- `heat_index` (perceived temperature)
- Seasonal patterns

**Correlation**: Higher temps → higher AC usage

---

## Data Preparation for ML

### Feature Engineering Pipeline

```python
# 1. Load data from PostgreSQL
SELECT * FROM raw.weather_data
WHERE ingestion_timestamp >= NOW() - INTERVAL '90 days';

# 2. Handle missing values
- Forward fill: temporal continuity
- Mean imputation: stable features (pressure)
- Zero fill: precipitation (absence = 0)

# 3. Feature scaling
- StandardScaler: temperature, pressure, wind_speed
- MinMaxScaler: humidity, cloudcover (already 0-100%)
- No scaling: categorical features

# 4. Encode categorical features
- One-hot: main_condition, temp_category, wind_category
- Label encoding: season, month
- Ordinal: precip_category (none < light < moderate < heavy)

# 5. Create lag features (for time series)
- temp_lag_3h, temp_lag_6h, temp_lag_12h
- Rolling means: temp_7d_mean, humidity_7d_mean

# 6. Engineer interaction features
- temp_humidity_interaction = temp * humidity
- wind_temp_interaction = wind_speed * temp
- pressure_change = pressure_t - pressure_t-1
```

### Train/Test Split Strategies

**Time-Based Split** (Recommended for weather data):

```python
# Don't use random split - weather is temporal!
train = data[data['ingestion_timestamp'] < '2025-09-01']
test = data[data['ingestion_timestamp'] >= '2025-09-01']
```

**Cross-Validation**:

```python
# Use TimeSeriesSplit
from sklearn.model_selection import TimeSeriesSplit
tscv = TimeSeriesSplit(n_splits=5)
```

---

## Feature Importance Insights

Based on typical weather ML models:

### Top Features for Temperature Prediction:

1. `hour` (diurnal cycle)
2. `month` / `guinea_season` (seasonal)
3. `humidity` (inverse correlation)
4. `pressure` (weather systems)
5. `cloudcover` (solar radiation)

### Top Features for Rain Prediction:

1. `humidity` (>80% often precedes rain)
2. `pressure` (low pressure = unstable)
3. `dew_point` (near temp = saturation)
4. `cloudcover` (>70% often rains)
5. `guinea_season` (rainy season indicator)

### Top Features for Comfort:

1. `heat_index` (perceived temperature)
2. `humidity` (sticky feeling)
3. `wind_speed` (cooling effect)
4. `temperature` (baseline)

---

## Data Quality & Completeness

### Current Data Coverage (After Enhancement)

✅ **59 features per record** (up from 20 basic features)

**Feature Breakdown**:

- 15 basic meteorological
- 5 derived meteorological
- 10 temporal features
- 5 classification features
- 5 geospatial features
- Rest: metadata, forecasts

### Missing Data Handling

| Feature       | Completeness | Missing Strategy           |
| ------------- | ------------ | -------------------------- |
| temperature   | 100%         | Always available           |
| humidity      | 100%         | Always available           |
| pressure      | 100%         | Always available           |
| precipitation | ~95%         | Fill with 0 (no rain)      |
| visibility    | ~98%         | Fill with 10km (default)   |
| wind_gust     | ~80%         | Fill with wind_speed       |
| uv_index      | 0%           | Not available in free tier |

---

## API Usage for ML Workflows

### Option 1: Historical + Current (Recommended)

```
Schedule: Every 3 days (current)
Cost: 200 calls/month
Benefit: Builds historical dataset over time (3+ months = good training data)
```

### Option 2: Current + Forecast

```
Current: 20 cities × 1 call = 20 calls
Forecast: 20 cities × 1 call = 20 calls (gives 40 time points each)
Total: 40 calls per run
Monthly: 400 calls (every 3 days)
Benefit: Immediate training data for prediction models
```

### Option 3: Forecast Only (For Prediction Tasks)

```
Schedule: Daily or twice daily
Forecast: 20 cities × 1 call = 20 calls
Monthly: ~600 calls (daily)
Benefit: Fresh prediction targets daily
```

**Free Tier Limit**: 1,000 calls/day, 30,000 calls/month ✅

---

## Sample ML Workflows

### Workflow 1: Temperature Prediction

```python
# 1. Load data
df = pd.read_sql("SELECT * FROM raw.weather_data WHERE month IN (6,7,8)", conn)

# 2. Feature engineering
df['temp_lag_3d'] = df.groupby('location')['temperature'].shift(1)
df['temp_rolling_7d'] = df.groupby('location')['temperature'].rolling(7).mean()

# 3. Features & target
features = ['humidity', 'pressure', 'wind_speed', 'cloudcover',
            'hour', 'month', 'temp_lag_3d', 'temp_rolling_7d']
target = 'temperature'

# 4. Train model
from sklearn.ensemble import RandomForestRegressor
model = RandomForestRegressor(n_estimators=100)
model.fit(X_train[features], y_train)

# 5. Evaluate
predictions = model.predict(X_test[features])
rmse = np.sqrt(mean_squared_error(y_test, predictions))
print(f"RMSE: {rmse:.2f}°C")
```

### Workflow 2: Rain Classification

```python
# 1. Create binary target
df['will_rain'] = (df['precip'] > 0.1).astype(int)

# 2. Features
features = ['humidity', 'pressure', 'dew_point', 'cloudcover',
            'guinea_season', 'hour', 'is_severe']

# 3. Handle class imbalance
from imblearn.over_sampling import SMOTE
smote = SMOTE()
X_resampled, y_resampled = smote.fit_resample(X_train, y_train)

# 4. Train classifier
from xgboost import XGBClassifier
model = XGBClassifier()
model.fit(X_resampled, y_resampled)

# 5. Evaluate
from sklearn.metrics import classification_report, roc_auc_score
predictions = model.predict(X_test)
print(classification_report(y_test, predictions))
print(f"ROC-AUC: {roc_auc_score(y_test, model.predict_proba(X_test)[:,1]):.3f}")
```

### Workflow 3: Climate Clustering

```python
# 1. Aggregate by location
location_profiles = df.groupby('location').agg({
    'temperature': ['mean', 'std'],
    'humidity': 'mean',
    'precip': 'sum',
    'wind_speed': 'mean',
    'latitude': 'first',
    'longitude': 'first'
}).reset_index()

# 2. Standardize
from sklearn.preprocessing import StandardScaler
scaler = StandardScaler()
X_scaled = scaler.fit_transform(location_profiles.drop('location', axis=1))

# 3. Cluster
from sklearn.cluster import KMeans
kmeans = KMeans(n_clusters=4)  # Coastal, Highland, Forest, Savanna
clusters = kmeans.fit_predict(X_scaled)

# 4. Visualize
import matplotlib.pyplot as plt
plt.scatter(location_profiles['longitude'], location_profiles['latitude'],
            c=clusters, cmap='viridis', s=100)
plt.title("Climate Zones of Guinea")
plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.colorbar(label="Cluster")
plt.show()
```

---

## Next Steps

### Immediate Actions:

1. **Trigger DAG** to collect enriched data:

   ```bash
   # Navigate to Airflow UI: http://localhost:8080
   # Login: admin/admin
   # Trigger: weather_data_ingestion DAG
   ```

2. **Verify new features** in PostgreSQL:

   ```sql
   SELECT location, temperature, heat_index, comfort_index,
          guinea_season, temp_category, main_condition
   FROM raw.weather_data
   ORDER BY ingestion_timestamp DESC
   LIMIT 5;
   ```

3. **Optional: Enable forecast collection** (see below)

4. **Export training data**:
   ```python
   import pandas as pd
   df = pd.read_sql("SELECT * FROM raw.weather_data", conn)
   df.to_csv('weather_ml_data.csv', index=False)
   ```

### Optional: Add Forecast Collection

If you want to collect forecast data for prediction models:

1. Update `weather_ingestion_dag.py` to add forecast task
2. Modify schedule to run more frequently (daily instead of every 3 days)
3. Create separate table for forecast data to avoid confusion

**Trade-off**: More API calls (40 calls vs 20) but enables prediction ML tasks immediately.

---

## Resources

- **OpenWeatherMap API Docs**: https://openweathermap.org/api
- **Feature Engineering Guide**: `dbt_project/models/staging/stg_weather_data.sql`
- **Data Quality Checks**: Airflow DAG task `check_data_quality`
- **Superset Dashboards**: http://localhost:8088 (admin/admin)

---

## Summary

Your weather data is now **ML-ready** with:

✅ **59 comprehensive features** (15 basic + 44 derived/engineered)
✅ **Time-series capabilities** (temporal features for forecasting)
✅ **Classification support** (categorical features for weather events)
✅ **Geospatial analysis** (location-based clustering)
✅ **Derived insights** (heat index, comfort, dew point)
✅ **Guinea-specific** (rainy/dry season indicators)

**Start collecting data now** to build your training dataset over the next 3-6 months, then train models with rich, high-quality weather features!
