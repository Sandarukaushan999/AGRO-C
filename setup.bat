@echo off
REM AGRO-C Plant Disease Detection System Setup Script for Windows
REM This script sets up the complete development environment

echo 🌱 AGRO-C Plant Disease Detection System Setup
echo ==============================================

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not installed. Please install Docker Desktop first.
    exit /b 1
)

docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker Compose is not installed. Please install Docker Compose first.
    exit /b 1
)

echo [SUCCESS] Docker and Docker Compose are installed

REM Create environment files
echo [INFO] Creating environment files...

REM Backend .env
if not exist "backend\.env" (
    (
        echo # AGRO-C Backend Environment Variables
        echo ENVIRONMENT=development
        echo DEBUG=true
        echo.
        echo # Database
        echo DATABASE_URL=postgresql://agroc_user:agroc_password@localhost:5432/agroc_db
        echo.
        echo # Redis
        echo REDIS_URL=redis://localhost:6379
        echo.
        echo # AWS/S3 ^(MinIO for local development^)
        echo AWS_ACCESS_KEY_ID=minioadmin
        echo AWS_SECRET_ACCESS_KEY=minioadmin123
        echo AWS_REGION=us-east-1
        echo S3_BUCKET_NAME=agroc-images
        echo S3_ENDPOINT_URL=http://localhost:9000
        echo.
        echo # ML Service
        echo ML_SERVICE_URL=http://localhost:8080
        echo ML_MODEL_VERSION=v1.0
        echo.
        echo # Security
        echo SECRET_KEY=your-secret-key-change-in-production
        echo ACCESS_TOKEN_EXPIRE_MINUTES=30
        echo REFRESH_TOKEN_EXPIRE_DAYS=7
        echo.
        echo # File Upload
        echo MAX_FILE_SIZE=10485760
        echo ALLOWED_IMAGE_TYPES=["image/jpeg","image/png","image/webp"]
        echo.
        echo # Monitoring
        echo SENTRY_DSN=
        echo PROMETHEUS_ENABLED=true
    ) > backend\.env
    echo [SUCCESS] Created backend\.env
) else (
    echo [WARNING] backend\.env already exists, skipping...
)

REM ML Service .env
if not exist "ml_service\.env" (
    (
        echo # AGRO-C ML Service Environment Variables
        echo ENVIRONMENT=development
        echo DEBUG=true
        echo.
        echo # Model
        echo MODEL_VERSION=v1.0
        echo MODEL_PATH=models/disease_classifier.pth
        echo MODEL_CONFIG_PATH=models/config.json
        echo.
        echo # Image processing
        echo IMAGE_SIZE=224
        echo MEAN=[0.485,0.456,0.406]
        echo STD=[0.229,0.224,0.225]
        echo.
        echo # Prediction
        echo CONFIDENCE_THRESHOLD=0.5
        echo TOP_K_PREDICTIONS=3
        echo.
        echo # GPU settings
        echo USE_GPU=false
        echo DEVICE=cpu
        echo.
        echo # Monitoring
        echo SENTRY_DSN=
        echo PROMETHEUS_ENABLED=true
    ) > ml_service\.env
    echo [SUCCESS] Created ml_service\.env
) else (
    echo [WARNING] ml_service\.env already exists, skipping...
)

REM Frontend .env
if not exist "frontend\.env" (
    (
        echo # AGRO-C Frontend Environment Variables
        echo VITE_API_URL=http://localhost:8000
        echo VITE_APP_NAME=AGRO-C
        echo VITE_APP_VERSION=1.0.0
    ) > frontend\.env
    echo [SUCCESS] Created frontend\.env
) else (
    echo [WARNING] frontend\.env already exists, skipping...
)

REM Create necessary directories
echo [INFO] Creating necessary directories...
if not exist "ml_service\models" mkdir ml_service\models
if not exist "monitoring\grafana\dashboards" mkdir monitoring\grafana\dashboards
if not exist "monitoring\grafana\datasources" mkdir monitoring\grafana\datasources
if not exist "nginx\ssl" mkdir nginx\ssl
echo [SUCCESS] Directories created

REM Create monitoring configuration
echo [INFO] Creating monitoring configuration...

REM Prometheus config
(
    echo global:
    echo   scrape_interval: 15s
    echo   evaluation_interval: 15s
    echo.
    echo rule_files:
    echo   # - "first_rules.yml"
    echo   # - "second_rules.yml"
    echo.
    echo scrape_configs:
    echo   - job_name: 'prometheus'
    echo     static_configs:
    echo       - targets: ['localhost:9090']
    echo.
    echo   - job_name: 'agroc-backend'
    echo     static_configs:
    echo       - targets: ['backend:8000']
    echo     metrics_path: '/metrics'
    echo     scrape_interval: 5s
    echo.
    echo   - job_name: 'agroc-ml-service'
    echo     static_configs:
    echo       - targets: ['ml_service:8080']
    echo     metrics_path: '/metrics'
    echo     scrape_interval: 5s
) > monitoring\prometheus.yml

REM Grafana datasource
(
    echo apiVersion: 1
    echo.
    echo datasources:
    echo   - name: Prometheus
    echo     type: prometheus
    echo     access: proxy
    echo     url: http://prometheus:9090
    echo     isDefault: true
) > monitoring\grafana\datasources\prometheus.yml

echo [SUCCESS] Monitoring configuration created

REM Create nginx configuration
echo [INFO] Creating nginx configuration...
(
    echo events {
    echo     worker_connections 1024;
    echo }
    echo.
    echo http {
    echo     upstream frontend {
    echo         server frontend:3000;
    echo     }
    echo.
    echo     upstream backend {
    echo         server backend:8000;
    echo     }
    echo.
    echo     upstream ml_service {
    echo         server ml_service:8080;
    echo     }
    echo.
    echo     server {
    echo         listen 80;
    echo         server_name localhost;
    echo.
    echo         # Frontend
    echo         location / {
    echo             proxy_pass http://frontend;
    echo             proxy_set_header Host $host;
    echo             proxy_set_header X-Real-IP $remote_addr;
    echo             proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    echo             proxy_set_header X-Forwarded-Proto $scheme;
    echo         }
    echo.
    echo         # Backend API
    echo         location /api/ {
    echo             proxy_pass http://backend;
    echo             proxy_set_header Host $host;
    echo             proxy_set_header X-Real-IP $remote_addr;
    echo             proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    echo             proxy_set_header X-Forwarded-Proto $scheme;
    echo         }
    echo.
    echo         # ML Service
    echo         location /ml/ {
    echo             proxy_pass http://ml_service/;
    echo             proxy_set_header Host $host;
    echo             proxy_set_header X-Real-IP $remote_addr;
    echo             proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    echo             proxy_set_header X-Forwarded-Proto $scheme;
    echo         }
    echo.
    echo         # Health checks
    echo         location /health {
    echo             proxy_pass http://backend/health;
    echo         }
    echo     }
    echo }
) > nginx\nginx.conf

echo [SUCCESS] Nginx configuration created

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% equ 0 (
    npm --version >nul 2>&1
    if %errorlevel% equ 0 (
        echo [INFO] Installing frontend dependencies...
        cd frontend
        npm install
        cd ..
        echo [SUCCESS] Frontend dependencies installed
    ) else (
        echo [WARNING] npm is not installed. Skipping frontend dependencies.
    )
) else (
    echo [WARNING] Node.js is not installed. Skipping frontend dependencies.
)

echo.
echo [SUCCESS] Setup completed successfully!
echo.
echo Next steps:
echo 1. Start the services: docker-compose up -d
echo 2. Access the application: http://localhost:3000
echo 3. Access the API docs: http://localhost:8000/docs
echo 4. Access MinIO console: http://localhost:9001
echo 5. Access Grafana: http://localhost:3001 ^(admin/admin^)
echo 6. Access Prometheus: http://localhost:9090
echo.
echo For development:
echo - Backend logs: docker-compose logs -f backend
echo - Frontend logs: docker-compose logs -f frontend
echo - ML Service logs: docker-compose logs -f ml_service
echo.
echo Happy coding! 🌱 