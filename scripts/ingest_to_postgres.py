"""
Ingest weather data into PostgreSQL database
"""
import psycopg2
from psycopg2.extras import execute_values
from typing import Dict, List
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WeatherDataIngestor:
    """Class to ingest weather data into PostgreSQL"""
    
    def __init__(self, host: str, port: int, database: str, user: str, password: str):
        """
        Initialize database connection
        
        Args:
            host: Database host
            port: Database port
            database: Database name
            user: Database user
            password: Database password
        """
        self.conn_params = {
            "host": host,
            "port": port,
            "database": database,
            "user": user,
            "password": password
        }
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """Establish database connection"""
        try:
            self.conn = psycopg2.connect(**self.conn_params)
            self.cursor = self.conn.cursor()
            logger.info("Database connection established")
        except Exception as e:
            logger.error(f"Failed to connect to database: {str(e)}")
            raise
    
    def close(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        logger.info("Database connection closed")
    
    def insert_weather_data(self, data: Dict) -> bool:
        """
        Insert single weather record into database (ML-enhanced)
        
        Args:
            data: Weather data dictionary
        
        Returns:
            True if successful, False otherwise
        """
        insert_query = """
            INSERT INTO raw.weather_data (
                location, country, region, latitude, longitude,
                observation_time, temperature, temp_min, temp_max, weather_code, 
                weather_icons, weather_descriptions, wind_speed, wind_degree, wind_dir,
                wind_gust, pressure, pressure_sea_level, pressure_ground_level,
                precip, humidity, cloudcover, feelslike, uv_index, visibility, is_day, 
                ingestion_timestamp,
                heat_index, wind_chill, dew_point, comfort_index, pressure_category,
                hour, day_of_week, day_of_month, month, quarter, year, 
                season, guinea_season, is_weekend, week_of_year,
                main_condition, is_severe, temp_category, wind_category, precip_category
            ) VALUES (
                %(location)s, %(country)s, %(region)s, %(latitude)s, %(longitude)s,
                %(observation_time)s, %(temperature)s, %(temp_min)s, %(temp_max)s, %(weather_code)s,
                %(weather_icons)s, %(weather_descriptions)s, %(wind_speed)s, %(wind_degree)s, %(wind_dir)s,
                %(wind_gust)s, %(pressure)s, %(pressure_sea_level)s, %(pressure_ground_level)s,
                %(precip)s, %(humidity)s, %(cloudcover)s, %(feelslike)s, %(uv_index)s, %(visibility)s, %(is_day)s,
                %(ingestion_timestamp)s,
                %(heat_index)s, %(wind_chill)s, %(dew_point)s, %(comfort_index)s, %(pressure_category)s,
                %(hour)s, %(day_of_week)s, %(day_of_month)s, %(month)s, %(quarter)s, %(year)s,
                %(season)s, %(guinea_season)s, %(is_weekend)s, %(week_of_year)s,
                %(main_condition)s, %(is_severe)s, %(temp_category)s, %(wind_category)s, %(precip_category)s
            )
        """
        
        try:
            self.cursor.execute(insert_query, data)
            self.conn.commit()
            logger.info(f"Inserted ML-enhanced weather data for {data['location']}")
            return True
        except Exception as e:
            self.conn.rollback()
            logger.error(f"Failed to insert data: {str(e)}")
            logger.error(f"Data keys: {data.keys()}")
            return False
    
    def insert_batch_weather_data(self, data_list: List[Dict]) -> int:
        """
        Insert multiple weather records into database
        
        Args:
            data_list: List of weather data dictionaries
        
        Returns:
            Number of records inserted successfully
        """
        success_count = 0
        for data in data_list:
            if self.insert_weather_data(data):
                success_count += 1
        
        logger.info(f"Inserted {success_count}/{len(data_list)} records")
        return success_count
    
    def get_latest_records(self, limit: int = 10) -> List[tuple]:
        """
        Retrieve latest weather records
        
        Args:
            limit: Number of records to retrieve
        
        Returns:
            List of tuples containing weather records
        """
        query = """
            SELECT location, temperature, humidity, observation_time, created_at
            FROM raw.weather_data
            ORDER BY created_at DESC
            LIMIT %s
        """
        
        try:
            self.cursor.execute(query, (limit,))
            records = self.cursor.fetchall()
            return records
        except Exception as e:
            logger.error(f"Failed to fetch records: {str(e)}")
            return []
    
    def get_record_count(self) -> int:
        """
        Get total number of weather records
        
        Returns:
            Total record count
        """
        query = "SELECT COUNT(*) FROM raw.weather_data"
        
        try:
            self.cursor.execute(query)
            count = self.cursor.fetchone()[0]
            return count
        except Exception as e:
            logger.error(f"Failed to get record count: {str(e)}")
            return 0


if __name__ == "__main__":
    # Example usage
    ingestor = WeatherDataIngestor(
        host="localhost",
        port=5432,
        database="weather_db",
        user="airflow",
        password="airflow"
    )
    
    try:
        ingestor.connect()
        
        # Example data
        sample_data = {
            "location": "Test City",
            "country": "Test Country",
            "region": "Test Region",
            "latitude": 0.0,
            "longitude": 0.0,
            "observation_time": datetime.now(),
            "temperature": 25.0,
            "weather_code": 113,
            "weather_icons": ["icon1.png"],
            "weather_descriptions": ["Sunny"],
            "wind_speed": 10.0,
            "wind_degree": 180,
            "wind_dir": "S",
            "pressure": 1013.0,
            "precip": 0.0,
            "humidity": 65,
            "cloudcover": 20,
            "feelslike": 26.0,
            "uv_index": 5,
            "visibility": 10.0,
            "is_day": "yes",
            "ingestion_timestamp": datetime.now()
        }
        
        # Insert data
        ingestor.insert_weather_data(sample_data)
        
        # Get count
        count = ingestor.get_record_count()
        print(f"Total records in database: {count}")
        
        # Get latest records
        records = ingestor.get_latest_records(5)
        print("\nLatest records:")
        for record in records:
            print(record)
    
    finally:
        ingestor.close()
