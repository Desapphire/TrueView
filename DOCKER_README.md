# Docker Setup for Sentiment Analysis

## Quick Start

### Build and Run All Services
```bash
docker-compose up --build
```

### Run in Background
```bash
docker-compose up -d --build
```

## Services

| Service | Port | Description |
|---------|------|-------------|
| **Frontend** | `80` | Nginx serving HTML/CSS/JS frontend |
| **Backend API** | `5000` | Flask REST API |
| **Streamlit** | `8501` | Streamlit dashboard |

## Access Points

- **Frontend**: http://localhost
- **API**: http://localhost:5000
- **Streamlit**: http://localhost:8501

## Docker Commands

### Start Services
```bash
docker-compose up -d
```

### Stop Services
```bash
docker-compose down
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f streamlit
docker-compose logs -f frontend
```

### Rebuild After Changes
```bash
docker-compose up --build -d
```

### Remove Everything (including volumes)
```bash
docker-compose down -v --rmi all
```

## Individual Container Commands

### Build Only
```bash
# Backend API
docker build -t sentiment-api .

# Streamlit
docker build -t sentiment-streamlit -f Dockerfile.streamlit .
```

### Run Individual Containers
```bash
# Backend API only
docker run -p 5000:5000 sentiment-api

# Streamlit only
docker run -p 8501:8501 sentiment-streamlit
```

## Configuration

### For Docker Deployment
Replace `Frontend/config.js` with `Frontend/config.docker.js` content:
```javascript
window.API_BASE_URL = '';  // Uses nginx proxy
```

### Environment Variables
Set in `docker-compose.yml` or create `.env` file:
```env
FLASK_ENV=production
```

## Troubleshooting

### Container won't start
```bash
docker-compose logs backend
```

### Port already in use
```bash
# Change ports in docker-compose.yml
ports:
  - "5001:5000"  # Use 5001 instead
```

### Rebuild from scratch
```bash
docker-compose down -v
docker system prune -f
docker-compose up --build
```

## Production Deployment

For production, consider:
1. Use environment variables for secrets
2. Add SSL/TLS with certbot
3. Use Docker secrets for sensitive data
4. Set up proper logging
5. Configure resource limits in docker-compose.yml
