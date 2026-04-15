# Social Media Monitoring Tool - Quick Start Guide

## 🚀 Quick Deploy (Recommended)

### Windows
```bash
# Navigate to project directory
cd path/to/Social-media-monitoring-smm-tool-main

# Run deployment script
deploy.bat
```

### Linux/Mac
```bash
# Navigate to project directory
cd path/to/Social-media-monitoring-smm-tool-main

# Run deployment script
chmod +x deploy.sh
./deploy.sh
```

---

## 🐳 Using Make (Unix/Linux/Mac/WSL)

If you have `make` installed:

```bash
# View all available commands
make help

# Quick start
make build
make up
make logs

# Check health
make health

# Access database
make db-shell

# View API logs
make logs-api
```

---

## 🐳 Manual Docker Commands

### Start Services
```bash
docker-compose up -d
```

### View Logs
```bash
docker-compose logs -f              # All services
docker-compose logs -f api          # Just API
docker-compose logs -f frontend     # Just frontend
```

### Access Services
```bash
# Frontend Dashboard
curl http://localhost:3000

# API Health
curl http://localhost:8000/health

# API Docs
curl http://localhost:8000/api/docs

# Database
docker-compose exec db psql -U smmuser -d smm_db
```

### Stop Services
```bash
docker-compose down
```

---

## 📱 Access Points

| Service | URL |
|---------|-----|
| **Frontend** | http://localhost:3000 |
| **API** | http://localhost:8000 |
| **API Docs** | http://localhost:8000/api/docs |
| **Database** | localhost:5432 |
| **Redis** | localhost:6379 |

---

## 🔧 Configuration

### Update API Keys

Edit `.env` file before deploying:

```bash
TWITTER_API_KEY=your_key_here
TWITTER_API_SECRET=your_secret_here
FACEBOOK_ACCESS_TOKEN=your_token_here
OPENAI_API_KEY=your_key_here
```

### Change Database Credentials

Edit `.env` file:

```bash
POSTGRES_USER=myuser
POSTGRES_PASSWORD=mypassword
POSTGRES_DB=mydb
```

---

## 🧪 Development Mode

With hot reload (changes reflected without rebuild):

```bash
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

Or if using Make:

```bash
make dev
```

---

## 🗄️ Database Management

### Backup Database
```bash
docker-compose exec -T db pg_dump -U smmuser smm_db > backup.sql
```

### Restore Database
```bash
docker-compose exec -T db psql -U smmuser smm_db < backup.sql
```

### Access Database Shell
```bash
docker-compose exec db psql -U smmuser -d smm_db
```

### Reset Database
```bash
docker-compose down -v  # Remove volumes
docker-compose up -d    # Recreate
```

---

## 📊 Monitoring

### Check Service Status
```bash
docker-compose ps
```

### Check Health
```bash
curl http://localhost:8000/health
docker-compose exec redis redis-cli ping
docker-compose exec db pg_isready -U smmuser
```

### View Logs with Timestamps
```bash
docker-compose logs -f --timestamps
```

---

## 🐛 Troubleshooting

### Services Won't Start
```bash
# Check logs
docker-compose logs

# Ensure ports are free
netstat -ano | findstr :3000  # Windows
lsof -i :3000                 # Mac/Linux

# Check Docker daemon
docker ps
```

### Out of Disk Space
```bash
# Clean up unused images/containers
docker system prune -a

# Remove volumes
docker volume prune
```

### Permission Denied Errors
```bash
# On Linux, add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

### Can't Connect to Database
```bash
# Check database logs
docker-compose logs db

# Verify connection string in .env
# Should be: postgresql://smmuser:smmpassword@db:5432/smm_db
```

---

## 📚 Resources

- **Full Setup Guide**: See `SETUP.md`
- **Deployment Guide**: See `DEPLOYMENT.md`  
- **API Documentation**: http://localhost:8000/api/docs
- **Project README**: See `README.md`

---

## ⚡ Performance Tips

### Increase Resources
Edit `docker-compose.yml`:
```yaml
deploy:
  resources:
    limits:
      cpus: '2'
      memory: 2G
```

### Database Indexing
```bash
docker-compose exec db psql -U smmuser -d smm_db
# Inside psql:
CREATE INDEX idx_posts_sentiment ON social_media_posts(sentiment);
CREATE INDEX idx_posts_timestamp ON social_media_posts(timestamp);
```

### Redis Commands
```bash
docker-compose exec redis redis-cli
> INFO
> DBSIZE
> FLUSHDB
```

---

## 🚀 Production Deployment Checklist

- [ ] Change `.env` SECRET_KEY to random value
- [ ] Update all API credentials
- [ ] Change default database password
- [ ] Enable HTTPS/SSL
- [ ] Set up proper backups
- [ ] Configure monitoring
- [ ] Set up logging aggregation
- [ ] Configure firewall rules
- [ ] Set resource limits
- [ ] Test disaster recovery

---

**Ready to go!** 🎉

For more details, check the full documentation.
