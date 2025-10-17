# System Architecture

## High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "External"
        API[Weatherstack API<br/>weatherstack.com]
    end

    subgraph "Data Ingestion Layer"
        FETCH[Python Script<br/>fetch_weather_data.py]
        INGEST[PostgreSQL Ingestor<br/>ingest_to_postgres.py]
    end

    subgraph "Storage Layer"
        PG[(PostgreSQL Database)]
        RAW[raw.weather_data<br/>Raw data table]
        ANALYTICS[analytics schema<br/>Transformed tables]
    end

    subgraph "Transformation Layer"
        DBT[dbt Core]
        STAGING[Staging Models]
        MARTS[Marts Models]
    end

    subgraph "Orchestration Layer"
        AF[Apache Airflow]
        DAG1[weather_data_ingestion]
        DAG2[dbt_weather_transformation]
        DAG3[weather_master_pipeline]
    end

    subgraph "Visualization Layer"
        SUPERSET[Apache Superset<br/>Dashboards]
        JUPYTER[JupyterLab<br/>Analysis]
    end

    API -->|Hourly API Calls| FETCH
    FETCH -->|Transform & Validate| INGEST
    INGEST -->|INSERT| RAW
    RAW -->|Source| DBT
    DBT --> STAGING
    STAGING --> MARTS
    MARTS --> ANALYTICS
    ANALYTICS -->|Query| SUPERSET
    ANALYTICS -->|Query| JUPYTER

    AF -->|Schedule & Monitor| DAG1
    AF -->|Schedule & Monitor| DAG2
    AF -->|Orchestrate| DAG3
    DAG1 -->|Execute| FETCH
    DAG2 -->|Execute| DBT
    DAG3 -->|Trigger| DAG1
    DAG3 -->|Trigger| DAG2

    style API fill:#ff9999
    style PG fill:#99ccff
    style AF fill:#99ff99
    style SUPERSET fill:#ffcc99
    style JUPYTER fill:#ff99ff
```

## Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Airflow
    participant Python
    participant WeatherstackAPI
    participant PostgreSQL
    participant dbt
    participant Superset

    User->>Airflow: Trigger Master Pipeline
    Airflow->>Airflow: Start weather_data_ingestion DAG

    loop Every City
        Airflow->>Python: Execute fetch_weather_data
        Python->>WeatherstackAPI: GET /current?query=City
        WeatherstackAPI-->>Python: JSON Response
        Python->>Python: Transform Data
        Python->>PostgreSQL: INSERT INTO raw.weather_data
    end

    Airflow->>Airflow: Run Data Quality Checks

    Airflow->>Airflow: Start dbt_transformation DAG
    Airflow->>dbt: dbt run

    dbt->>PostgreSQL: Read raw.weather_data
    dbt->>dbt: Transform with SQL
    dbt->>PostgreSQL: CREATE analytics tables

    Airflow->>dbt: dbt test
    dbt->>PostgreSQL: Run data quality tests

    User->>Superset: Open Dashboard
    Superset->>PostgreSQL: SELECT * FROM analytics.weather_daily_summary
    PostgreSQL-->>Superset: Results
    Superset-->>User: Display Charts
```

## Docker Container Architecture

```mermaid
graph LR
    subgraph "Docker Network: weather_network"
        subgraph "Data Tier"
            POSTGRES[postgres<br/>PostgreSQL 15<br/>Port: 5432]
            REDIS[redis<br/>Redis 7.2<br/>Port: 6379]
        end

        subgraph "Airflow Tier"
            AF_WEB[airflow-webserver<br/>Port: 8080]
            AF_SCHED[airflow-scheduler]
            AF_WORK[airflow-worker]
            AF_INIT[airflow-init<br/>One-time setup]
        end

        subgraph "Transformation Tier"
            DBT_CONT[dbt<br/>dbt-core + dbt-postgres]
        end

        subgraph "Analytics Tier"
            JUPYTER_CONT[jupyterlab<br/>Port: 8888]
            SUPERSET_CONT[superset<br/>Port: 8088]
        end

        AF_WEB --> POSTGRES
        AF_WEB --> REDIS
        AF_SCHED --> POSTGRES
        AF_SCHED --> REDIS
        AF_WORK --> POSTGRES
        AF_WORK --> REDIS
        AF_INIT --> POSTGRES

        DBT_CONT --> POSTGRES

        JUPYTER_CONT --> POSTGRES
        SUPERSET_CONT --> POSTGRES
    end

    USER[User<br/>macOS]
    USER -->|:8080| AF_WEB
    USER -->|:8088| SUPERSET_CONT
    USER -->|:8888| JUPYTER_CONT
    USER -->|:5432| POSTGRES

    style POSTGRES fill:#336699
    style REDIS fill:#dc382d
    style AF_WEB fill:#017cee
    style DBT_CONT fill:#ff694b
    style SUPERSET_CONT fill:#20a7c9
    style JUPYTER_CONT fill:#f37726
```

## DAG Dependency Graph

```mermaid
graph TD
    START[Pipeline Start]

    subgraph "weather_data_ingestion DAG"
        FETCH[fetch_weather_data<br/>API Calls]
        INGEST[ingest_to_postgres<br/>Database Insert]
        QUALITY[check_data_quality<br/>Validation]
    end

    WAIT1[Wait for Ingestion]

    subgraph "dbt_weather_transformation DAG"
        CHECK[check_source_data]
        DEPS[dbt_deps]
        SEED[dbt_seed]
        RUN[dbt_run<br/>Transform Models]
        TEST[dbt_test<br/>Run Tests]
        DOCS[dbt_docs_generate]
    end

    WAIT2[Wait for Transformation]
    END[Pipeline Complete]

    START --> FETCH
    FETCH --> INGEST
    INGEST --> QUALITY
    QUALITY --> WAIT1

    WAIT1 --> CHECK
    CHECK --> DEPS
    DEPS --> SEED
    SEED --> RUN
    RUN --> TEST
    TEST --> DOCS
    DOCS --> WAIT2

    WAIT2 --> END

    style START fill:#90EE90
    style END fill:#90EE90
    style FETCH fill:#FFB6C1
    style RUN fill:#FFD700
    style TEST fill:#87CEEB
```

## dbt Model Lineage

```mermaid
graph LR
    subgraph "Source"
        RAW[(raw.weather_data)]
    end

    subgraph "Staging"
        STG[stg_weather_data<br/>View<br/>Cleaned & Standardized]
    end

    subgraph "Marts"
        DAILY[weather_daily_summary<br/>Table<br/>Daily Aggregates]
        HOURLY[weather_hourly_summary<br/>Table<br/>Hourly Aggregates]
        LOCATION[weather_location_summary<br/>Table<br/>Location Stats]
        TRENDS[weather_trends<br/>Table<br/>Moving Averages]
    end

    RAW --> STG
    STG --> DAILY
    STG --> HOURLY
    STG --> LOCATION
    DAILY --> TRENDS

    style RAW fill:#ff9999
    style STG fill:#99ccff
    style DAILY fill:#99ff99
    style HOURLY fill:#99ff99
    style LOCATION fill:#99ff99
    style TRENDS fill:#ffcc99
```

## Component Interaction Matrix

| Component                    | Reads From            | Writes To                          | Depends On        |
| ---------------------------- | --------------------- | ---------------------------------- | ----------------- |
| **fetch_weather_data.py**    | Weatherstack API      | -                                  | API Key           |
| **ingest_to_postgres.py**    | Python script         | raw.weather_data                   | PostgreSQL        |
| **stg_weather_data**         | raw.weather_data      | staging view                       | dbt               |
| **weather_daily_summary**    | stg_weather_data      | analytics.weather_daily_summary    | dbt               |
| **weather_hourly_summary**   | stg_weather_data      | analytics.weather_hourly_summary   | dbt               |
| **weather_location_summary** | stg_weather_data      | analytics.weather_location_summary | dbt               |
| **weather_trends**           | weather_daily_summary | analytics.weather_trends           | dbt               |
| **Airflow DAGs**             | -                     | Task states                        | Redis, PostgreSQL |
| **Superset**                 | analytics.\*          | Dashboards                         | PostgreSQL        |
| **JupyterLab**               | analytics.\*          | Notebooks                          | PostgreSQL        |

## Technology Stack

```
┌─────────────────────────────────────────┐
│         Presentation Layer               │
│  - Apache Superset (Dashboards)         │
│  - JupyterLab (Analysis)                │
└─────────────────────────────────────────┘
                    │
┌─────────────────────────────────────────┐
│         Orchestration Layer              │
│  - Apache Airflow 2.8.0                 │
│  - Celery Executor                      │
│  - Redis Queue                          │
└─────────────────────────────────────────┘
                    │
┌─────────────────────────────────────────┐
│         Transformation Layer             │
│  - dbt Core 1.7.4                       │
│  - dbt-postgres 1.7.4                   │
└─────────────────────────────────────────┘
                    │
┌─────────────────────────────────────────┐
│         Storage Layer                    │
│  - PostgreSQL 15                        │
│  - Schemas: raw, analytics              │
└─────────────────────────────────────────┘
                    │
┌─────────────────────────────────────────┐
│         Data Sources                     │
│  - Weatherstack REST API                │
│  - Python 3.11 with requests            │
└─────────────────────────────────────────┘
```

## Deployment Architecture

```
┌────────────────────────────────────────────┐
│              macOS Host                     │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │      Docker Desktop                   │  │
│  │                                       │  │
│  │  ┌────────────────────────────────┐  │  │
│  │  │   Docker Compose               │  │  │
│  │  │                                │  │  │
│  │  │  - postgres (persistent)       │  │  │
│  │  │  - redis (ephemeral)           │  │  │
│  │  │  - airflow-webserver           │  │  │
│  │  │  - airflow-scheduler           │  │  │
│  │  │  - airflow-worker              │  │  │
│  │  │  - dbt                          │  │  │
│  │  │  - jupyterlab                   │  │  │
│  │  │  - superset                     │  │  │
│  │  └────────────────────────────────┘  │  │
│  │                                       │  │
│  │  Volumes:                             │  │
│  │  - postgres_data (persistent)         │  │
│  │  - superset_home (persistent)         │  │
│  │                                       │  │
│  │  Network:                             │  │
│  │  - weather_network (bridge)           │  │
│  └──────────────────────────────────────┘  │
│                                             │
│  Mounted Directories:                       │
│  - ./airflow/dags → /opt/airflow/dags      │
│  - ./airflow/logs → /opt/airflow/logs      │
│  - ./notebooks → /home/jovyan/work         │
│  - ./dbt_project → /usr/app/dbt            │
└────────────────────────────────────────────┘
```

## Port Mapping

| Service     | Internal Port | External Port | Purpose              |
| ----------- | ------------- | ------------- | -------------------- |
| PostgreSQL  | 5432          | 5432          | Database connections |
| Redis       | 6379          | 6379          | Task queue           |
| Airflow Web | 8080          | 8080          | Web UI               |
| Superset    | 8088          | 8088          | Dashboard UI         |
| JupyterLab  | 8888          | 8888          | Notebook UI          |

## Security Considerations

```mermaid
graph TD
    subgraph "Security Layers"
        A[Docker Network Isolation]
        B[Environment Variables]
        C[Volume Permissions]
        D[Service Authentication]
    end

    A --> E[All services on private network]
    A --> F[Only necessary ports exposed]

    B --> G[API keys in .env file]
    B --> H[Database credentials in .env]
    B --> I[.env not in git]

    C --> J[Postgres data volume]
    C --> K[Superset home volume]

    D --> L[Airflow basic auth]
    D --> M[Superset FAB auth]
    D --> N[PostgreSQL password]
```

---

## Additional Resources

- **docker-compose.yml**: Complete service definitions
- **Dockerfile.airflow**: Airflow container build
- **Dockerfile.dbt**: dbt container build
- **Dockerfile.superset**: Superset container build
- **README.md**: Detailed documentation
- **QUICKSTART.md**: Getting started guide
