{{
    config(
        materialized='table'
    )
}}

with weather_data as (
    select * from {{ ref('stg_weather_data') }}
),

hourly_aggregates as (
    select
        location,
        country,
        date_trunc('hour', observation_date) as hour,
        count(*) as observation_count,
        round(avg(temperature)::numeric, 2) as avg_temperature,
        round(avg(humidity)::numeric, 2) as avg_humidity,
        round(avg(wind_speed)::numeric, 2) as avg_wind_speed,
        round(avg(pressure)::numeric, 2) as avg_pressure,
        round(sum(precipitation)::numeric, 2) as total_precipitation,
        mode() within group (order by weather_description) as weather_description
    from weather_data
    group by location, country, date_trunc('hour', observation_date)
)

select * from hourly_aggregates
