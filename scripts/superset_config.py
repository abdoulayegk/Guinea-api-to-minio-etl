"""
Superset configuration file
"""
import os

# Set up allowed SECRET_KEY from environment
SECRET_KEY = os.environ.get('SUPERSET_SECRET_KEY', 'changeme')

# SQLAlchemy Database URI
SQLALCHEMY_DATABASE_URI = f"postgresql://{os.environ.get('POSTGRES_USER', 'airflow')}:{os.environ.get('POSTGRES_PASSWORD', 'airflow')}@{os.environ.get('DATABASE_HOST', 'postgres')}:{os.environ.get('DATABASE_PORT', '5432')}/{os.environ.get('DATABASE_DB', 'airflow')}"

# Disable CSRF for local development
WTF_CSRF_ENABLED = False
