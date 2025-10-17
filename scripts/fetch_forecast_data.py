"""
Fetch weather forecast data from OpenWeatherMap API for ML training
"""
import os
import requests
from datetime import datetime
from typing import Dict, List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ForecastAPI:
    """Class to fetch and process weather forecast data for ML"""
    
    FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize ForecastAPI
        
        Args:
            api_key: OpenWeatherMap API key. If None, reads from environment variable.
        """
        self.api_key = api_key or os.getenv("OPENWEATHER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENWEATHER_API_KEY not found in environment variables")
    
    def fetch_forecast(self, location: str) -> Dict:
        """
        Fetch 5-day / 3-hour forecast for a location
        
        Args:
            location: City name (e.g., "Conakry,GN")
        
        Returns:
            Dictionary containing forecast data (40 time points)
        """
        params = {
            "appid": self.api_key,
            "q": location,
            "units": "metric"
        }
        
        try:
            response = requests.get(self.FORECAST_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("cod") != "200":
                logger.error(f"API Error: {data.get('message', 'Unknown error')}")
                raise Exception(f"API Error: {data.get('message', 'Unknown error')}")
            
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {str(e)}")
            raise
    
    def transform_forecast_data(self, raw_forecast: Dict) -> List[Dict]:
        """
        Transform raw forecast data into ML-ready format
        
        Args:
            raw_forecast: Raw API response with forecast list
        
        Returns:
            List of transformed forecast records (one per 3-hour period)
        """
        city_info = raw_forecast.get("city", {})
        forecast_list = raw_forecast.get("list", [])
        
        transformed_forecasts = []
        
        for forecast in forecast_list:
            # Extract data similar to current weather
            main = forecast.get("main", {})
            weather = forecast.get("weather", [{}])[0]
            wind = forecast.get("wind", {})
            clouds = forecast.get("clouds", {})
            
            dt = forecast.get("dt")
            dt_obj = datetime.fromtimestamp(dt)
            
            temp = main.get("temp")
            humidity = main.get("humidity")
            wind_speed = wind.get("speed")
            pressure = main.get("pressure")
            precip = forecast.get("rain", {}).get("3h", 0) + forecast.get("snow", {}).get("3h", 0)
            
            record = {
                # Location info
                "location": city_info.get("name"),
                "country": city_info.get("country"),
                "latitude": city_info.get("coord", {}).get("lat"),
                "longitude": city_info.get("coord", {}).get("lon"),
                
                # Forecast time
                "forecast_time": dt_obj.isoformat(),
                "forecast_timestamp": dt,
                
                # Weather data
                "temperature": temp,
                "temp_min": main.get("temp_min"),
                "temp_max": main.get("temp_max"),
                "feels_like": main.get("feels_like"),
                "pressure": pressure,
                "pressure_sea_level": main.get("sea_level", pressure),
                "pressure_ground_level": main.get("grnd_level", pressure),
                "humidity": humidity,
                "wind_speed": wind_speed,
                "wind_degree": wind.get("deg"),
                "wind_gust": wind.get("gust", wind_speed),
                "cloudcover": clouds.get("all"),
                "precipitation_3h": precip,
                "weather_code": weather.get("id"),
                "weather_description": weather.get("description"),
                "weather_main": weather.get("main"),
                "visibility": forecast.get("visibility", 10000) / 1000,
                "pop": forecast.get("pop", 0),  # Probability of precipitation
                
                # Time features
                "hour": dt_obj.hour,
                "day_of_week": dt_obj.weekday(),
                "month": dt_obj.month,
                "is_weekend": dt_obj.weekday() >= 5,
                
                # Metadata
                "ingestion_timestamp": datetime.now().isoformat(),
                "forecast_horizon_hours": (dt_obj - datetime.now()).total_seconds() / 3600
            }
            
            transformed_forecasts.append(record)
        
        return transformed_forecasts
    
    def fetch_forecasts_for_cities(self, cities: List[str]) -> List[Dict]:
        """
        Fetch forecasts for multiple cities
        
        Args:
            cities: List of city names
        
        Returns:
            List of all forecast records from all cities
        """
        all_forecasts = []
        
        for city in cities:
            try:
                raw_forecast = self.fetch_forecast(city)
                transformed = self.transform_forecast_data(raw_forecast)
                all_forecasts.extend(transformed)
                logger.info(f"Fetched {len(transformed)} forecast records for {city}")
            except Exception as e:
                logger.error(f"Failed to fetch forecast for {city}: {str(e)}")
        
        return all_forecasts


if __name__ == "__main__":
    # Example usage
    api = ForecastAPI()
    
    # Test with Guinea cities
    test_cities = ["Conakry,GN", "Kankan,GN"]
    
    # Fetch forecasts
    forecasts = api.fetch_forecasts_for_cities(test_cities)
    
    print(f"\nFetched {len(forecasts)} total forecast records")
    if forecasts:
        print(f"\nSample forecast record:")
        sample = forecasts[0]
        print(f"  Location: {sample['location']}")
        print(f"  Forecast Time: {sample['forecast_time']}")
        print(f"  Temperature: {sample['temperature']}°C")
        print(f"  Precipitation Probability: {sample['pop']*100}%")
        print(f"  Forecast Horizon: {sample['forecast_horizon_hours']:.1f} hours")
