{{
    config(
        materialized='table'
    )
}}

with weather_data as (
    select * from {{ ref('stg_weather_data') }}
),

daily_aggregates as (
    select
        location,
        country,
        date(observation_date) as date,
        count(*) as observation_count,
        round(avg(temperature)::numeric, 2) as avg_temperature,
        round(min(temperature)::numeric, 2) as min_temperature,
        round(max(temperature)::numeric, 2) as max_temperature,
        round(avg(feels_like_temperature)::numeric, 2) as avg_feels_like,
        round(avg(humidity)::numeric, 2) as avg_humidity,
        round(min(humidity)::numeric, 2) as min_humidity,
        round(max(humidity)::numeric, 2) as max_humidity,
        round(avg(wind_speed)::numeric, 2) as avg_wind_speed,
        round(max(wind_speed)::numeric, 2) as max_wind_speed,
        round(avg(pressure)::numeric, 2) as avg_pressure,
        round(sum(precipitation)::numeric, 2) as total_precipitation,
        round(avg(cloud_cover)::numeric, 2) as avg_cloud_cover,
        round(avg(visibility)::numeric, 2) as avg_visibility,
        max(uv_index) as max_uv_index,
        mode() within group (order by weather_description) as most_common_weather
    from weather_data
    group by location, country, date(observation_date)
)

select * from daily_aggregates
