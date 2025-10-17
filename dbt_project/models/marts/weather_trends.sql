{{
    config(
        materialized='table'
    )
}}

with daily_summary as (
    select * from {{ ref('weather_daily_summary') }}
),

temperature_analysis as (
    select
        location,
        country,
        date,
        avg_temperature,
        avg(avg_temperature) over (
            partition by location 
            order by date 
            rows between 6 preceding and current row
        ) as temp_7day_moving_avg,
        avg(avg_temperature) over (
            partition by location 
            order by date 
            rows between 29 preceding and current row
        ) as temp_30day_moving_avg,
        avg_temperature - lag(avg_temperature, 1) over (
            partition by location 
            order by date
        ) as temp_day_over_day_change,
        avg_humidity,
        total_precipitation,
        most_common_weather
    from daily_summary
)

select * from temperature_analysis
