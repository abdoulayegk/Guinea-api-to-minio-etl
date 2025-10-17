#!/bin/bash
set -e

# Create weather_db database
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    CREATE DATABASE weather_db;
EOSQL

# Connect to weather_db and create schema and tables
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "weather_db" <<-EOSQL
    -- Create raw schema for ingested data
    CREATE SCHEMA IF NOT EXISTS raw;
    
    -- Create analytics schema for transformed data
    CREATE SCHEMA IF NOT EXISTS analytics;
    
    -- Create raw weather data table
    CREATE TABLE IF NOT EXISTS raw.weather_data (
        id SERIAL PRIMARY KEY,
        location VARCHAR(255) NOT NULL,
        country VARCHAR(100),
        region VARCHAR(100),
        latitude DECIMAL(10, 6),
        longitude DECIMAL(10, 6),
        observation_time TIMESTAMP,
        temperature DECIMAL(5, 2),
        weather_code INTEGER,
        weather_icons TEXT[],
        weather_descriptions TEXT[],
        wind_speed DECIMAL(5, 2),
        wind_degree INTEGER,
        wind_dir VARCHAR(10),
        pressure DECIMAL(7, 2),
        precip DECIMAL(5, 2),
        humidity INTEGER,
        cloudcover INTEGER,
        feelslike DECIMAL(5, 2),
        uv_index INTEGER,
        visibility DECIMAL(5, 2),
        is_day CHAR(3),
        ingestion_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Create index on location and observation_time
    CREATE INDEX IF NOT EXISTS idx_weather_location ON raw.weather_data(location);
    CREATE INDEX IF NOT EXISTS idx_weather_observation_time ON raw.weather_data(observation_time);
    CREATE INDEX IF NOT EXISTS idx_weather_created_at ON raw.weather_data(created_at);
    
    -- Grant permissions
    GRANT ALL PRIVILEGES ON SCHEMA raw TO $POSTGRES_USER;
    GRANT ALL PRIVILEGES ON SCHEMA analytics TO $POSTGRES_USER;
    GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA raw TO $POSTGRES_USER;
    GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA analytics TO $POSTGRES_USER;
    GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA raw TO $POSTGRES_USER;
    GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA analytics TO $POSTGRES_USER;
EOSQL

echo "Database initialization completed!"
