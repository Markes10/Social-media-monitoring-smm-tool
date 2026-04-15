# 📋 SMM Tool - Deployment Checklist

## Pre-Deployment

### Environment Setup
- [ ] Docker Desktop is installed (version 4.x or higher)
- [ ] Docker Compose is available (`docker-compose --version`)
- [ ] System has at least 2GB RAM available
- [ ] System has at least 5GB disk space available
- [ ] All network ports are accessible (3000, 8000, 5432, 6379)

### Configuration
- [ ] Copy `.env.example` to `.env`
- [ ] Edit `.env` with your settings:
  - [ ] Update `SECRET_KEY` to a random secure value
  - [ ] Set `TWITTER_API_KEY` (if using Twitter)
  - [ ] Set `TWITTER_API_SECRET` (if using Twitter)
  - [ ] Set `FACEBOOK_ACCESS_TOKEN` (if using Facebook)
  - [ ] Set `OPENAI_API_KEY` (if using AI features)
  - [ ] Verify `DATABASE_URL` points to `db` service
  - [ ] Verify `REDIS_URL` points to `redis` service
- [ ] Review `POSTGRES_USER` and `POSTGRES_PASSWORD` (change if desired)
- [ ] Review `CORS_ORIGINS` includes your domain/IP

### Code Review
- [ ] Review `backend/main.py` - route loading configured ✅
- [ ] Review `backend/requirements.txt` - dependencies pinned ✅
- [ ] Review `frontend/.env` - API path configuration ✅
- [ ] Review `docker-compose.yml` - all services configured ✅
- [ ] Review `Dockerfile` - multi-stage build correct ✅
- [ ] Review `frontend/Dockerfile` - build and serve configured ✅
- [ ] Review `frontend/nginx.conf` - routing configured ✅

---

## Deployment Steps

### Step 1: Initial Setup
```bash
# Navigate to project directory
cd Social-media-monitoring-smm-tool-main

# Verify Docker installation
docker --version
docker-compose --version

# Verify files exist
ls docker-compose.yml
ls Dockerfile
ls frontend/Dockerfile
```
- [ ] All commands executed successfully
- [ ] Docker version is 20.x or higher
- [ ] Docker Compose version is 2.x or higher

### Step 2: Configuration
```bash
# Create .env file
cp .env.example .env

# Edit configuration
# Edit .env with your API keys and settings
```
- [ ] `.env` file created
- [ ] All API keys filled in (or marked as optional)
- [ ] Database URL is correct
- [ ] Redis URL is correct

### Step 3: Build Docker Images
```bash
# Option A: Automated Script
deploy.bat          # Windows
./deploy.sh         # Linux/Mac

# Option B: Manual Build
docker-compose build
```
- [ ] Build completed without errors
- [ ] All 4 images built successfully:
  - [ ] `...social-media-monitoring-smm-tool-main-api`
  - [ ] `...social-media-monitoring-smm-tool-main-frontend`
  - [ ] `postgres:15-alpine`
  - [ ] `redis:7-alpine`
- [ ] Total image size is reasonable (~1.5GB)

### Step 4: Start Services
```bash
# Start all services
docker-compose up -d

# Wait for services to be ready (30-60 seconds)
```
- [ ] All containers started and running
- [ ] No container restarts or errors
- [ ] Services ready (check with `docker-compose ps`)

### Step 5: Verify Services
```bash
# Check all services are running
docker-compose ps

# Check health
curl http://localhost:8000/health
curl http://localhost:3000 -I
docker-compose exec redis redis-cli ping
docker-compose exec db pg_isready -U smmuser
```
- [ ] All 4 services show as `Up`
- [ ] API returns: `{"status": "healthy", ...}`
- [ ] Frontend responds with HTTP 200-399
- [ ] Redis responds with: `PONG`
- [ ] Database responds with: `accepting connections`

---

## Post-Deployment

### Access Services
- [ ] Open http://localhost:3000 in browser
  - [ ] Frontend loads without errors
  - [ ] Console (F12) shows no JavaScript errors
- [ ] Open http://localhost:8000/api/docs
  - [ ] Swagger UI loads
  - [ ] Can see all routes listed
- [ ] Open http://localhost:8000/health
  - [ ] Returns JSON health status

### Test Core Features
- [ ] Database: `docker-compose exec db psql -U smmuser -d smm_db`
  - [ ] Can list tables: `\dt`
  - [ ] Can see agencies table: `SELECT COUNT(*) FROM agencies;`
- [ ] API endpoints:
  - [ ] GET `/api/analytics/summary` returns data
  - [ ] GET `/sentiment/analyze` accepts text input
  - [ ] POST `/auth/register` creates user
- [ ] Frontend:
  - [ ] Can navigate to all dashboard pages
  - [ ] Charts display without errors
  - [ ] API calls return data (not 404/500)

### Monitor Operations
- [ ] Set up log monitoring
  - [ ] `docker-compose logs -f` shows normal operation
  - [ ] No repeated error messages
  - [ ] No memory/CPU warnings
- [ ] Check resource usage
  - [ ] CPU usage: < 50%
  - [ ] Memory usage: < 2GB
  - [ ] Disk usage: < 10GB

---

## Production Deployment (if applicable)

### Security Hardening
- [ ] Change `SECRET_KEY` to cryptographically secure random value
- [ ] Change `POSTGRES_PASSWORD` from default
- [ ] Remove debug mode: `DEBUG=False`
- [ ] Set `LOG_LEVEL=WARN` (or INFO for security logs)
- [ ] Enable HTTPS/SSL certificates
- [ ] Configure firewall rules:
  - [ ] Block port 5432 (database) from outside
  - [ ] Block port 6379 (redis) from outside
  - [ ] Allow only port 80 and 443 (HTTP/HTTPS)
- [ ] Set up security headers in Nginx
- [ ] Enable CORS restrictions (specific domains only)

### Backup & Recovery
- [ ] Create database backup strategy
  - [ ] Daily backups: `docker-compose exec -T db pg_dump -U smmuser smm_db > backup.sql`
  - [ ] Store backups offsite
  - [ ] Test restore procedure: `docker-compose exec -T db psql -U smmuser smm_db < backup.sql`
- [ ] Create volume backup strategy
  - [ ] Backup PostgreSQL data volume
  - [ ] Verify backup integrity regularly

### Monitoring & Alerts
- [ ] Set up application monitoring
  - [ ] Monitor API response times
  - [ ] Monitor error rates
  - [ ] Monitor database size
  - [ ] Monitor disk space
- [ ] Set up alerting
  - [ ] CPU > 80%
  - [ ] Memory > 90%
  - [ ] Disk > 90%
  - [ ] API down/ unhealthy
  - [ ] Database down/connection errors
- [ ] Set up centralized logging
  - [ ] Aggregate logs from all services
  - [ ] Set up log search and analysis
  - [ ] Archive logs for compliance

### Performance Tuning
- [ ] Database optimization
  - [ ] Create indexes on frequently searched columns
  - [ ] Run vacuum: `docker-compose exec db psql -U smmuser -d smm_db -c "VACUUM;"`
  - [ ] Analyze explain plans for slow queries
- [ ] Redis optimization
  - [ ] Configure persistence (RDB or AOF)
  - [ ] Set up max-memory policy
  - [ ] Monitor Key eviction
- [ ] API optimization
  - [ ] Monitor response times per endpoint
  - [ ] Add caching for expensive queries
  - [ ] Profile slow endpoints

---

## Troubleshooting

### Services Won't Start
- [ ] Check Docker daemon running: `docker ps`
- [ ] Check logs: `docker-compose logs`
- [ ] Verify port availability: `netstat -ano` (Windows)
- [ ] Clear dangling containers: `docker system prune`

### Database Connection Issues
- [ ] Wait 30+ seconds on first run
- [ ] Verify DATABASE_URL in .env
- [ ] Check database logs: `docker-compose logs db`
- [ ] Verify network connectivity: `docker network ls`

### API Not Responding
- [ ] Check API logs: `docker-compose logs api`
- [ ] Verify port 8000 not in use
- [ ] Test health: `curl http://localhost:8000/health`
- [ ] Check memory: `docker stats api`

### Frontend Error (Blank Page)
- [ ] Check browser console (F12)
- [ ] Verify API URL in browser console
- [ ] Clear browser cache (Ctrl+Shift+Delete)
- [ ] Check frontend logs: `docker-compose logs frontend`
- [ ] Test API directly: `curl http://localhost:8000/api/posts`

---

## Rollback Plan

If deployment fails:

1. Stop all containers: `docker-compose down`
2. Restore database from backup: `docker-compose exec -T db psql -U smmuser smm_db < backup.sql`
3. Check logs for root cause: `docker-compose logs`
4. Fix configuration in `.env`
5. Rebuild: `docker-compose build --no-cache`
6. Restart: `docker-compose up -d`

---

## Success Criteria

The deployment is successful when:

✅ All 4 services running without errors
✅ API health check returns 200 OK
✅ Frontend loads at http://localhost:3000
✅ Can access API docs at http://localhost:8000/api/docs
✅ Database contains initialized tables
✅ Redis accepting connections
✅ Logs show no critical errors
✅ Response times are acceptable (< 1 second for most endpoints)
✅ Memory usage stable (< 2GB)
✅ CPU usage stable (< 50%)

---

## Keep Your Deployment Healthy

### Weekly Checks
- [ ] Review application logs for errors
- [ ] Monitor database size
- [ ] Verify backups are being created
- [ ] Test actual features (post scheduling, sentiment analysis, etc.)

### Monthly Checks
- [ ] Run database cleanup: `VACUUM; ANALYZE;`
- [ ] Review and delete old logs
- [ ] Update dependencies (for security patches)
- [ ] Test backup/restore procedure
- [ ] Review performance metrics

### Quarterly Checks
- [ ] Update Docker images to latest versions
- [ ] Review security settings
- [ ] Load test the system
- [ ] Update API keys and credentials if needed
- [ ] Review and update documentation

---

**Last Updated:** February 2026
**Version:** 1.0.0

---

For help: Check DEPLOYMENT.md, QUICKSTART.md, or API docs at http://localhost:8000/api/docs
