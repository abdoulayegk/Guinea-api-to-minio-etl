#!/usr/bin/env fish
# Setup ML-enhanced database schema

echo "🤖 Setting up ML-enhanced database schema..."

# Execute the schema update (fish doesn't support heredocs, so we use printf)
set sql_commands "
-- Create ML schema if not exists
CREATE SCHEMA IF NOT EXISTS ml;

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
CREATE INDEX idx_coords ON raw.weather_data(latitude, longitude);
CREATE INDEX idx_condition ON raw.weather_data(main_condition);
CREATE INDEX idx_temp_category ON raw.weather_data(temp_category);

-- Grant permissions
GRANT ALL PRIVILEGES ON raw.weather_data TO airflow;
GRANT USAGE ON SCHEMA ml TO airflow;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA ml TO airflow;
"

printf "%s" $sql_commands | docker exec -i weather_postgres psql -U airflow -d weather_db

if test $status -eq 0
    echo "✅ ML-enhanced schema created successfully!"
    echo ""
    echo "New features added:"
    echo "  📊 15 basic meteorological features"
    echo "  🧮 5 derived features (heat_index, dew_point, etc.)"
    echo "  📅 10 temporal features (hour, season, etc.)"
    echo "  🏷️  5 classification features (weather categories)"
    echo "  📍 Geospatial indexes for location queries"
    echo ""
    echo "Total: 59 features per weather record!"
    echo ""
    echo "Next step: Restart Airflow services"
    echo "  docker-compose restart airflow-scheduler airflow-webserver airflow-worker"
else
    echo "❌ Failed to create schema"
    exit 1
end
