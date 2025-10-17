{{
    config(
        materialized='view'
    )
}}

with source_data as (
    select
        id,
        location,
        country,
        region,
        latitude,
        longitude,
        observation_time,
        temperature,
        weather_code,
        weather_descriptions,
        wind_speed,
        wind_degree,
        wind_dir,
        pressure,
        precip,
        humidity,
        cloudcover,
        feelslike,
        uv_index,
        visibility,
        is_day,
        created_at,
        ingestion_timestamp
    from {{ source('raw', 'weather_data') }}
),

cleaned_data as (
    select
        id,
        trim(location) as location,
        trim(country) as country,
        trim(region) as region,
        latitude,
        longitude,
        observation_time,
        temperature,
        weather_code,
        weather_descriptions[1] as weather_description,  -- Get first description
        wind_speed,
        wind_degree,
        wind_dir,
        pressure,
        precip as precipitation,
        humidity,
        cloudcover as cloud_cover,
        feelslike as feels_like_temperature,
        uv_index,
        visibility,
        case 
            when is_day = 'yes' then true
            when is_day = 'no' then false
            else null
        end as is_daytime,
        created_at as observation_date,
        ingestion_timestamp
    from source_data
    where location is not null
      and temperature is not null
)

select * from cleaned_data
