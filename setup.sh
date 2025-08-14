#!/bin/bash

# AGRO-C Plant Disease Detection System Setup Script
# This script sets up the complete development environment

set -e

echo "🌱 AGRO-C Plant Disease Detection System Setup"
echo "=============================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_success "Docker and Docker Compose are installed"
}

# Check if Node.js is installed
check_node() {
    if ! command -v node &> /dev/null; then
        print_warning "Node.js is not installed. Installing frontend dependencies will be skipped."
        return 1
    fi
    
    if ! command -v npm &> /dev/null; then
        print_warning "npm is not installed. Installing frontend dependencies will be skipped."
        return 1
    fi
    
    print_success "Node.js and npm are installed"
    return 0
}

# Create environment files
create_env_files() {
    print_status "Creating environment files..."
    
    # Backend .env
    if [ ! -f backend/.env ]; then
        cat > backend/.env << EOF
# AGRO-C Backend Environment Variables
ENVIRONMENT=development
DEBUG=true

# Database
DATABASE_URL=postgresql://agroc_user:agroc_password@localhost:5432/agroc_db

# Redis
REDIS_URL=redis://localhost:6379

# AWS/S3 (MinIO for local development)
AWS_ACCESS_KEY_ID=minioadmin
AWS_SECRET_ACCESS_KEY=minioadmin123
AWS_REGION=us-east-1
S3_BUCKET_NAME=agroc-images
S3_ENDPOINT_URL=http://localhost:9000

# ML Service
ML_SERVICE_URL=http://localhost:8080
ML_MODEL_VERSION=v1.0

# Security
SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# File Upload
MAX_FILE_SIZE=10485760
ALLOWED_IMAGE_TYPES=["image/jpeg","image/png","image/webp"]

# Monitoring
SENTRY_DSN=
PROMETHEUS_ENABLED=true
EOF
        print_success "Created backend/.env"
    else
        print_warning "backend/.env already exists, skipping..."
    fi
    
    # ML Service .env
    if [ ! -f ml_service/.env ]; then
        cat > ml_service/.env << EOF
# AGRO-C ML Service Environment Variables
ENVIRONMENT=development
DEBUG=true

# Model
MODEL_VERSION=v1.0
MODEL_PATH=models/disease_classifier.pth
MODEL_CONFIG_PATH=models/config.json

# Image processing
IMAGE_SIZE=224
MEAN=[0.485,0.456,0.406]
STD=[0.229,0.224,0.225]

# Prediction
CONFIDENCE_THRESHOLD=0.5
TOP_K_PREDICTIONS=3

# GPU settings
USE_GPU=false
DEVICE=cpu

# Monitoring
SENTRY_DSN=
PROMETHEUS_ENABLED=true
EOF
        print_success "Created ml_service/.env"
    else
        print_warning "ml_service/.env already exists, skipping..."
    fi
    
    # Frontend .env
    if [ ! -f frontend/.env ]; then
        cat > frontend/.env << EOF
# AGRO-C Frontend Environment Variables
VITE_API_URL=http://localhost:8000
VITE_APP_NAME=AGRO-C
VITE_APP_VERSION=1.0.0
EOF
        print_success "Created frontend/.env"
    else
        print_warning "frontend/.env already exists, skipping..."
    fi
}

# Install frontend dependencies
install_frontend_deps() {
    if check_node; then
        print_status "Installing frontend dependencies..."
        cd frontend
        npm install
        cd ..
        print_success "Frontend dependencies installed"
    else
        print_warning "Skipping frontend dependencies installation"
    fi
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p ml_service/models
    mkdir -p monitoring/grafana/dashboards
    mkdir -p monitoring/grafana/datasources
    mkdir -p nginx/ssl
    
    print_success "Directories created"
}

# Create monitoring configuration
create_monitoring_config() {
    print_status "Creating monitoring configuration..."
    
    # Prometheus config
    cat > monitoring/prometheus.yml << EOF
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  # - "first_rules.yml"
  # - "second_rules.yml"

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  - job_name: 'agroc-backend'
    static_configs:
      - targets: ['backend:8000']
    metrics_path: '/metrics'
    scrape_interval: 5s

  - job_name: 'agroc-ml-service'
    static_configs:
      - targets: ['ml_service:8080']
    metrics_path: '/metrics'
    scrape_interval: 5s
EOF
    
    # Grafana datasource
    mkdir -p monitoring/grafana/datasources
    cat > monitoring/grafana/datasources/prometheus.yml << EOF
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
EOF
    
    print_success "Monitoring configuration created"
}

# Create nginx configuration
create_nginx_config() {
    print_status "Creating nginx configuration..."
    
    cat > nginx/nginx.conf << EOF
events {
    worker_connections 1024;
}

http {
    upstream frontend {
        server frontend:3000;
    }
    
    upstream backend {
        server backend:8000;
    }
    
    upstream ml_service {
        server ml_service:8080;
    }
    
    server {
        listen 80;
        server_name localhost;
        
        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host \$host;
            proxy_set_header X-Real-IP \$remote_addr;
            proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto \$scheme;
        }
        
        # Backend API
        location /api/ {
            proxy_pass http://backend;
            proxy_set_header Host \$host;
            proxy_set_header X-Real-IP \$remote_addr;
            proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto \$scheme;
        }
        
        # ML Service
        location /ml/ {
            proxy_pass http://ml_service/;
            proxy_set_header Host \$host;
            proxy_set_header X-Real-IP \$remote_addr;
            proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto \$scheme;
        }
        
        # Health checks
        location /health {
            proxy_pass http://backend/health;
        }
    }
}
EOF
    
    print_success "Nginx configuration created"
}

# Main setup function
main() {
    print_status "Starting AGRO-C setup..."
    
    # Check prerequisites
    check_docker
    
    # Create environment files
    create_env_files
    
    # Create directories
    create_directories
    
    # Create configurations
    create_monitoring_config
    create_nginx_config
    
    # Install frontend dependencies
    install_frontend_deps
    
    print_success "Setup completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Start the services: docker-compose up -d"
    echo "2. Access the application: http://localhost:3000"
    echo "3. Access the API docs: http://localhost:8000/docs"
    echo "4. Access MinIO console: http://localhost:9001"
    echo "5. Access Grafana: http://localhost:3001 (admin/admin)"
    echo "6. Access Prometheus: http://localhost:9090"
    echo ""
    echo "For development:"
    echo "- Backend logs: docker-compose logs -f backend"
    echo "- Frontend logs: docker-compose logs -f frontend"
    echo "- ML Service logs: docker-compose logs -f ml_service"
    echo ""
    echo "Happy coding! 🌱"
}

# Run main function
main "$@" 