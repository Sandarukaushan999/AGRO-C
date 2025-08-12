# AGRO-C Deployment Guide

This guide provides comprehensive instructions for deploying the AGRO-C Plant Disease Detection System in various environments.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [Production Deployment](#production-deployment)
4. [Kubernetes Deployment](#kubernetes-deployment)
5. [Monitoring & Logging](#monitoring--logging)
6. [Security Considerations](#security-considerations)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- **Docker & Docker Compose**: Version 20.10+ and 2.0+
- **Node.js**: Version 18+ (for frontend development)
- **Python**: Version 3.9+ (for backend development)
- **Memory**: Minimum 8GB RAM (16GB recommended)
- **Storage**: Minimum 20GB free space
- **GPU**: Optional, for faster ML inference (CUDA 11.0+)

### Software Dependencies

- Docker Desktop (Windows/Mac) or Docker Engine (Linux)
- Git
- Make (optional, for automation)

## Local Development Setup

### Quick Start (Windows)

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd AGRO-C
   ```

2. **Run the setup script**:
   ```bash
   setup.bat
   ```

3. **Start all services**:
   ```bash
   docker-compose up -d
   ```

4. **Access the application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - MinIO Console: http://localhost:9001
   - Grafana: http://localhost:3001 (admin/admin)
   - Prometheus: http://localhost:9090

### Quick Start (Linux/Mac)

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd AGRO-C
   ```

2. **Make setup script executable and run**:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

3. **Start all services**:
   ```bash
   docker-compose up -d
   ```

### Manual Setup

If you prefer manual setup or the automated script fails:

1. **Create environment files**:
   ```bash
   # Backend
   cp backend/.env.example backend/.env
   # Edit backend/.env with your configuration
   
   # ML Service
   cp ml_service/.env.example ml_service/.env
   # Edit ml_service/.env with your configuration
   
   # Frontend
   cp frontend/.env.example frontend/.env
   # Edit frontend/.env with your configuration
   ```

2. **Install frontend dependencies**:
   ```bash
   cd frontend
   npm install
   cd ..
   ```

3. **Create necessary directories**:
   ```bash
   mkdir -p ml_service/models
   mkdir -p monitoring/grafana/dashboards
   mkdir -p monitoring/grafana/datasources
   mkdir -p nginx/ssl
   ```

4. **Start services**:
   ```bash
   docker-compose up -d
   ```

## Production Deployment

### Environment Configuration

1. **Update environment variables** for production:
   ```bash
   # Backend production settings
   ENVIRONMENT=production
   DEBUG=false
   SECRET_KEY=<generate-secure-secret-key>
   DATABASE_URL=<production-database-url>
   REDIS_URL=<production-redis-url>
   AWS_ACCESS_KEY_ID=<your-aws-access-key>
   AWS_SECRET_ACCESS_KEY=<your-aws-secret-key>
   S3_BUCKET_NAME=<your-s3-bucket>
   SENTRY_DSN=<your-sentry-dsn>
   ```

2. **Configure SSL/TLS**:
   - Place SSL certificates in `nginx/ssl/`
   - Update nginx configuration for HTTPS
   - Configure domain names

3. **Set up production database**:
   ```bash
   # PostgreSQL
   docker run -d \
     --name agroc-postgres \
     -e POSTGRES_DB=agroc_db \
     -e POSTGRES_USER=agroc_user \
     -e POSTGRES_PASSWORD=<secure-password> \
     -v postgres_data:/var/lib/postgresql/data \
     postgres:15-alpine
   ```

### Docker Compose Production

1. **Use production compose file**:
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

2. **Set up reverse proxy** (Nginx):
   ```bash
   # Copy nginx configuration
   sudo cp nginx/nginx.conf /etc/nginx/sites-available/agroc
   sudo ln -s /etc/nginx/sites-available/agroc /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl reload nginx
   ```

3. **Configure SSL with Let's Encrypt**:
   ```bash
   sudo certbot --nginx -d your-domain.com
   ```

### AWS Deployment

1. **Create ECS cluster**:
   ```bash
   aws ecs create-cluster --cluster-name agroc-cluster
   ```

2. **Create ECR repositories**:
   ```bash
   aws ecr create-repository --repository-name agroc-backend
   aws ecr create-repository --repository-name agroc-frontend
   aws ecr create-repository --repository-name agroc-ml-service
   ```

3. **Push Docker images**:
   ```bash
   # Build and tag images
   docker build -t agroc-backend ./backend
   docker build -t agroc-frontend ./frontend
   docker build -t agroc-ml-service ./ml_service
   
   # Push to ECR
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
   docker tag agroc-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/agroc-backend:latest
   docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/agroc-backend:latest
   ```

4. **Deploy with ECS**:
   ```bash
   # Create task definitions and services
   aws ecs register-task-definition --cli-input-json file://ecs-task-definition.json
   aws ecs create-service --cluster agroc-cluster --service-name agroc-backend --task-definition agroc-backend
   ```

## Kubernetes Deployment

### Prerequisites

- Kubernetes cluster (EKS, GKE, AKS, or local)
- kubectl configured
- Helm 3.x

### Deploy with Helm

1. **Add Helm repository** (if using a chart repository):
   ```bash
   helm repo add agroc https://charts.agroc.com
   helm repo update
   ```

2. **Create values file** (`values.yaml`):
   ```yaml
   global:
     environment: production
   
   backend:
     replicaCount: 3
     resources:
       requests:
         memory: "512Mi"
         cpu: "250m"
       limits:
         memory: "1Gi"
         cpu: "500m"
   
   frontend:
     replicaCount: 2
     resources:
       requests:
         memory: "256Mi"
         cpu: "100m"
       limits:
         memory: "512Mi"
         cpu: "200m"
   
   mlService:
     replicaCount: 2
     resources:
       requests:
         memory: "2Gi"
         cpu: "1000m"
       limits:
         memory: "4Gi"
         cpu: "2000m"
     gpu:
       enabled: true
       count: 1
   ```

3. **Deploy the application**:
   ```bash
   helm install agroc ./helm/agroc -f values.yaml
   ```

### Manual Kubernetes Deployment

1. **Create namespaces**:
   ```bash
   kubectl create namespace agroc
   kubectl create namespace monitoring
   ```

2. **Apply configurations**:
   ```bash
   kubectl apply -f k8s/namespace.yaml
   kubectl apply -f k8s/configmap.yaml
   kubectl apply -f k8s/secrets.yaml
   kubectl apply -f k8s/persistent-volumes.yaml
   kubectl apply -f k8s/services.yaml
   kubectl apply -f k8s/deployments.yaml
   kubectl apply -f k8s/ingress.yaml
   ```

3. **Verify deployment**:
   ```bash
   kubectl get pods -n agroc
   kubectl get services -n agroc
   kubectl get ingress -n agroc
   ```

## Monitoring & Logging

### Prometheus & Grafana

1. **Access Grafana**:
   - URL: http://localhost:3001 (local) or your-domain/grafana
   - Default credentials: admin/admin

2. **Import dashboards**:
   - Copy dashboard JSON files to `monitoring/grafana/dashboards/`
   - Restart Grafana container

3. **Configure alerts**:
   ```yaml
   # prometheus/alerts.yaml
   groups:
   - name: agroc-alerts
     rules:
     - alert: HighErrorRate
       expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
       for: 5m
       labels:
         severity: warning
       annotations:
         summary: High error rate detected
   ```

### Logging

1. **Configure log aggregation**:
   ```yaml
   # docker-compose.yml
   services:
     backend:
       logging:
         driver: "json-file"
         options:
           max-size: "10m"
           max-file: "3"
   ```

2. **ELK Stack integration** (optional):
   ```bash
   # Add to docker-compose.yml
   elasticsearch:
     image: docker.elastic.co/elasticsearch/elasticsearch:7.17.0
     environment:
       - discovery.type=single-node
     ports:
       - "9200:9200"
   
   logstash:
     image: docker.elastic.co/logstash/logstash:7.17.0
     volumes:
       - ./logstash/pipeline:/usr/share/logstash/pipeline
   
   kibana:
     image: docker.elastic.co/kibana/kibana:7.17.0
     ports:
       - "5601:5601"
   ```

## Security Considerations

### Environment Variables

1. **Use secrets management**:
   ```bash
   # Kubernetes secrets
   kubectl create secret generic agroc-secrets \
     --from-literal=secret-key=<your-secret-key> \
     --from-literal=database-url=<database-url> \
     --from-literal=aws-access-key=<aws-access-key> \
     --from-literal=aws-secret-key=<aws-secret-key>
   ```

2. **Rotate secrets regularly**:
   ```bash
   # Update secrets
   kubectl patch secret agroc-secrets -p '{"data":{"secret-key":"<new-base64-encoded-key>"}}'
   ```

### Network Security

1. **Configure firewall rules**:
   ```bash
   # Allow only necessary ports
   sudo ufw allow 80/tcp
   sudo ufw allow 443/tcp
   sudo ufw allow 22/tcp
   sudo ufw enable
   ```

2. **Use VPC and security groups** (AWS):
   ```bash
   # Create security group
   aws ec2 create-security-group \
     --group-name agroc-sg \
     --description "AGRO-C security group"
   
   # Add rules
   aws ec2 authorize-security-group-ingress \
     --group-name agroc-sg \
     --protocol tcp \
     --port 80 \
     --cidr 0.0.0.0/0
   ```

### Data Protection

1. **Encrypt data at rest**:
   ```bash
   # PostgreSQL encryption
   docker run -d \
     --name agroc-postgres \
     -e POSTGRES_DB=agroc_db \
     -e POSTGRES_USER=agroc_user \
     -e POSTGRES_PASSWORD=<password> \
     -v encrypted_postgres_data:/var/lib/postgresql/data \
     postgres:15-alpine
   ```

2. **Enable S3 encryption**:
   ```bash
   # AWS CLI
   aws s3api put-bucket-encryption \
     --bucket agroc-images \
     --server-side-encryption-configuration '{
       "Rules": [
         {
           "ApplyServerSideEncryptionByDefault": {
             "SSEAlgorithm": "AES256"
           }
         }
       ]
     }'
   ```

## Troubleshooting

### Common Issues

1. **Services not starting**:
   ```bash
   # Check logs
   docker-compose logs backend
   docker-compose logs ml_service
   docker-compose logs frontend
   
   # Check service status
   docker-compose ps
   ```

2. **Database connection issues**:
   ```bash
   # Test database connection
   docker exec -it agroc_postgres psql -U agroc_user -d agroc_db -c "SELECT 1;"
   
   # Check database logs
   docker-compose logs postgres
   ```

3. **ML service not responding**:
   ```bash
   # Check ML service health
   curl http://localhost:8080/health
   
   # Check model loading
   docker-compose logs ml_service | grep "Model loaded"
   ```

4. **Frontend not loading**:
   ```bash
   # Check frontend build
   docker-compose logs frontend
   
   # Check nginx configuration
   docker-compose logs nginx
   ```

### Performance Optimization

1. **Scale services**:
   ```bash
   # Scale backend
   docker-compose up -d --scale backend=3
   
   # Scale ML service
   docker-compose up -d --scale ml_service=2
   ```

2. **Optimize database**:
   ```sql
   -- Add indexes
   CREATE INDEX idx_predictions_user_id ON predictions(user_id);
   CREATE INDEX idx_predictions_created_at ON predictions(created_at);
   
   -- Analyze tables
   ANALYZE predictions;
   ```

3. **Enable caching**:
   ```bash
   # Redis configuration
   redis-cli CONFIG SET maxmemory 512mb
   redis-cli CONFIG SET maxmemory-policy allkeys-lru
   ```

### Backup & Recovery

1. **Database backup**:
   ```bash
   # Create backup
   docker exec agroc_postgres pg_dump -U agroc_user agroc_db > backup.sql
   
   # Restore backup
   docker exec -i agroc_postgres psql -U agroc_user agroc_db < backup.sql
   ```

2. **S3 backup**:
   ```bash
   # Sync S3 bucket
   aws s3 sync s3://agroc-images s3://agroc-images-backup
   
   # Restore from backup
   aws s3 sync s3://agroc-images-backup s3://agroc-images
   ```

3. **Configuration backup**:
   ```bash
   # Backup configuration files
   tar -czf agroc-config-backup.tar.gz \
     backend/.env \
     ml_service/.env \
     frontend/.env \
     docker-compose.yml \
     nginx/nginx.conf
   ```

## Support

For additional support:

- **Documentation**: Check the `/docs` directory
- **Issues**: Create an issue on the GitHub repository
- **Discussions**: Use GitHub Discussions for questions
- **Email**: support@agroc.com

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details. 