# Deployment Guide

## Production Deployment

### Prerequisites

- Docker & Docker Compose
- 16GB+ RAM
- 100GB+ storage
- NVIDIA GPU (optional, for ML)
- Ubuntu 20.04+ or similar Linux distribution

### Step 1: Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# For GPU support (optional)
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt update && sudo apt install -y nvidia-docker2
sudo systemctl restart docker
```

### Step 2: Clone and Configure

```bash
# Clone repository
git clone <repository-url>
cd TN_police_Hackathon

# Configure environment
cp .env.example .env
nano .env
```

**Important:** Change these values in `.env`:
- `SECRET_KEY` - Generate secure random key
- `JWT_SECRET_KEY` - Generate secure random key
- All database passwords
- `POSTGRES_PASSWORD`
- `MONGO_PASSWORD`
- `REDIS_PASSWORD`

```bash
# Generate secure keys
openssl rand -hex 32
```

### Step 3: SSL/TLS Certificates (Production)

```bash
# Create SSL directory
mkdir -p docker/nginx/ssl

# Option 1: Let's Encrypt (recommended)
sudo apt install certbot
sudo certbot certonly --standalone -d yourdomain.com

# Copy certificates
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem docker/nginx/ssl/cert.pem
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem docker/nginx/ssl/key.pem

# Option 2: Self-signed (development only)
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout docker/nginx/ssl/key.pem \
  -out docker/nginx/ssl/cert.pem
```

### Step 4: Build and Deploy

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Step 5: Initialize Database

```bash
# Database is automatically initialized on first run
# Verify initialization
docker-compose exec postgres psql -U tor_admin -d tor_analysis -c "\dt"
```

### Step 6: Verify Deployment

```bash
# Check backend
curl http://localhost:8000/health

# Check frontend
curl http://localhost:3000

# Check API docs
open http://localhost:8000/docs
```

## Security Hardening

### Firewall Configuration

```bash
# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Enable firewall
sudo ufw enable
```

### Docker Security

```bash
# Run containers as non-root
# Add to docker-compose.yml:
# user: "1000:1000"

# Limit container resources
# Add to docker-compose.yml:
# deploy:
#   resources:
#     limits:
#       cpus: '2'
#       memory: 4G
```

### Database Security

1. **Change default passwords** in `.env`
2. **Enable SSL** for database connections
3. **Restrict network access** to database ports
4. **Regular backups** - see backup section below

## Monitoring

### Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# Database health
docker-compose exec postgres pg_isready

# Redis health
docker-compose exec redis redis-cli ping
```

### Logs

```bash
# All services
docker-compose logs

# Specific service
docker-compose logs backend
docker-compose logs frontend

# Follow logs
docker-compose logs -f
```

### Resource Monitoring

```bash
# Container stats
docker stats

# Disk usage
docker system df
```

## Backup and Recovery

### Database Backup

```bash
# Backup PostgreSQL
docker-compose exec postgres pg_dump -U tor_admin tor_analysis > backup_$(date +%Y%m%d).sql

# Backup MongoDB
docker-compose exec mongodb mongodump --uri="mongodb://tor_admin:password@localhost:27017/tor_forensics" --out=/backup

# Automated backup script
cat > backup.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# PostgreSQL
docker-compose exec postgres pg_dump -U tor_admin tor_analysis > "$BACKUP_DIR/postgres_$DATE.sql"

# MongoDB
docker-compose exec mongodb mongodump --uri="mongodb://tor_admin:password@localhost:27017/tor_forensics" --out="$BACKUP_DIR/mongo_$DATE"

# Compress
tar -czf "$BACKUP_DIR/backup_$DATE.tar.gz" "$BACKUP_DIR/postgres_$DATE.sql" "$BACKUP_DIR/mongo_$DATE"

# Cleanup old backups (keep last 7 days)
find "$BACKUP_DIR" -name "backup_*.tar.gz" -mtime +7 -delete
EOF

chmod +x backup.sh

# Add to crontab (daily at 2 AM)
crontab -e
# Add: 0 2 * * * /path/to/backup.sh
```

### Restore from Backup

```bash
# Restore PostgreSQL
docker-compose exec -T postgres psql -U tor_admin tor_analysis < backup_20241120.sql

# Restore MongoDB
docker-compose exec mongodb mongorestore --uri="mongodb://tor_admin:password@localhost:27017/tor_forensics" /backup/mongo_20241120
```

## Scaling

### Horizontal Scaling

```bash
# Scale backend workers
docker-compose up -d --scale celery_worker=3

# Load balancer configuration (nginx)
# Add multiple backend servers in nginx.conf
```

### Vertical Scaling

Increase resources in `docker-compose.yml`:

```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 8G
```

## Maintenance

### Updates

```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose down
docker-compose build
docker-compose up -d
```

### Cleanup

```bash
# Remove old images
docker image prune -a

# Remove old volumes (WARNING: deletes data)
docker volume prune

# Complete cleanup
docker system prune -a --volumes
```

## Troubleshooting

### Container won't start

```bash
# Check logs
docker-compose logs <service-name>

# Restart service
docker-compose restart <service-name>

# Recreate container
docker-compose up -d --force-recreate <service-name>
```

### Database connection errors

```bash
# Check database is running
docker-compose ps postgres

# Test connection
docker-compose exec postgres psql -U tor_admin -d tor_analysis

# Reset database (WARNING: deletes data)
docker-compose down -v
docker-compose up -d
```

### High memory usage

```bash
# Check container stats
docker stats

# Reduce worker count
docker-compose up -d --scale celery_worker=1

# Increase swap space (Linux)
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

## Support

For issues and support:
- Check logs: `docker-compose logs`
- Review documentation in `/docs`
- Check GitHub issues
