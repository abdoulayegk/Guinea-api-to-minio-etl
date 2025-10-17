"""
Save weather data to Parquet format in MinIO
"""
import os
import json
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
from io import BytesIO
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    from minio import Minio
    from minio.error import S3Error
    import pyarrow as pa
    import pyarrow.parquet as pq
    MINIO_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Required library not available: {e}")
    MINIO_AVAILABLE = False


class ParquetStorage:
    """Class to save weather data as Parquet files in MinIO"""
    
    def __init__(self):
        """Initialize MinIO client"""
        self.minio_client = None
        self.bucket_name = os.getenv('MINIO_BUCKET', 'weather-data')
        
        if MINIO_AVAILABLE:
            self._init_minio()
    
    def _init_minio(self):
        """Initialize MinIO client"""
        try:
            minio_endpoint = os.getenv('MINIO_ENDPOINT', 'minio:9000')
            minio_access_key = os.getenv('MINIO_ACCESS_KEY', 'minioadmin')
            minio_secret_key = os.getenv('MINIO_SECRET_KEY', 'minioadmin123')
            
            self.minio_client = Minio(
                minio_endpoint,
                access_key=minio_access_key,
                secret_key=minio_secret_key,
                secure=False
            )
            logger.info("MinIO client initialized for Parquet storage")
        except Exception as e:
            logger.error(f"Failed to initialize MinIO client: {e}")
            self.minio_client = None
    
    def save_json_to_minio(self, data: Dict, location: str) -> Optional[str]:
        """
        Save raw JSON data to MinIO
        
        Args:
            data: Weather data dictionary
            location: Location name
        
        Returns:
            Object key if successful, None otherwise
        """
        if not self.minio_client:
            logger.warning("MinIO not available, skipping JSON storage")
            return None
        
        try:
            timestamp = datetime.now()
            object_key = f"raw/json/{timestamp.year}/{timestamp.month:02d}/{timestamp.day:02d}/{location}_{timestamp.strftime('%Y%m%d_%H%M%S')}.json"
            
            json_data = json.dumps(data, indent=2)
            json_bytes = json_data.encode('utf-8')
            data_stream = BytesIO(json_bytes)
            
            self.minio_client.put_object(
                self.bucket_name,
                object_key,
                data_stream,
                length=len(json_bytes),
                content_type='application/json'
            )
            
            logger.info(f"Saved JSON to MinIO: {object_key}")
            return object_key
            
        except Exception as e:
            logger.error(f"Error saving JSON to MinIO: {e}")
            return None
    
    def save_parquet_to_minio(self, data_list: List[Dict]) -> Optional[str]:
        """
        Save weather data as Parquet file to MinIO
        
        Args:
            data_list: List of weather data dictionaries
        
        Returns:
            Object key if successful, None otherwise
        """
        if not self.minio_client:
            logger.warning("MinIO not available, skipping Parquet storage")
            return None
        
        if not data_list:
            logger.warning("No data to save to Parquet")
            return None
        
        try:
            # Convert to DataFrame
            df = pd.DataFrame(data_list)
            
            # Add metadata columns
            df['ingestion_timestamp'] = datetime.now()
            df['data_source'] = 'weatherstack_api'
            
            # Generate object key with date partitioning
            timestamp = datetime.now()
            object_key = f"processed/parquet/year={timestamp.year}/month={timestamp.month:02d}/day={timestamp.day:02d}/weather_{timestamp.strftime('%Y%m%d_%H%M%S')}.parquet"
            
            # Convert DataFrame to Parquet in memory
            parquet_buffer = BytesIO()
            df.to_parquet(
                parquet_buffer,
                engine='pyarrow',
                compression='snappy',
                index=False
            )
            
            # Get the bytes
            parquet_bytes = parquet_buffer.getvalue()
            parquet_buffer.seek(0)
            
            # Upload to MinIO
            self.minio_client.put_object(
                self.bucket_name,
                object_key,
                BytesIO(parquet_bytes),
                length=len(parquet_bytes),
                content_type='application/octet-stream'
            )
            
            logger.info(f"Saved Parquet to MinIO: {object_key} ({len(data_list)} records)")
            return object_key
            
        except Exception as e:
            logger.error(f"Error saving Parquet to MinIO: {e}")
            return None
    
    def save_batch(self, data_list: List[Dict]) -> Dict[str, Optional[str]]:
        """
        Save batch of weather data as both JSON and Parquet
        
        Args:
            data_list: List of weather data dictionaries
        
        Returns:
            Dictionary with JSON and Parquet object keys
        """
        results = {
            'json_files': [],
            'parquet_file': None
        }
        
        # Save individual JSON files for each location
        for data in data_list:
            location = data.get('location', 'unknown')
            json_key = self.save_json_to_minio(data, location)
            if json_key:
                results['json_files'].append(json_key)
        
        # Save all data as single Parquet file
        parquet_key = self.save_parquet_to_minio(data_list)
        results['parquet_file'] = parquet_key
        
        return results


def save_weather_data(weather_data: List[Dict]) -> Dict[str, any]:
    """
    Save weather data to MinIO in both JSON and Parquet formats
    
    Args:
        weather_data: List of weather data dictionaries
    
    Returns:
        Dictionary with storage results
    """
    storage = ParquetStorage()
    results = storage.save_batch(weather_data)
    
    logger.info(f"Storage complete - JSON files: {len(results['json_files'])}, Parquet: {results['parquet_file']}")
    
    return results


if __name__ == "__main__":
    # Test with sample data
    sample_data = [
        {
            'location': 'Conakry',
            'temperature': 28,
            'weather_descriptions': 'Partly cloudy',
            'observation_time': '2024-01-01 12:00:00'
        }
    ]
    
    results = save_weather_data(sample_data)
    print(f"Results: {results}")
