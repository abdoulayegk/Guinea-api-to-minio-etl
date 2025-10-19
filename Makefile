.PHONY: help build up down restart logs status clean init test

help: ## Show this help message
	@echo '🌤️  Weather Data Analytics Project'
	@echo '=================================='
	@echo ''
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-15s %s\n", $$1, $$2}'

build: ## Build all Docker images
	@echo "🏗️  Building Docker images..."
	docker-compose build

up: ## Start all services
	@echo "🚀 Starting all services..."
	docker-compose up -d
	@echo "✅ Services started!"
	@echo ""
	@echo "Access your services:"
	@echo "  Airflow:   http://localhost:8080 (admin/admin)"
	@echo "  Superset:  http://localhost:8088 (admin/admin)"
	@echo "  Jupyter:   http://localhost:8888"
	@echo ""

down: ## Stop all services
	@echo "🛑 Stopping all services..."
	docker-compose down
	@echo "✅ Services stopped"

restart: ## Restart all services
	@echo "🔄 Restarting all services..."
	docker-compose restart
	@echo "✅ Services restarted"

logs: ## View logs from all services
	docker-compose logs -f

logs-airflow: ## View Airflow logs
	docker-compose logs -f airflow-webserver airflow-scheduler

logs-db: ## View PostgreSQL logs
	docker-compose logs -f postgres

status: ## Check status of all services
	@echo "📊 Service Status:"
	@docker-compose ps

clean: ## Stop services and remove volumes (DELETES ALL DATA!)
	@echo "⚠️  This will delete ALL data!"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker-compose down -v; \
		echo "✅ All services and data removed"; \
	else \
		echo "❌ Cancelled"; \
	fi

init: ## Initialize project (build and start services)
	@echo "🎬 Initializing Weather Data Project..."
	@if [ ! -f .env ]; then \
		echo "📝 Creating .env file..."; \
		cp .env.example .env; \
		echo "⚠️  Remember to add your Weatherstack API key to .env!"; \
	fi
	@$(MAKE) build
	@$(MAKE) up
	@echo ""
	@echo "⏳ Waiting for services to initialize (30 seconds)..."
	@sleep 30
	@$(MAKE) status
	@echo ""
	@echo "✅ Initialization complete!"
	@echo "Next steps:"
	@echo "  1. Add your API key to .env file"
	@echo "  2. Open Airflow: http://localhost:8080"
	@echo "  3. Enable and trigger the DAGs"

test: ## Run basic health checks
	@echo "🔍 Running health checks..."
	@echo ""
	@echo "Testing PostgreSQL connection..."
	@docker-compose exec -T postgres psql -U airflow -d weather_db -c "SELECT 1;" > /dev/null 2>&1 && echo "✅ PostgreSQL: OK" || echo "❌ PostgreSQL: FAILED"
	@echo ""
	@echo "Testing Airflow webserver..."
	@curl -s -o /dev/null -w "%%{http_code}" http://localhost:8080/health | grep -q "200" && echo "✅ Airflow: OK" || echo "❌ Airflow: FAILED"
	@echo ""
	@echo "Testing JupyterLab..."
	@curl -s -o /dev/null -w "%%{http_code}" http://localhost:8888 | grep -q "200" && echo "✅ JupyterLab: OK" || echo "❌ JupyterLab: FAILED"
	@echo ""

db-shell: ## Open PostgreSQL shell
	docker-compose exec postgres psql -U airflow -d weather_db

db-query: ## Query weather data count
	docker-compose exec postgres psql -U airflow -d weather_db -c "SELECT location, COUNT(*) as count FROM raw.weather_data GROUP BY location ORDER BY count DESC;"

dbt-run: ## Run dbt models
	docker-compose exec dbt dbt run --profiles-dir /usr/app/dbt

dbt-test: ## Run dbt tests
	docker-compose exec dbt dbt test --profiles-dir /usr/app/dbt

dbt-docs: ## Generate dbt documentation
	docker-compose exec dbt dbt docs generate --profiles-dir /usr/app/dbt

airflow-dags: ## List Airflow DAGs
	docker-compose exec airflow-webserver airflow dags list

airflow-trigger: ## Trigger master pipeline
	docker-compose exec airflow-webserver airflow dags trigger weather_master_pipeline

backup-db: ## Backup PostgreSQL database
	@echo "💾 Creating database backup..."
	@mkdir -p backups
	docker-compose exec -T postgres pg_dump -U airflow weather_db > backups/weather_db_$$(date +%Y%m%d_%H%M%S).sql
	@echo "✅ Backup created in backups/ directory"

restore-db: ## Restore PostgreSQL database (provide FILE=path/to/backup.sql)
	@if [ -z "$(FILE)" ]; then \
		echo "❌ Please provide backup file: make restore-db FILE=backups/weather_db_20240101_120000.sql"; \
	else \
		echo "📥 Restoring database from $(FILE)..."; \
		docker-compose exec -T postgres psql -U airflow -d weather_db < $(FILE); \
		echo "✅ Database restored"; \
	fi

.DEFAULT_GOAL := help
