#!/bin/bash

# Guinea Weather Data Pipeline - Quick Verification Script
echo " Guinea Weather Data Pipeline - Verification"
echo "================================================"
echo ""

# Check if services are running
echo " Service Status:"
echo "-------------------"
docker-compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}"
echo ""

# Wait for services to be healthy
echo "⏳ Waiting for services to be healthy..."
sleep 5

# Check Airflow
echo ""
echo "  Airflow Web UI:"
AIRFLOW_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8080)
if [ "$AIRFLOW_STATUS" = "302" ] || [ "$AIRFLOW_STATUS" = "200" ]; then
    echo "    Airflow is running at http://localhost:8080"
    echo "    Login: admin / admin"
else
    echo "    Airflow may not be ready yet (Status: $AIRFLOW_STATUS)"
fi

# Check MinIO
echo ""
echo " MinIO Object Storage:"
MINIO_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:9001)
if [ "$MINIO_STATUS" = "200" ] || [ "$MINIO_STATUS" = "303" ]; then
    echo "    MinIO Console is running at http://localhost:9001"
    echo "    Login: minioadmin / minioadmin123"
else
    echo "    MinIO may not be ready yet (Status: $MINIO_STATUS)"
fi

# Check JupyterLab
echo ""
echo " JupyterLab:"
JUPYTER_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8888)
if [ "$JUPYTER_STATUS" = "302" ] || [ "$JUPYTER_STATUS" = "200" ]; then
    echo "    JupyterLab is running at http://localhost:8888"
    echo "    Get token from: docker logs weather_jupyterlab 2>&1 | grep 'token='"
else
    echo "    JupyterLab may not be ready yet (Status: $JUPYTER_STATUS)"
fi

# Check PostgreSQL
echo ""
echo " PostgreSQL Database:"
if docker-compose exec -T postgres pg_isready -U airflow > /dev/null 2>&1; then
    echo "    PostgreSQL is running at localhost:5432"
    echo "    Database: weather_db | User: airflow | Password: airflow"
else
    echo "    PostgreSQL may not be ready yet"
fi

echo ""
echo "================================================"
echo " Next Steps:"
echo "================================================"
echo ""
echo "1⃣  Initialize MinIO (First Time Only):"
echo "   - Open Airflow: http://localhost:8080"
echo "   - Login: admin / admin"
echo "   - Find DAG: 'minio_setup'"
echo "   - Click the Play button ▶  to trigger it"
echo ""
echo "2⃣  Verify MinIO Bucket Creation:"
echo "   - Open MinIO Console: http://localhost:9001"
echo "   - Login: minioadmin / minioadmin123"
echo "   - Check for 'weather-data' bucket"
echo ""
echo "3⃣  Start Weather Data Collection:"
echo "   - In Airflow UI, find DAG: 'weather_data_ingestion'"
echo "   - Enable the DAG (toggle switch)"
echo "   - Trigger manually or wait for hourly schedule"
echo ""
echo "4⃣  Monitor Data in MinIO:"
echo "   - Browse to: weather-data bucket"
echo "   - Look for: raw/YYYY/MM/DD/*.json files"
echo ""
echo " Cities being tracked:"
echo "   • Conakry (Capital)"
echo "   • Kindia"
echo "   • Kankan"
echo "   • Nzerekore"
echo "   • Labe"
echo "   • Mamou"
echo "   • Boke"
echo "   • Siguiri"
echo ""
echo " For more details, see MINIO_GUIDE.md"
echo ""
