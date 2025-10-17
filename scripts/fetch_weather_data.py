"""
Fetch weather data from OpenWeatherMap API
"""
import os
import requests
from datetime import datetime
from typing import Dict, List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OpenWeatherAPI:
    """Class to interact with OpenWeatherMap API"""
    
    BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
    FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"  # 5 day / 3 hour forecast
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize OpenWeatherAPI
        
        Args:
            api_key: OpenWeatherMap API key. If None, reads from environment variable.
        """
        self.api_key = api_key or os.getenv("OPENWEATHER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENWEATHER_API_KEY not found in environment variables")
    
    def fetch_weather(self, location: str) -> Dict:
        """
        Fetch current weather data for a location
        
        Args:
            location: City name (e.g., "Paris" or "Conakry,GN")
        
        Returns:
            Dictionary containing weather data
        """
        params = {
            "appid": self.api_key,
            "q": location,
            "units": "metric"  # Celsius, meters/sec
        }
        
        try:
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("cod") != 200:
                logger.error(f"API Error: {data.get('message', 'Unknown error')}")
                raise Exception(f"API Error: {data.get('message', 'Unknown error')}")
            
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {str(e)}")
            raise
    
    def fetch_forecast(self, location: str) -> Dict:
        """
        Fetch 5-day weather forecast for a location (3-hour intervals)
        
        Args:
            location: City name (e.g., "Paris" or "Conakry,GN")
        
        Returns:
            Dictionary containing forecast data
        """
        params = {
            "appid": self.api_key,
            "q": location,
            "units": "metric"  # Celsius, meters/sec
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
    def calculate_derived_features(temp: float, humidity: float, wind_speed: float, 
                                   pressure: float) -> Dict:
        """
        Calculate ML-useful derived features
        
        Args:
            temp: Temperature in Celsius
            humidity: Humidity percentage
            wind_speed: Wind speed in m/s
            pressure: Pressure in hPa
        
        Returns:
            Dictionary of derived features
        """
        derived = {}
        
        # Heat Index (feels like during hot weather)
        if temp and humidity:
            # Simplified heat index calculation
            hi = temp + 0.33 * (humidity / 100.0) * 6.112 * (2.718 ** ((17.67 * temp) / (temp + 243.5))) - 0.70 * wind_speed - 4.00
            derived['heat_index'] = round(hi, 2)
        else:
            derived['heat_index'] = None
        
        # Wind Chill (feels like during cold weather)
        if temp and wind_speed and temp <= 10:
            # Wind chill only applies below 10°C
            wc = 13.12 + 0.6215 * temp - 11.37 * (wind_speed * 3.6) ** 0.16 + 0.3965 * temp * (wind_speed * 3.6) ** 0.16
            derived['wind_chill'] = round(wc, 2)
        else:
            # Guinea is tropical - wind chill rarely applies
            derived['wind_chill'] = None
        
        # Dew Point (temperature at which air becomes saturated)
        if temp and humidity:
            a = 17.27
            b = 237.7
            alpha = ((a * temp) / (b + temp)) + (humidity / 100.0)
            dew_point = (b * alpha) / (a - alpha)
            derived['dew_point'] = round(dew_point, 2)
        else:
            derived['dew_point'] = None
        
        # Comfort Index (0-100, higher is more comfortable)
        if temp and humidity:
            # Ideal: 20-26°C and 40-60% humidity
            temp_comfort = 100 - abs(23 - temp) * 5
            humidity_comfort = 100 - abs(50 - humidity) * 2
            derived['comfort_index'] = round((temp_comfort + humidity_comfort) / 2, 2)
        else:
            derived['comfort_index'] = None
        
        # Pressure tendency (will be useful after multiple readings)
        derived['pressure_category'] = (
            'high' if pressure and pressure > 1020 else
            'low' if pressure and pressure < 1000 else
            'normal'
        )
        
        return derived
    
    @staticmethod
    def extract_time_features(dt_timestamp: int) -> Dict:
        """
        Extract ML-useful time-based features
        
        Args:
            dt_timestamp: Unix timestamp
        
        Returns:
            Dictionary of time features
        """
        dt_obj = datetime.fromtimestamp(dt_timestamp)
        
        # Season calculation for Northern Hemisphere (Guinea is in Northern Hemisphere)
        month = dt_obj.month
        if month in [12, 1, 2]:
            season = 'winter'
        elif month in [3, 4, 5]:
            season = 'spring'
        elif month in [6, 7, 8]:
            season = 'summer'
        else:
            season = 'autumn'
        
        # Guinea has two main seasons: rainy (May-Oct) and dry (Nov-Apr)
        guinea_season = 'rainy' if month in [5, 6, 7, 8, 9, 10] else 'dry'
        
        return {
            'hour': dt_obj.hour,
            'day_of_week': dt_obj.weekday(),  # 0=Monday, 6=Sunday
            'day_of_month': dt_obj.day,
            'month': month,
            'quarter': (month - 1) // 3 + 1,
            'year': dt_obj.year,
            'season': season,
            'guinea_season': guinea_season,
            'is_weekend': dt_obj.weekday() >= 5,
            'week_of_year': dt_obj.isocalendar()[1]
        }
    
    @staticmethod
    def categorize_weather(weather_code: int, temp: float, wind_speed: float, 
                          precip: float) -> Dict:
        """
        Create ML-useful weather categories and labels
        
        Args:
            weather_code: OpenWeatherMap weather condition code
            temp: Temperature in Celsius
            wind_speed: Wind speed in m/s
            precip: Precipitation in mm
        
        Returns:
            Dictionary of weather categories
        """
        # Weather condition groups (OpenWeatherMap codes)
        # 2xx: Thunderstorm, 3xx: Drizzle, 5xx: Rain, 6xx: Snow
        # 7xx: Atmosphere (fog, etc), 800: Clear, 80x: Clouds
        
        categories = {}
        
        # Main weather category
        if 200 <= weather_code < 300:
            categories['main_condition'] = 'thunderstorm'
            categories['is_severe'] = True
        elif 300 <= weather_code < 400:
            categories['main_condition'] = 'drizzle'
            categories['is_severe'] = False
        elif 500 <= weather_code < 600:
            categories['main_condition'] = 'rain'
            categories['is_severe'] = weather_code >= 502  # Heavy rain
        elif 600 <= weather_code < 700:
            categories['main_condition'] = 'snow'
            categories['is_severe'] = True
        elif 700 <= weather_code < 800:
            categories['main_condition'] = 'atmosphere'  # Fog, mist, etc
            categories['is_severe'] = False
        elif weather_code == 800:
            categories['main_condition'] = 'clear'
            categories['is_severe'] = False
        else:
            categories['main_condition'] = 'clouds'
            categories['is_severe'] = False
        
        # Temperature categories
        if temp <= 15:
            categories['temp_category'] = 'cold'
        elif temp <= 25:
            categories['temp_category'] = 'mild'
        elif temp <= 35:
            categories['temp_category'] = 'warm'
        else:
            categories['temp_category'] = 'hot'
        
        # Wind categories (Beaufort scale simplified)
        if wind_speed < 1.5:
            categories['wind_category'] = 'calm'
        elif wind_speed < 5.5:
            categories['wind_category'] = 'light'
        elif wind_speed < 10.7:
            categories['wind_category'] = 'moderate'
        elif wind_speed < 17.2:
            categories['wind_category'] = 'strong'
        else:
            categories['wind_category'] = 'gale'
        
        # Precipitation intensity
        if precip == 0:
            categories['precip_category'] = 'none'
        elif precip < 2.5:
            categories['precip_category'] = 'light'
        elif precip < 10:
            categories['precip_category'] = 'moderate'
        else:
            categories['precip_category'] = 'heavy'
        
        return categories
    
    @staticmethod
    def transform_weather_data(raw_data: Dict) -> Dict:
        """
        Transform raw OpenWeatherMap API response to ML-ready format
        
        Args:
            raw_data: Raw API response from OpenWeatherMap
        
        Returns:
            Transformed data dictionary with ML features
        """
        # OpenWeatherMap response structure
        coord = raw_data.get("coord", {})
        weather = raw_data.get("weather", [{}])[0]  # First weather condition
        main = raw_data.get("main", {})
        wind = raw_data.get("wind", {})
        clouds = raw_data.get("clouds", {})
        sys = raw_data.get("sys", {})
        
        # Get observation time from dt (Unix timestamp)
        dt = raw_data.get("dt")
        observation_time = datetime.fromtimestamp(dt).strftime("%H:%M:%S") if dt else None
        
        # Extract base values
        temp = main.get("temp")
        humidity = main.get("humidity")
        wind_speed = wind.get("speed")
        pressure = main.get("pressure")
        precip = raw_data.get("rain", {}).get("1h", 0) + raw_data.get("snow", {}).get("1h", 0)
        weather_code = weather.get("id")
        
        # Base transformation
        transformed = {
            "location": raw_data.get("name"),
            "country": sys.get("country"),
            "region": "",  # OpenWeatherMap doesn't provide region
            "latitude": coord.get("lat"),
            "longitude": coord.get("lon"),
            "observation_time": observation_time,
            "temperature": temp,
            "weather_code": weather_code,
            "weather_icons": [weather.get("icon")] if weather.get("icon") else [],
            "weather_descriptions": [weather.get("description")] if weather.get("description") else [],
            "wind_speed": wind_speed,  # m/s
            "wind_degree": wind.get("deg"),
            "wind_dir": "",  # OpenWeatherMap doesn't provide wind direction as string
            "pressure": pressure,
            "precip": precip,
            "humidity": humidity,
            "cloudcover": clouds.get("all"),
            "feelslike": main.get("feels_like"),
            "uv_index": 0,  # Free tier doesn't include UV index
            "visibility": raw_data.get("visibility", 0) / 1000,  # Convert meters to km
            "is_day": "yes" if sys.get("sunrise", 0) < dt < sys.get("sunset", 0) else "no",
            "ingestion_timestamp": datetime.now().isoformat(),
            
            # Additional raw features for ML
            "temp_min": main.get("temp_min"),
            "temp_max": main.get("temp_max"),
            "pressure_sea_level": main.get("sea_level", pressure),
            "pressure_ground_level": main.get("grnd_level", pressure),
            "wind_gust": wind.get("gust", wind_speed),
        }
        
        # Add time-based features
        if dt:
            time_features = OpenWeatherAPI.extract_time_features(dt)
            transformed.update(time_features)
        
        # Add derived meteorological features
        if all([temp, humidity, wind_speed, pressure]):
            derived = OpenWeatherAPI.calculate_derived_features(temp, humidity, wind_speed, pressure)
            transformed.update(derived)
        
        # Add weather categorization
        if weather_code and temp and wind_speed is not None:
            categories = OpenWeatherAPI.categorize_weather(weather_code, temp, wind_speed, precip)
            transformed.update(categories)
        
        return transformed


if __name__ == "__main__":
    # Example usage
    api = OpenWeatherAPI()
    
    # Test locations
    test_locations = ["Conakry,GN", "Paris,FR", "New York,US", "Tokyo,JP"]
    
    # Fetch weather data
    results = api.fetch_multiple_locations(test_locations)
    
    # Transform and display
    for result in results:
        transformed = api.transform_weather_data(result)
        print(f"\nWeather in {transformed['location']}:")
        print(f"  Temperature: {transformed['temperature']}°C")
        print(f"  Description: {', '.join(transformed['weather_descriptions'])}")
        print(f"  Humidity: {transformed['humidity']}%")
        print(f"  Wind Speed: {transformed['wind_speed']} m/s")
