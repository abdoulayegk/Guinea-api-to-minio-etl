#!/usr/bin/env fish

# Weather Data Project - Quick Start Script for macOS (Fish Shell)

echo "  Weather Data Analytics Project - Setup Script"
echo "=================================================="
echo ""

# Check if Docker is installed
if not command -v docker >/dev/null 2>&1
    echo " Error: Docker is not installed"
    echo "Please install Docker Desktop from: https://www.docker.com/products/docker-desktop/"
    exit 1
end

echo " Docker is installed"

# Check if Docker is running
if not docker info >/dev/null 2>&1
    echo " Error: Docker is not running"
    echo "Please start Docker Desktop and try again"
    exit 1
end

echo " Docker is running"

# Check if .env file exists
if not test -f .env
    echo "  Creating .env file from template..."
    cp .env.example .env
    echo ""
    echo "  IMPORTANT: You need to add your Weatherstack API key!"
    echo "1. Get a free API key from: https://weatherstack.com/"
    echo "2. Edit the .env file and replace 'your_api_key_here' with your actual API key"
    echo ""
    read -P "Press Enter when you've added your API key to .env file..."
end

echo " Environment file exists"

# Create necessary directories
echo " Creating required directories..."
mkdir -p airflow/logs
mkdir -p airflow/plugins
mkdir -p notebooks
mkdir -p dbt_project/target

echo " Directories created"

# Build Docker images
echo ""
echo "🏗  Building Docker images (this may take 5-10 minutes)..."
docker-compose build

if test $status -ne 0
    echo " Error: Failed to build Docker images"
    exit 1
end

echo " Docker images built successfully"

# Start services
echo ""
echo " Starting all services..."
docker-compose up -d

if test $status -ne 0
    echo " Error: Failed to start services"
    exit 1
end

echo " Services started"

# Wait for services to be ready
echo ""
echo "⏳ Waiting for services to initialize (this may take 2-3 minutes)..."
sleep 30

echo ""
echo "Checking service health..."
docker-compose ps

echo ""
echo "=================================================="
echo " Setup Complete!"
echo "=================================================="
echo ""
echo "🌐 Access your services:"
echo ""
echo "   Apache Airflow:  http://localhost:8080"
echo "   Username: admin | Password: admin"
echo ""
echo "   Apache Superset: http://localhost:8088"
echo "   Username: admin | Password: admin"
echo ""
echo "   JupyterLab:      http://localhost:8888"
echo "   (No password required)"
echo ""
echo "   PostgreSQL:      localhost:5432"
echo "   Database: weather_db | User: airflow | Password: airflow"
echo ""
echo "=================================================="
echo ""
echo " Next Steps:"
echo "1. Open Airflow UI and enable the DAGs"
echo "2. Trigger the 'weather_master_pipeline' DAG"
echo "3. Create visualizations in Superset"
echo "4. Explore data in JupyterLab"
echo ""
echo "📖 For detailed instructions, see README.md"
echo ""
echo "  Useful commands:"
echo "   View logs:     docker-compose logs -f"
echo "   Stop services: docker-compose down"
echo "   Restart:       docker-compose restart"
echo ""
