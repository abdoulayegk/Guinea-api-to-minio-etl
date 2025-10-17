#  FREE TIER CONFIGURATION - COMPLETE

##  Your Pipeline is Optimized for FREE TIER!

###  Current Schedule

**Frequency**: Every 3 days at noon UTC   
**Cron Expression**: `'0 12 */3 * *'`  
**Runs on**: Day 1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31 of each month  
**API Calls**: **~80 per month** 

###  Cost Analysis

| Item            | Value                          |
| --------------- | ------------------------------ |
| Free Tier Limit | 100 calls/month                |
| Your Usage      | ~80 calls/month                |
| Safety Margin   | 20 calls remaining             |
| Cost            | **$0/month**                   |
| Status          |  **SAFE - Within Free Tier** |

---

##  Example Schedule (Next Runs)

Your pipeline will run on these days each month at **12:00 PM UTC**:

- Day **1** (1st of month)
- Day **4**
- Day **7**
- Day **10**
- Day **13**
- Day **16**
- Day **19**
- Day **22**
- Day **25**
- Day **28**
- Day **31** (if month has 31 days)

**Example for October 2025:**

- Oct 1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31 at 12:00 UTC

**Total**: 10-11 runs/month × 8 cities = **80-88 API calls/month**

---

##  Cities Tracked (8 Cities in Guinea)

1. **Conakry** - Capital (coastal, largest city)
2. **Kindia** - Kindia Region
3. **Kankan** - Kankan Region (interior)
4. **Nzerekore** - Forest region
5. **Labe** - Highland region
6. **Mamou** - Mamou Region
7. **Boke** - Bauxite mining region
8. **Siguiri** - Gold mining city

**Total API calls per run**: 8 (one per city)

---

##  Getting Started

### 1. Start All Services

```bash
cd /Users/balde/Desktop/Guinea/weatherData
docker-compose up -d
```

### 2. Wait for Services (2-3 minutes)

```bash
# Check status
docker-compose ps

# All services should show "healthy" or "Up"
```

### 3. Initialize MinIO (First Time Only)

```bash
# Open Airflow
open http://localhost:8080

# Login: admin / admin
# Find DAG: "minio_setup"
# Click the Play button ▶ to trigger it
```

### 4. Enable Data Collection

```bash
# In Airflow UI:
# Find DAG: "weather_data_ingestion"
# Toggle the switch to ENABLE (turn it on)

# Optional: Click Play to run immediately
# Otherwise, it will run on the schedule (every 3 days)
```

### 5. Verify It's Working

```bash
# Check MinIO Console
open http://localhost:9001
# Login: minioadmin / minioadmin123
# Look for "weather-data" bucket with raw JSON files

# Check PostgreSQL
docker-compose exec postgres psql -U airflow -d weather_db -c \
  "SELECT location, temperature, observation_time FROM raw.weather_data ORDER BY observation_time DESC LIMIT 8;"
```

---

##  Access Information

| Service        | URL                   | Username   | Password      | Purpose                   |
| -------------- | --------------------- | ---------- | ------------- | ------------------------- |
| **Airflow**    | http://localhost:8080 | admin      | admin         | Workflow orchestration    |
| **MinIO**      | http://localhost:9001 | minioadmin | minioadmin123 | Object storage (raw JSON) |
| **JupyterLab** | http://localhost:8888 | -          | See below\*   | Data analysis             |
| **PostgreSQL** | localhost:5432        | airflow    | airflow       | Database                  |

\*JupyterLab token:

```bash
docker logs weather_jupyterlab 2>&1 | grep 'token=' | tail -1
```

---

##  Data You'll Collect

### Every 3 Days You Get:

**For each of 8 cities:**

- Temperature (°C)
- Weather description (e.g., "Partly cloudy")
- Humidity (%)
- Wind speed & direction
- Atmospheric pressure
- UV index
- Visibility
- Cloud cover
- Feels-like temperature
- Timestamp

**Storage:**

-  Raw JSON in MinIO (original API response)
-  Structured data in PostgreSQL (transformed)

---

##  Why Every 3 Days?

### Perfect Balance:

-  Stays within free tier (80 calls vs 100 limit)
-  Captures seasonal trends
-  Enough data for monthly analysis
-  20 calls remaining for testing/manual runs

### Alternatives (Still Free):

**Weekly** (more conservative):

- `'0 12 * * 0'` = Every Sunday
- ~32 calls/month
- More safety margin

**Daily** (uses full quota):

- `'0 12 * * *'` = Every day
- ~240 calls/month
-  Exceeds free tier

---

##  Common Tasks

### Check Current Status

```bash
# All services
docker-compose ps

# Airflow logs
docker-compose logs -f airflow-scheduler

# Recent DAG runs
# Go to Airflow UI → DAGs → weather_data_ingestion → Tree/Graph view
```

### Manual Trigger (Doesn't Count Toward Schedule)

```bash
# In Airflow UI:
# Click on "weather_data_ingestion" DAG
# Click "Play" button (▶) on the right
# Watch the progress in real-time
```

### View Collected Data

**In MinIO Console:**

1. Open http://localhost:9001
2. Click "weather-data" bucket
3. Browse: raw → YYYY → MM → DD
4. Download JSON files to view

**In PostgreSQL:**

```bash
# Enter database
docker-compose exec postgres psql -U airflow -d weather_db

# View all data
SELECT * FROM raw.weather_data ORDER BY observation_time DESC;

# Count records
SELECT COUNT(*) FROM raw.weather_data;

# Average temperature by city
SELECT location, AVG(temperature) as avg_temp
FROM raw.weather_data
GROUP BY location
ORDER BY avg_temp DESC;
```

**In JupyterLab:**

1. Get token: `docker logs weather_jupyterlab 2>&1 | grep 'token='`
2. Open http://localhost:8888
3. Create new notebook
4. Use Python to analyze data

---

##  Troubleshooting

### Pipeline Not Running?

**Check if DAG is enabled:**

```bash
# In Airflow UI, make sure the toggle next to
# "weather_data_ingestion" is ON (blue/green)
```

**Check scheduler logs:**

```bash
docker-compose logs airflow-scheduler | tail -50
```

**Restart scheduler:**

```bash
docker-compose restart airflow-scheduler
```

### No Data in MinIO?

**Check if bucket exists:**

- Open http://localhost:9001
- Look for "weather-data" bucket
- If missing, run "minio_setup" DAG

**Check worker logs:**

```bash
docker-compose logs airflow-worker | grep -i minio
```

### Database Connection Errors?

**Check if database exists:**

```bash
docker-compose exec postgres psql -U airflow -l
```

**Recreate database:**

```bash
docker-compose restart postgres
# Wait 30 seconds
docker-compose exec postgres psql -U airflow -c "CREATE DATABASE weather_db;"
```

### Services Not Starting?

**Check Docker resources:**

- Docker Desktop → Settings → Resources
- Recommended: 4GB RAM, 2 CPUs minimum

**Clean restart:**

```bash
# Stop everything
docker-compose down

# Start fresh
docker-compose up -d

# Check logs
docker-compose logs -f
```

---

##  Documentation

| File                                | What's Inside                  |
| ----------------------------------- | ------------------------------ |
| **FREE_TIER_CONFIG.md** (this file) | Free tier setup guide          |
| **SCHEDULE_GUIDE.md**               | All schedule options explained |
| **CHANGES.md**                      | Summary of modifications       |
| **MINIO_GUIDE.md**                  | MinIO usage guide              |
| **START_HERE.md**                   | Original setup guide           |
| **QUICKSTART.md**                   | Quick start guide              |
| **README.md**                       | Project overview               |

---

##  Pro Tips

1. **Monitor API Usage**:

   - Login to weatherstack.com
   - Check dashboard for current usage

2. **First Run**:

   - Trigger manually to test everything
   - Watch logs to ensure it completes successfully

3. **Backup Raw Data**:

   - MinIO stores original API responses
   - These are your backup if database issues occur

4. **Analyze Trends**:

   - After 1 month: 10 data points per city
   - After 3 months: 30 data points per city
   - Perfect for seasonal analysis!

5. **Save Costs**:
   - Current config costs $0/month
   - No need to upgrade unless you need more frequent data

---

##  What's Next?

### After Your First Run:

1. **Explore JupyterLab**:

   - Connect to PostgreSQL
   - Load data with pandas
   - Create visualizations

2. **Use dbt for Transformations**:

   - Daily summaries
   - City comparisons
   - Temperature trends

3. **Build Dashboards**:

   - Use Superset for interactive charts
   - Share insights with others

4. **Advanced Analytics**:
   - Predict weather patterns
   - Compare cities
   - Track climate changes

---

##  You're Ready!

Your weather data pipeline is now:

-  **Free** - $0/month (within free tier)
-  **Automated** - Runs every 3 days
-  **Scalable** - Can upgrade schedule anytime
-  **Complete** - Data lake + database + analytics
-  **Guinea-focused** - 8 cities across the country

**Just run `docker-compose up -d` and you're collecting weather data!**

---

**Questions?** Check the other documentation files or review the logs.

**Happy data collecting!   **
