#  Schedule Configuration Guide

## Current Configuration

**Schedule**: Every 6 hours  
**Cron Expression**: `'0 */6 * * *'`  
**Runs at**: 00:00, 06:00, 12:00, 18:00 UTC  
**API Calls**: 8 cities × 4 runs/day = 32 calls/day = **960 calls/month**

---

##  Recommended Schedules Based on Your Plan

### Option 1: Daily Runs (FREE TIER - RECOMMENDED) 

**Best for**: Free tier (100 calls/month limit)

```python
schedule_interval='0 12 * * *'  # Daily at noon UTC
```

- **Runs**: Once per day at 12:00 UTC
- **API Calls**: 8 calls/day = **240 calls/month**
- **Status**:  Still exceeds free tier (100/month)

### Option 2: Every 3 Days (FREE TIER SAFE) 

**Best for**: Free tier with safety margin

```python
schedule_interval='0 12 */3 * *'  # Every 3 days at noon
```

- **Runs**: ~10 runs per month
- **API Calls**: **80 calls/month**
- **Status**:  Within free tier limit!

### Option 3: Weekly Runs (FREE TIER VERY SAFE) 

**Best for**: Free tier with lots of headroom

```python
schedule_interval='0 12 * * 0'  # Every Sunday at noon UTC
```

- **Runs**: 4-5 runs per month
- **API Calls**: **32-40 calls/month**
- **Status**:  Well within free tier!

### Option 4: Twice Daily (PAID TIER)

**Best for**: Professional or higher plans

```python
schedule_interval='0 */12 * * *'  # Every 12 hours
```

- **Runs**: 2 runs per day (00:00, 12:00 UTC)
- **API Calls**: 16 calls/day = **480 calls/month**
- **Status**: Requires paid plan

### Option 5: Every 6 Hours (CURRENT - PAID TIER)

**Best for**: Professional or higher plans with real-time needs

```python
schedule_interval='0 */6 * * *'  # Every 6 hours
```

- **Runs**: 4 runs per day (00:00, 06:00, 12:00, 18:00 UTC)
- **API Calls**: 32 calls/day = **960 calls/month**
- **Status**: Requires paid plan

### Option 6: Hourly (ENTERPRISE)

**Best for**: Enterprise plans or critical applications

```python
schedule_interval='@hourly'  # Every hour
```

- **Runs**: 24 runs per day
- **API Calls**: 192 calls/day = **5,760 calls/month**
- **Status**: Requires enterprise plan

---

##  How to Change the Schedule

### Step 1: Edit the DAG File

```bash
# Open the file in your editor
code /Users/balde/Desktop/Guinea/weatherData/airflow/dags/weather_ingestion_dag.py
```

### Step 2: Find the Schedule Line

Look for this section (around line 135):

```python
dag = DAG(
    'weather_data_ingestion',
    default_args=default_args,
    description='Fetch and ingest weather data from Weatherstack API',
    schedule_interval='0 */6 * * *',  # <-- THIS LINE
    catchup=False,
    tags=['weather', 'ingestion', 'api'],
)
```

### Step 3: Replace with Your Chosen Schedule

Example - Change to weekly:

```python
    schedule_interval='0 12 * * 0',  # Every Sunday at noon UTC
```

### Step 4: Restart Airflow Scheduler

```bash
cd /Users/balde/Desktop/Guinea/weatherData
docker-compose restart airflow-scheduler
```

### Step 5: Verify in Airflow UI

1. Open http://localhost:8080
2. Click on `weather_data_ingestion` DAG
3. Check the "Schedule" field to confirm the change

---

##  API Usage Comparison

| Schedule         | Runs/Day | Calls/Day | Calls/Month | Free Tier?  |
| ---------------- | -------- | --------- | ----------- | ----------- |
| **Weekly**       | 0.14     | 1.1       | 32-40       |  Safe   |
| **Every 3 Days** | 0.33     | 2.6       | 80          |  Safe     |
| **Daily**        | 1        | 8         | 240         |  Over     |
| **Twice Daily**  | 2        | 16        | 480         |  Over     |
| **Every 6h**   | 4        | 32        | 960         |  Over     |
| **Hourly**       | 24       | 192       | 5,760       |  Way Over |

---

##  Understanding Cron Expressions

```
┌───────────── minute (0 - 59)
│ ┌───────────── hour (0 - 23)
│ │ ┌───────────── day of month (1 - 31)
│ │ │ ┌───────────── month (1 - 12)
│ │ │ │ ┌───────────── day of week (0 - 6) (Sunday=0)
│ │ │ │ │
│ │ │ │ │
* * * * *
```

### Common Examples:

- `'0 12 * * *'` - Daily at noon UTC
- `'0 */6 * * *'` - Every 6 hours starting at midnight
- `'0 0,12 * * *'` - Twice a day (midnight and noon)
- `'0 12 * * 0'` - Every Sunday at noon
- `'0 12 * * 1'` - Every Monday at noon
- `'0 12 1 * *'` - First day of every month at noon
- `'0 12 */3 * *'` - Every 3 days at noon
- `'0 9 * * 1-5'` - Weekdays at 9 AM
- `'@hourly'` - Every hour
- `'@daily'` - Every day at midnight
- `'@weekly'` - Every Sunday at midnight

---

##  My Recommendation

### If You Have FREE TIER:

**Use Weekly Schedule** (`'0 12 * * 0'`)

```python
schedule_interval='0 12 * * 0',  # Every Sunday at noon UTC
```

**Why?**

- Only ~32-40 API calls/month
- Well within 100 calls/month limit
- Still provides weekly weather trends
- Plenty of headroom for testing

### If You Have PAID PLAN:

**Use Current Schedule** (`'0 */6 * * *'`)

```python
schedule_interval='0 */6 * * *',  # Every 6 hours
```

**Why?**

- Good balance between frequency and cost
- Captures weather 4 times per day
- Shows daily patterns (morning, noon, evening, night)
- 960 calls/month fits most paid plans

---

##  Check Your Current API Usage

### Weatherstack Dashboard:

1. Go to https://weatherstack.com/
2. Login to your account
3. Click "Dashboard"
4. Check "API Usage This Month"

---

## 📞 Need Help?

**To change schedule:**

1. Edit `airflow/dags/weather_ingestion_dag.py`
2. Change the `schedule_interval` line
3. Run: `docker-compose restart airflow-scheduler`
4. Verify in Airflow UI

**Current file location:**

```
/Users/balde/Desktop/Guinea/weatherData/airflow/dags/weather_ingestion_dag.py
```

---

**Last Updated**: After changing to 6-hour schedule (960 calls/month)
