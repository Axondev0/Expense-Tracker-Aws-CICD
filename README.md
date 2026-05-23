# AWS CI/CD Pipeline - SecureBank

A professional Flask web application deployed to AWS EC2 using Docker and GitHub Actions CI/CD automation.

## Project Overview

This project demonstrates a complete DevOps workflow:
- **Frontend**: Modern banking landing page (HTML/CSS)
- **Backend**: Flask Python application
- **Containerization**: Docker for consistent deployment
- **CI/CD**: GitHub Actions for automated testing and deployment
- **Cloud**: AWS EC2 for hosting

## Features

✅ Automated CI/CD pipeline with GitHub Actions
✅ Docker containerization
✅ AWS EC2 deployment
✅ Professional banking UI
✅ Health check endpoint
✅ RESTful API structure

## Architecture
## Technologies Used

- **Language**: Python 3.9
- **Framework**: Flask 2.3.0
- **Container**: Docker
- **Server**: Gunicorn
- **Cloud**: AWS EC2
- **CI/CD**: GitHub Actions
- **OS**: Ubuntu 26.04 LTS

## Getting Started

### Local Setup

```bash
git clone https://github.com/Axondev0/Expense-Tracker-Aws-CICD.git
cd Expense-Tracker-Aws-CICD
pip install -r requirements.txt
python main.py
```

Visit: `http://localhost:5000`

### Docker Deployment

```bash
docker build -t securebank .
docker run -d -p 80:5000 securebank
```

### AWS EC2 Deployment

```bash
ssh -i key.pem ubuntu@your-instance-ip
git clone https://github.com/Axondev0/Expense-Tracker-Aws-CICD.git
cd Expense-Tracker-Aws-CICD
docker build -t securebank .
docker run -d -p 80:5000 securebank
```

## CI/CD Pipeline

The GitHub Actions workflow (`.github/workflows/deploy.yml`):
1. **Build** - Creates Docker image
2. **Test** - Runs container and tests endpoints
3. **Deploy** - (Manual) Push to AWS EC2

## API Endpoints

- `GET /` - Main page
- `GET /health` - Health check

## Skills Demonstrated

✅ DevOps & Infrastructure
✅ Docker & Containerization
✅ AWS EC2 Management
✅ CI/CD Automation
✅ Linux Administration
✅ Python Backend Development
✅ Git & GitHub
✅ Bash Scripting

## Future Improvements

- [ ] Add HTTPS/SSL
- [ ] Custom domain
- [ ] Database integration
- [ ] Kubernetes deployment
- [ ] Load balancing
- [ ] Monitoring with Prometheus

## Author

**Axon** - DevOps Engineer in Training

