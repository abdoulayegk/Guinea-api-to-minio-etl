"""
MinIO Initialization Script
Creates buckets and sets up access policies for weather data storage
"""

import os
import sys
from minio import Minio
from minio.error import S3Error
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def initialize_minio():
    """Initialize MinIO with required buckets and policies"""
    
    # Get MinIO configuration from environment
    minio_endpoint = os.getenv('MINIO_ENDPOINT', 'minio:9000')
    minio_access_key = os.getenv('MINIO_ACCESS_KEY', 'minioadmin')
    minio_secret_key = os.getenv('MINIO_SECRET_KEY', 'minioadmin123')
    bucket_name = os.getenv('MINIO_BUCKET', 'weather-data')
    
    logger.info(f"Connecting to MinIO at {minio_endpoint}")
    
    try:
        # Initialize MinIO client
        client = Minio(
            minio_endpoint,
            access_key=minio_access_key,
            secret_key=minio_secret_key,
            secure=False  # Set to True if using HTTPS
        )
        
        # Check if bucket exists, create if it doesn't
        if not client.bucket_exists(bucket_name):
            logger.info(f"Creating bucket: {bucket_name}")
            client.make_bucket(bucket_name)
            logger.info(f"Bucket '{bucket_name}' created successfully")
        else:
            logger.info(f"Bucket '{bucket_name}' already exists")
        
        # Set bucket policy to allow read access (optional)
        # Uncomment if you want public read access
        # policy = {
        #     "Version": "2012-10-17",
        #     "Statement": [
        #         {
        #             "Effect": "Allow",
        #             "Principal": {"AWS": "*"},
        #             "Action": ["s3:GetObject"],
        #             "Resource": [f"arn:aws:s3:::{bucket_name}/*"]
        #         }
        #     ]
        # }
        # client.set_bucket_policy(bucket_name, json.dumps(policy))
        
        logger.info("MinIO initialization completed successfully")
        return True
        
    except S3Error as e:
        logger.error(f"S3 Error occurred: {e}")
        return False
    except Exception as e:
        logger.error(f"Error initializing MinIO: {e}")
        return False


if __name__ == "__main__":
    success = initialize_minio()
    sys.exit(0 if success else 1)
