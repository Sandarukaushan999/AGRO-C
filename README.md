# AGRO-C: Plant Disease Detection System

A comprehensive full-stack application for detecting plant diseases using machine learning, with chemical and cultural treatment recommendations.

## 🚀 Features

- **Image Upload & Analysis**: Upload plant images for disease detection
- **Two-Stage ML Pipeline**: Binary classification (healthy vs diseased) + multi-class disease identification
- **Treatment Recommendations**: Chemical and cultural solutions with safety warnings
- **Explainability**: Grad-CAM heatmaps for model transparency
- **User History**: Track predictions and feedback
- **Mobile-Ready**: Responsive design with offline capabilities
- **Production-Ready**: Docker, CI/CD, monitoring, and scaling

## 🏗️ Architecture

```
Frontend (React) → Backend (FastAPI) → ML Service (PyTorch) → Database (PostgreSQL) + Storage (S3)
```

## 🛠️ Tech Stack

- **Frontend**: React + Vite + Tailwind CSS
- **Backend**: FastAPI + PostgreSQL + Redis
- **ML**: PyTorch + TorchServe
- **Infrastructure**: Docker + Kubernetes
- **Monitoring**: Prometheus + Grafana + Sentry

## 📁 Project Structure

```
AGRO-C/
├── frontend/                 # React application
├── backend/                  # FastAPI application
├── ml_service/              # PyTorch model service
├── training/                # Model training scripts
├── docker/                  # Docker configurations
├── k8s/                     # Kubernetes manifests
├── monitoring/              # Prometheus & Grafana configs
└── docs/                    # Documentation
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.9+
- Node.js 18+

### Local Development
```bash
# Clone and setup
git clone <repository>
cd AGRO-C

# Start all services
docker-compose up -d

# Access applications
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# ML Service: http://localhost:8080
```

### Production Deployment
```bash
# Deploy to Kubernetes
kubectl apply -f k8s/

# Or use Helm
helm install agro-c ./helm/
```

## 📊 Model Performance

- **Binary Classification**: 95%+ accuracy (healthy vs diseased)
- **Disease Classification**: 90%+ accuracy across 10+ disease classes
- **Inference Time**: <500ms per image
- **Supported Crops**: Tomatoes (initial), expandable to other crops

## 🔒 Security & Compliance

- HTTPS/TLS encryption
- Rate limiting and authentication
- GDPR-compliant data handling
- Secure file upload validation
- Chemical treatment disclaimers

## 📈 Monitoring

- Real-time inference metrics
- Model drift detection
- User feedback collection
- Performance monitoring

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## ⚠️ Disclaimer

**IMPORTANT**: Treatment recommendations are informational only. Always consult certified agronomists and follow local regulations before applying any chemicals. This system is not a substitute for professional agricultural advice. 