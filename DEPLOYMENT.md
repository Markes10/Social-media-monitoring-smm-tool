# Social Media Monitoring (SMM) Tool - Docker Deployment Guide

This guide will help you deploy the complete Social Media Monitoring Tool using Docker.

## Prerequisites

- **Docker**: [Install Docker](https://www.docker.com/products/docker-desktop)
- **Docker Compose**: Usually included with Docker Desktop
- **For Windows Users**: Windows 10/11 with WSL 2 enabled (recommended)

## Quick Start (Recommended)

### Windows Users

1. **Navigate to the project directory**
   ```bash
   cd path/to/Social-media-monitoring-smm-tool-main
   ```

2. **Run the deployment script**
   ```bash
   deploy.bat
   ```
   This will automatically build and start all services.

### Linux/Mac Users

1. **Navigate to the project directory**
   ```bash
   cd path/to/Social-media-monitoring-smm-tool-main
   ```

2. **Run the deployment script**
   ```bash
   chmod +x deploy.sh
   ./deploy.sh
   ```

## Manual Deployment Steps

If you prefer manual control:

### Step 1: Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit the `.env` file and add your API credentials:
   ```bash
   # Edit these with your actual API keys
   TWITTER_API_KEY=your_key_here
   TWITTER_API_SECRET=your_secret_here
   FACEBOOK_ACCESS_TOKEN=your_token_here
   OPENAI_API_KEY=your_key_here
   SECRET_KEY=change-this-to-something-secure
   ```

### Step 2: Build Docker Images

```bash
docker-compose build
```

Or for a fresh build:
```bash
docker-compose build --no-cache
```

### Step 3: Start Services

```bash
docker-compose up -d
```

### Step 4: Initialize Database

The database will be automatically initialized on first startup.

### Step 5: Verify Services

Check that all services are running:

```bash
docker-compose ps
```

You should see:
- ✅ **db** (PostgreSQL)
- ✅ **redis** (Redis)
- ✅ **api** (FastAPI Backend)
- ✅ **frontend** (React Frontend)

### Step 6: Access the Application

🎉 **Your app is ready! Open in browser:**

| Service | URL |
|---------|-----|
| **Frontend Dashboard** | http://localhost:3000 |
| **API Server** | http://localhost:8000 |
| **API Documentation** | http://localhost:8000/api/docs |
| **PostgreSQL** | localhost:5432 |
| **Redis** | localhost:6379 |

---

## Services Overview

### 🗄️ PostgreSQL Database
- **Port**: 5432
- **Username**: smmuser
- **Password**: smmpassword
- **Database**: smm_db

### 📊 Redis Cache
- **Port**: 6379
- **Purpose**: Caching and background job queue

### 🔌 FastAPI Backend
- **Port**: 8000
- **Purpose**: Core API endpoints for all features

### 💻 React Frontend
- **Port**: 3000
- **Purpose**: Web dashboard UI

---

## Common Operations

### View Logs

View all services:
```bash
docker-compose logs -f
```

View specific service:
```bash
docker-compose logs -f api
docker-compose logs -f frontend
```

### Stop Services

```bash
docker-compose down
```

Stop without removing data:
```bash
docker-compose stop
```

### Restart Services

```bash
docker-compose restart
```

Restart specific service:
```bash
docker-compose restart api
```

### Rebuild After Code Changes

```bash
docker-compose build --no-cache api  # For backend changes
docker-compose build --no-cache frontend  # For frontend changes
docker-compose up -d
```

### Access Database

Connect to PostgreSQL:
```bash
docker-compose exec db psql -U smmuser -d smm_db
```

### Execute Commands in Containers

Run backend commands:
```bash
docker-compose exec api python -m backend.main
```

Access frontend container:
```bash
docker-compose exec frontend sh
```

---

## Troubleshooting

### Services Won't Start

1. **Check Docker daemon is running**
   ```bash
   docker ps
   ```

2. **Check logs for errors**
   ```bash
   docker-compose logs
   ```

3. **Ensure ports are not in use**
   ```bash
   # Windows
   netstat -ano | findstr :3000
   netstat -ano | findstr :8000
   
   # Linux/Mac
   lsof -i :3000
   lsof -i :8000
   ```

### Database Connection Issues

1. **Wait for database to be ready**
   ```bash
   docker-compose logs db
   ```

2. **Verify database URL in .env**
   ```
   DATABASE_URL=postgresql://smmuser:smmpassword@db:5432/smm_db
   ```

### API Not Responding

1. **Check API health**
   ```bash
   curl http://localhost:8000/health
   ```

2. **Check API logs**
   ```bash
   docker-compose logs -f api
   ```

### Frontend Not Loading

1. **Check frontend logs**
   ```bash
   docker-compose logs -f frontend
   ```

2. **Clear browser cache (Ctrl+Shift+Delete)**

3. **Verify API connectivity** by checking browser console (F12)

---

## Performance Tuning

### Increase Resources (Optional)

Edit `docker-compose.yml` to add resource limits:

```yaml
services:
  api:
    # ... other config ...
    deploy:
      resources:
        limits:
          cpus: '1'
          memory: 1024M
        reservations:
          cpus: '0.5'
          memory: 512M
```

### Database Optimization

```bash
docker-compose exec db psql -U smmuser -d smm_db -c "VACUUM;"
docker-compose exec db psql -U smmuser -d smm_db -c "ANALYZE;"
```

---

## Security Recommendations

⚠️ **For Production Deployment:**

1. **Change default credentials**
   - Edit `.env` with strong passwords
   - Use environment-specific configurations

2. **Update SECRET_KEY**
   ```bash
   # Generate a secure key
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

3. **Enable HTTPS**
   - Use Let's Encrypt with Nginx
   - Configure SSL certificates

4. **Setup Firewall**
   - Restrict port access
   - Only expose necessary ports

5. **Regular Backups**
   ```bash
   docker-compose exec db pg_dump -U smmuser smm_db > backup.sql
   ```

6. **Monitor Logs**
   - Set up log aggregation
   - Monitor for errors and suspicious activity

---

## Backup and Restore

### Backup Database

```bash
docker-compose exec -T db pg_dump -U smmuser smm_db > smm_db_backup.sql
```

### Restore Database

```bash
docker-compose exec -T db psql -U smmuser smm_db < smm_db_backup.sql
```

### Backup Volumes

```bash
docker run --rm -v pgdata:/data -v $(pwd):/backup \
  alpine tar czf /backup/pgdata_backup.tar.gz -C / data
```

---

## API Key Configuration

### Twitter API

1. Go to [Twitter Developer Portal](https://developer.twitter.com/)
2. Create an app and get credentials
3. Update `.env`:
   ```
   TWITTER_API_KEY=your_key
   TWITTER_API_SECRET=your_secret
   TWITTER_ACCESS_TOKEN=your_token
   TWITTER_ACCESS_SECRET=your_token_secret
   ```

### Facebook API

1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Create an app and get access token
3. Update `.env`:
   ```
   FACEBOOK_ACCESS_TOKEN=your_token
   ```

### OpenAI API

1. Go to [OpenAI API](https://platform.openai.com/)
2. Create an account and get API key
3. Update `.env`:
   ```
   OPENAI_API_KEY=your_key
   ```

---

## Next Steps

✅ **Deployment Complete!** 

1. **Access the Dashboard**: http://localhost:3000
2. **Read API Docs**: http://localhost:8000/api/docs
3. **Configure API Keys** in `.env`
4. **Start Monitoring** your social media!

---

## Support & Documentation

- **API Documentation**: http://localhost:8000/api/docs
- **GitHub Issues**: [Report Issues](https://github.com/your-repo/issues)
- **Setup Guide**: See `SETUP.md` for detailed setup instructions
- **README**: See `README.md` for feature overview

---

**Last Updated**: February 2026
