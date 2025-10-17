"""
Fetch weather data from Weatherstack API
"""
import os
import requests
from datetime import datetime
from typing import Dict, List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WeatherstackAPI:
    """Class to interact with Weatherstack API"""
    
    BASE_URL = "http://api.weatherstack.com/current"
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize WeatherstackAPI
        
        Args:
            api_key: Weatherstack API key. If None, reads from environment variable.
        """
        self.api_key = api_key or os.getenv("WEATHERSTACK_API_KEY")
        if not self.api_key:
            raise ValueError("WEATHERSTACK_API_KEY not found in environment variables")
    
    def fetch_weather(self, location: str) -> Dict:
        """
        Fetch current weather data for a location
        
        Args:
            location: City name or coordinates (e.g., "Paris" or "40.7128,-74.0060")
        
        Returns:
            Dictionary containing weather data
        """
        params = {
            "access_key": self.api_key,
            "query": location,
            "units": "m"  # metric units
        }
        
        try:
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if "error" in data:
                logger.error(f"API Error: {data['error']}")
                raise Exception(f"API Error: {data['error']}")
            
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {str(e)}")
            raise
    
    def fetch_multiple_locations(self, locations: List[str]) -> List[Dict]:
        """
        Fetch weather data for multiple locations
        
        Args:
            locations: List of location names
        
        Returns:
            List of dictionaries containing weather data
        """
        results = []
        for location in locations:
            try:
                data = self.fetch_weather(location)
                results.append(data)
                logger.info(f"Successfully fetched weather for {location}")
            except Exception as e:
                logger.error(f"Failed to fetch weather for {location}: {str(e)}")
        
        return results
    
    @staticmethod
    def transform_weather_data(raw_data: Dict) -> Dict:
        """
        Transform raw API response to database-ready format
        
        Args:
            raw_data: Raw API response
        
        Returns:
            Transformed data dictionary
        """
        location = raw_data.get("location", {})
        current = raw_data.get("current", {})
        
        # Parse observation time
        obs_time = current.get("observation_time", "")
        try:
            # Store as string instead of time object for JSON serialization
            observation_time = obs_time
        except:
            observation_time = None
        
        transformed = {
            "location": location.get("name"),
            "country": location.get("country"),
            "region": location.get("region"),
            "latitude": location.get("lat"),
            "longitude": location.get("lon"),
            "observation_time": observation_time,
            "temperature": current.get("temperature"),
            "weather_code": current.get("weather_code"),
            "weather_icons": current.get("weather_icons", []),
            "weather_descriptions": current.get("weather_descriptions", []),
            "wind_speed": current.get("wind_speed"),
            "wind_degree": current.get("wind_degree"),
            "wind_dir": current.get("wind_dir"),
            "pressure": current.get("pressure"),
            "precip": current.get("precip"),
            "humidity": current.get("humidity"),
            "cloudcover": current.get("cloudcover"),
            "feelslike": current.get("feelslike"),
            "uv_index": current.get("uv_index"),
            "visibility": current.get("visibility"),
            "is_day": current.get("is_day"),
            "ingestion_timestamp": datetime.now().isoformat()
        }
        
        return transformed


if __name__ == "__main__":
    # Example usage
    api = WeatherstackAPI()
    
    # Test locations
    test_locations = ["Conakry", "Paris", "New York", "Tokyo"]
    
    # Fetch weather data
    results = api.fetch_multiple_locations(test_locations)
    
    # Transform and display
    for result in results:
        transformed = api.transform_weather_data(result)
        print(f"\nWeather in {transformed['location']}:")
        print(f"  Temperature: {transformed['temperature']}°C")
        print(f"  Description: {', '.join(transformed['weather_descriptions'])}")
        print(f"  Humidity: {transformed['humidity']}%")
        print(f"  Wind Speed: {transformed['wind_speed']} km/h")
