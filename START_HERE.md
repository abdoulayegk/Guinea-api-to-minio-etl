# START HERE - Weather Data Analytics Platform

Welcome! This is your **complete, production-ready weather data engineering platform**.

## 3-Step Quick Start

### Step 1: Get Your API Key (2 minutes)

1. Go to https://weatherstack.com/
2. Sign up for free (get 250-1000 API calls/month)
3. Copy your API access key

### Step 2: Run Setup (3 minutes)

```bash
# Navigate to project
cd /Users/balde/Desktop/Guinea/weatherData

# Run setup (Fish shell)
./setup.fish

# OR for Bash/Zsh users
./setup.sh
```

The setup script will:

- Check Docker installation
- Build all containers (5-10 minutes)
- Start all services
- Initialize databases

### Step 3: Add Your API Key (1 minute)

```bash
# Edit environment file
nano .env

# Replace this line:
WEATHERSTACK_API_KEY=your_api_key_here
# With your actual key:
WEATHERSTACK_API_KEY=abc123yourkeyhere

# Save and exit (Ctrl+X, then Y, then Enter)
```

## You're Done! Access Your Services

| Service             | URL                   | Login         |
| ------------------- | --------------------- | ------------- |
| **Apache Airflow**  | http://localhost:8080 | admin / admin |
| **Apache Superset** | http://localhost:8088 | admin / admin |
| **JupyterLab**      | http://localhost:8888 | (no password) |

## What to Do First

### Option A: Run Your First Pipeline (Recommended)

1. Open Airflow: http://localhost:8080
2. Login with `admin` / `admin`
3. Find the `weather_master_pipeline` DAG
4. Click the toggle to enable it
5. Click the > (play) button to trigger
6. Watch it run in the Graph view
7. Wait 5-10 minutes for completion

### Option B: Explore Sample Data

1. Open JupyterLab: http://localhost:8888
2. Open `work/weather_analysis.ipynb`
3. Run cells step-by-step (Shift+Enter)
4. See visualizations and analysis

### Option C: Build a Dashboard

1. Open Superset: http://localhost:8088
2. Follow the quick guide in [QUICKSTART.md](QUICKSTART.md)
3. Create your first visualization

## Documentation Guide

**New to data engineering?**
→ Read [QUICKSTART.md](QUICKSTART.md) - Beginner-friendly guide

**Want to understand the system?**
→ Read [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - High-level overview

**Need detailed technical info?**
→ Read [README.md](README.md) - Complete documentation

**Want to see the architecture?**
→ Read [ARCHITECTURE.md](ARCHITECTURE.md) - System design

**Need a checklist?**
→ Read [CHECKLIST.md](CHECKLIST.md) - Step-by-step verification

**Looking for something specific?**
→ Read [INDEX.md](INDEX.md) - Documentation index

## Quick Commands

```bash
make help           # Show all available commands
make status         # Check if services are running
make logs           # View all logs
make test           # Run health checks
make down           # Stop everything
make up             # Start everything
```

## What You Have

This is a **complete data platform** with:

**Data Collection**

- Automated hourly weather data fetching
- Support for multiple cities worldwide
- Data validation and quality checks

  **Data Storage**

- PostgreSQL database with proper schemas
- Automatic initialization and migrations
- Backup and restore capabilities

  **Data Transformation**

- dbt for SQL-based transformations
- Staging and analytics layers
- Pre-built analytical models

  **Orchestration**

- Apache Airflow for workflow management
- Scheduled and dependency-managed pipelines
- Monitoring and alerting

  **Visualization**

- Apache Superset for dashboards
- JupyterLab for ad-hoc analysis
- Interactive charts and graphs

  **Documentation**

- Complete technical documentation
- Architecture diagrams
- Troubleshooting guides

## Default Data Collection

By default, the system tracks weather for:

- **Guinea Cities**: Conakry, Kindia, Kankan, Nzerekore, Labe
- **International**: Paris, New York, London, Tokyo, Sydney

You can easily add more cities (see [README.md](README.md) → Customization)

## Default Schedules

- **Weather Data Ingestion**: Every hour
- **Data Transformations**: Every 6 hours
- **Master Pipeline**: Every 6 hours

## Troubleshooting

**Services won't start?**

```bash
# Check Docker is running
docker info

# Try rebuilding
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

**Can't access web interfaces?**

```bash
# Check services are running
make status

# Wait a bit longer (can take 5-10 minutes)
docker-compose logs -f airflow-webserver
```

**Need help?**

- Check logs: `make logs`
- See [README.md](README.md) → Troubleshooting
- Review [CHECKLIST.md](CHECKLIST.md) for missed steps

## Learning Path

### Week 1: Basics

- Day 1: Setup and run first pipeline
- Day 2: Explore JupyterLab
- Day 3: Create Superset dashboard
- Day 4: Understand Airflow DAGs
- Day 5: Review dbt models

### Week 2: Customization

- Add more cities
- Modify schedules
- Create custom dbt models
- Build custom dashboards
- Write custom analysis

### Week 3+: Advanced

- Add data quality tests
- Implement alerting
- Create ML models
- Optimize performance
- Add more data sources

## Pro Tips

1. **Start Simple**: Run the default pipeline first
2. **Explore Gradually**: Try each tool one at a time
3. **Check Logs**: When in doubt, check the logs
4. **Use Make**: The Makefile has shortcuts for everything
5. **Read Docs**: Documentation is comprehensive and searchable

## Ready to Begin?

### If you haven't run setup yet:

```bash
./setup.fish
# or
./setup.sh
```

### If setup is complete:

```bash
# Check everything is running
make status

# Open Airflow and trigger your first pipeline
open http://localhost:8080
```

## 📞 Need More Help?

1. **Quick answers**: [QUICKSTART.md](QUICKSTART.md)
2. **Step-by-step**: [CHECKLIST.md](CHECKLIST.md)
3. **Technical details**: [README.md](README.md)
4. **Find topics**: [INDEX.md](INDEX.md)

---

## 🎊 What Makes This Special?

This isn't just a tutorial - it's a **complete, production-ready system** that includes:

- **Real APIs**: Actual weather data from Weatherstack
- **Industry Tools**: Airflow, dbt, Superset - used by companies worldwide
- **Best Practices**: Proper schemas, testing, documentation
- **Docker Setup**: Isolated, reproducible, portable
- **Complete Pipeline**: From data collection to visualization
- **Extensible**: Easy to add features and customize

**You have everything you need to start your data engineering journey! **

---

**Let's get started! → Run `./setup.fish` or `./setup.sh` now! →**
