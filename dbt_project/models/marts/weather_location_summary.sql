{{
    config(
        materialized='table'
    )
}}

with weather_data as (
    select * from {{ ref('stg_weather_data') }}
),

location_stats as (
    select
        location,
        country,
        region,
        avg(latitude) as latitude,
        avg(longitude) as longitude,
        count(*) as total_observations,
        count(distinct date(observation_date)) as days_tracked,
        min(observation_date) as first_observation,
        max(observation_date) as last_observation,
        round(avg(temperature)::numeric, 2) as avg_temperature,
        round(min(temperature)::numeric, 2) as min_temperature_ever,
        round(max(temperature)::numeric, 2) as max_temperature_ever,
        round(avg(humidity)::numeric, 2) as avg_humidity,
        round(avg(wind_speed)::numeric, 2) as avg_wind_speed,
        round(avg(precipitation)::numeric, 2) as avg_precipitation,
        mode() within group (order by weather_description) as most_common_weather
    from weather_data
    group by location, country, region
)

select * from location_stats
