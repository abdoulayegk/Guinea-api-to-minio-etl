"""
Update PostgreSQL schema to support ML-enhanced weather data
"""

CREATE_ML_ENHANCED_SCHEMA = """
-- Drop existing table to recreate with new schema
DROP TABLE IF EXISTS raw.weather_data CASCADE;

-- Create ML-enhanced weather data table
CREATE TABLE IF NOT EXISTS raw.weather_data (
    id SERIAL PRIMARY KEY,
    
    -- Location Information
    location VARCHAR(100) NOT NULL,
    country VARCHAR(10),
    region VARCHAR(100),
    latitude FLOAT,
    longitude FLOAT,
    
    -- Observation Time
    observation_time TIME,
    
    -- Basic Weather Data
    temperature FLOAT,
    temp_min FLOAT,
    temp_max FLOAT,
    feelslike FLOAT,
    weather_code INTEGER,
    weather_icons TEXT[],
    weather_descriptions TEXT[],
    
    -- Wind Data
    wind_speed FLOAT,
    wind_degree FLOAT,
    wind_dir VARCHAR(10),
    wind_gust FLOAT,
    
    -- Atmospheric Data
    pressure FLOAT,
    pressure_sea_level FLOAT,
    pressure_ground_level FLOAT,
    humidity FLOAT,
    
    -- Precipitation & Visibility
    precip FLOAT,
    cloudcover FLOAT,
    visibility FLOAT,
    uv_index FLOAT,
    
    -- Day/Night
    is_day VARCHAR(3),
    
    -- ML-Enhanced: Derived Meteorological Features
    heat_index FLOAT,
    wind_chill FLOAT,
    dew_point FLOAT,
    comfort_index FLOAT,
    pressure_category VARCHAR(20),
    
    -- ML-Enhanced: Temporal Features
    hour INTEGER,
    day_of_week INTEGER,
    day_of_month INTEGER,
    month INTEGER,
    quarter INTEGER,
    year INTEGER,
    season VARCHAR(20),
    guinea_season VARCHAR(20),
    is_weekend BOOLEAN,
    week_of_year INTEGER,
    
    -- ML-Enhanced: Weather Classification
    main_condition VARCHAR(50),
    is_severe BOOLEAN,
    temp_category VARCHAR(20),
    wind_category VARCHAR(20),
    precip_category VARCHAR(20),
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ingestion_timestamp TIMESTAMP
);

-- Create indexes for ML queries
CREATE INDEX idx_location ON raw.weather_data(location);
CREATE INDEX idx_timestamp ON raw.weather_data(ingestion_timestamp);
CREATE INDEX idx_date ON raw.weather_data(created_at);
CREATE INDEX idx_month_year ON raw.weather_data(year, month);
CREATE INDEX idx_season ON raw.weather_data(guinea_season);
CREATE INDEX idx_location_timestamp ON raw.weather_data(location, ingestion_timestamp);

-- Create index for geospatial queries
CREATE INDEX idx_coords ON raw.weather_data(latitude, longitude);

-- Create index for weather conditions (ML classification)
CREATE INDEX idx_condition ON raw.weather_data(main_condition);
CREATE INDEX idx_temp_category ON raw.weather_data(temp_category);
"""

CREATE_FORECAST_TABLE = """
-- Create separate table for forecast data (optional)
CREATE TABLE IF NOT EXISTS raw.weather_forecast (
    id SERIAL PRIMARY KEY,
    
    -- Location
    location VARCHAR(100) NOT NULL,
    country VARCHAR(10),
    latitude FLOAT,
    longitude FLOAT,
    
    -- Forecast Time
    forecast_time TIMESTAMP NOT NULL,
    forecast_timestamp BIGINT,
    forecast_horizon_hours FLOAT,
    
    -- Weather Data
    temperature FLOAT,
    temp_min FLOAT,
    temp_max FLOAT,
    feels_like FLOAT,
    pressure FLOAT,
    pressure_sea_level FLOAT,
    pressure_ground_level FLOAT,
    humidity FLOAT,
    
    -- Wind
    wind_speed FLOAT,
    wind_degree FLOAT,
    wind_gust FLOAT,
    
    -- Precipitation & Cloud
    cloudcover FLOAT,
    precipitation_3h FLOAT,
    pop FLOAT,  -- Probability of precipitation
    visibility FLOAT,
    
    -- Weather Condition
    weather_code INTEGER,
    weather_description TEXT,
    weather_main VARCHAR(50),
    
    -- Time Features
    hour INTEGER,
    day_of_week INTEGER,
    month INTEGER,
    is_weekend BOOLEAN,
    
    -- Metadata
    ingestion_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for forecast queries
CREATE INDEX idx_forecast_location ON raw.weather_forecast(location);
CREATE INDEX idx_forecast_time ON raw.weather_forecast(forecast_time);
CREATE INDEX idx_forecast_location_time ON raw.weather_forecast(location, forecast_time);
CREATE INDEX idx_forecast_horizon ON raw.weather_forecast(forecast_horizon_hours);
"""

# SQL for feature engineering views
CREATE_ML_VIEWS = """
-- Create materialized view for ML-ready aggregated features
CREATE MATERIALIZED VIEW IF NOT EXISTS ml.daily_weather_features AS
SELECT 
    location,
    DATE(created_at) as date,
    
    -- Temperature aggregations
    AVG(temperature) as temp_avg,
    MIN(temperature) as temp_min,
    MAX(temperature) as temp_max,
    STDDEV(temperature) as temp_stddev,
    
    -- Derived features
    AVG(heat_index) as heat_index_avg,
    AVG(comfort_index) as comfort_index_avg,
    AVG(dew_point) as dew_point_avg,
    
    -- Other meteorological
    AVG(humidity) as humidity_avg,
    AVG(pressure) as pressure_avg,
    AVG(wind_speed) as wind_speed_avg,
    MAX(wind_gust) as wind_gust_max,
    SUM(precip) as total_precipitation,
    AVG(cloudcover) as cloudcover_avg,
    
    -- Weather patterns
    MODE() WITHIN GROUP (ORDER BY main_condition) as dominant_condition,
    BOOL_OR(is_severe) as had_severe_weather,
    
    -- Temporal context
    MAX(guinea_season) as season,
    MAX(month) as month,
    
    -- Count records
    COUNT(*) as num_observations
    
FROM raw.weather_data
GROUP BY location, DATE(created_at);

-- Create index on materialized view
CREATE INDEX idx_ml_daily_location_date ON ml.daily_weather_features(location, date);

-- Create view for time-series features with lags
CREATE VIEW IF NOT EXISTS ml.weather_with_lags AS
SELECT 
    w.*,
    LAG(temperature, 1) OVER (PARTITION BY location ORDER BY ingestion_timestamp) as temp_lag_1,
    LAG(temperature, 2) OVER (PARTITION BY location ORDER BY ingestion_timestamp) as temp_lag_2,
    LAG(humidity, 1) OVER (PARTITION BY location ORDER BY ingestion_timestamp) as humidity_lag_1,
    LAG(pressure, 1) OVER (PARTITION BY location ORDER BY ingestion_timestamp) as pressure_lag_1,
    
    -- Rolling averages (7 records window)
    AVG(temperature) OVER (PARTITION BY location ORDER BY ingestion_timestamp ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) as temp_rolling_7,
    AVG(humidity) OVER (PARTITION BY location ORDER BY ingestion_timestamp ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) as humidity_rolling_7,
    AVG(pressure) OVER (PARTITION BY location ORDER BY ingestion_timestamp ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) as pressure_rolling_7
    
FROM raw.weather_data w;
"""

# Create ML schema
CREATE_ML_SCHEMA = """
CREATE SCHEMA IF NOT EXISTS ml;
"""

if __name__ == "__main__":
    print("SQL Schema for ML-Enhanced Weather Data")
    print("=" * 70)
    print("\nExecute these SQL statements in PostgreSQL:")
    print("\n1. Create ML-enhanced weather data table:")
    print(CREATE_ML_ENHANCED_SCHEMA)
    print("\n2. (Optional) Create forecast table:")
    print(CREATE_FORECAST_TABLE)
    print("\n3. Create ML schema and views:")
    print(CREATE_ML_SCHEMA)
    print(CREATE_ML_VIEWS)
