#!/usr/bin/env python3
"""
CampaignIQ Production Deployment Script
======================================
Automated deployment and configuration for production environment
"""

import os
import subprocess
import sys
import json
import logging
from datetime import datetime
import shutil

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ProductionDeployer:
    """Handles production deployment of CampaignIQ"""
    
    def __init__(self, project_path="/Users/evertondennis/Desktop/W 2"):
        self.project_path = project_path
        self.deployment_config = {
            "app_name": "campaigniq",
            "domain": "campaigniq.com",  # Update with your domain
            "environment": "production",
            "python_version": "3.11",
            "node_version": "18"
        }
    
    def check_prerequisites(self):
        """Check if all prerequisites are installed"""
        logger.info("🔍 Checking prerequisites...")
        
        prerequisites = {
            "python3": "python3 --version",
            "pip3": "pip3 --version",
            "git": "git --version",
            "docker": "docker --version",
            "node": "node --version",
            "npm": "npm --version"
        }
        
        missing = []
        for tool, command in prerequisites.items():
            try:
                result = subprocess.run(command.split(), capture_output=True, text=True)
                if result.returncode == 0:
                    logger.info(f"✅ {tool}: {result.stdout.strip()}")
                else:
                    missing.append(tool)
            except FileNotFoundError:
                missing.append(tool)
        
        if missing:
            logger.error(f"❌ Missing prerequisites: {', '.join(missing)}")
            return False
        
        logger.info("✅ All prerequisites satisfied!")
        return True
    
    def setup_environment(self):
        """Set up production environment variables"""
        logger.info("🔧 Setting up environment variables...")
        
        env_template = """# CampaignIQ Production Environment Variables
# Copy this to .env and update with your actual values

# Database
DATABASE_URL=sqlite:///./campaigniq_production.db

# Security
SECRET_KEY=your-super-secret-key-here-change-this
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Stripe Configuration
STRIPE_SECRET_KEY=sk_live_...  # Replace with live key
STRIPE_PUBLISHABLE_KEY=pk_live_...  # Replace with live key
STRIPE_WEBHOOK_SECRET=whsec_...  # Replace with webhook secret

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# Email Configuration (SendGrid)
SENDGRID_API_KEY=SG...
FROM_EMAIL=noreply@campaigniq.com

# Monitoring
SENTRY_DSN=https://...@sentry.io/...
NEW_RELIC_LICENSE_KEY=...

# Social Media APIs (Optional)
TWITTER_API_KEY=...
TWITTER_API_SECRET=...
FACEBOOK_APP_ID=...
FACEBOOK_APP_SECRET=...

# Production Settings
ENVIRONMENT=production
DEBUG=False
ALLOWED_HOSTS=campaigniq.com,www.campaigniq.com
CORS_ORIGINS=https://campaigniq.com,https://www.campaigniq.com

# SSL/TLS
SSL_CERT_PATH=/etc/ssl/certs/campaigniq.pem
SSL_KEY_PATH=/etc/ssl/private/campaigniq.key

# Logging
LOG_LEVEL=INFO
LOG_FILE=/var/log/campaigniq/app.log

# Performance
WORKERS=4
MAX_CONNECTIONS=1000
TIMEOUT=30
"""
        
        env_file = os.path.join(self.project_path, ".env.production")
        with open(env_file, "w") as f:
            f.write(env_template)
        
        logger.info(f"✅ Environment template created: {env_file}")
        logger.info("⚠️  Please update .env.production with your actual values!")
        
        return env_file
    
    def create_docker_config(self):
        """Create Docker configuration files"""
        logger.info("🐳 Creating Docker configuration...")
        
        # Dockerfile
        dockerfile_content = """FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    g++ \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements_enhanced.txt .
RUN pip install --no-cache-dir -r requirements_enhanced.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd --create-home --shell /bin/bash app \\
    && chown -R app:app /app
USER app

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["gunicorn", "campaigniq_backend:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
"""
        
        dockerfile_path = os.path.join(self.project_path, "Dockerfile")
        with open(dockerfile_path, "w") as f:
            f.write(dockerfile_content)
        
        # Docker Compose
        docker_compose_content = """version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///./campaigniq_production.db
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - redis
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped
    command: redis-server --appendonly yes

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/ssl
      - ./static:/var/www/static
    depends_on:
      - app
    restart: unless-stopped

volumes:
  redis_data:
"""
        
        compose_path = os.path.join(self.project_path, "docker-compose.yml")
        with open(compose_path, "w") as f:
            f.write(docker_compose_content)
        
        logger.info("✅ Docker configuration created!")
        return dockerfile_path, compose_path
    
    def create_nginx_config(self):
        """Create Nginx configuration for reverse proxy"""
        logger.info("🌐 Creating Nginx configuration...")
        
        nginx_config = """events {
    worker_connections 1024;
}

http {
    upstream app {
        server app:8000;
    }

    server {
        listen 80;
        server_name campaigniq.com www.campaigniq.com;
        
        # Redirect HTTP to HTTPS
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name campaigniq.com www.campaigniq.com;

        # SSL Configuration
        ssl_certificate /etc/ssl/campaigniq.pem;
        ssl_certificate_key /etc/ssl/campaigniq.key;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
        ssl_prefer_server_ciphers off;

        # Security Headers
        add_header X-Frame-Options DENY;
        add_header X-Content-Type-Options nosniff;
        add_header X-XSS-Protection "1; mode=block";
        add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload";

        # Static files
        location /static/ {
            alias /var/www/static/;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }

        # API endpoints
        location / {
            proxy_pass http://app;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # WebSocket support
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            
            # Timeouts
            proxy_connect_timeout 60s;
            proxy_send_timeout 60s;
            proxy_read_timeout 60s;
        }

        # Rate limiting
        limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://app;
        }
    }
}
"""
        
        nginx_path = os.path.join(self.project_path, "nginx.conf")
        with open(nginx_path, "w") as f:
            f.write(nginx_config)
        
        logger.info("✅ Nginx configuration created!")
        return nginx_path
    
    def create_systemd_service(self):
        """Create systemd service file for production deployment"""
        logger.info("⚙️ Creating systemd service...")
        
        service_content = f"""[Unit]
Description=CampaignIQ Political Intelligence Platform
After=network.target

[Service]
Type=exec
User=campaigniq
Group=campaigniq
WorkingDirectory={self.project_path}
Environment=PATH={self.project_path}/venv/bin
ExecStart={self.project_path}/venv/bin/gunicorn campaigniq_backend:app --bind 0.0.0.0:8000 --workers 4
ExecReload=/bin/kill -s HUP $MAINPID
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
"""
        
        service_path = os.path.join(self.project_path, "campaigniq.service")
        with open(service_path, "w") as f:
            f.write(service_content)
        
        logger.info("✅ Systemd service created!")
        logger.info("📋 To install: sudo cp campaigniq.service /etc/systemd/system/")
        return service_path
    
    def create_monitoring_config(self):
        """Create monitoring and alerting configuration"""
        logger.info("📊 Creating monitoring configuration...")
        
        # Prometheus configuration
        prometheus_config = """global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'campaigniq'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics'
    scrape_interval: 5s

  - job_name: 'redis'
    static_configs:
      - targets: ['localhost:6379']

  - job_name: 'nginx'
    static_configs:
      - targets: ['localhost:80']
"""
        
        prometheus_path = os.path.join(self.project_path, "prometheus.yml")
        with open(prometheus_path, "w") as f:
            f.write(prometheus_config)
        
        # Health check script
        health_check_script = """#!/bin/bash
# CampaignIQ Health Check Script

API_URL="http://localhost:8000/health"
SLACK_WEBHOOK="https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK"

# Check API health
response=$(curl -s -o /dev/null -w "%{http_code}" $API_URL)

if [ $response -ne 200 ]; then
    echo "❌ CampaignIQ API is down! Status code: $response"
    
    # Send Slack notification
    curl -X POST -H 'Content-type: application/json' \\
        --data '{"text":"🚨 CampaignIQ API is down! Status code: '$response'"}' \\
        $SLACK_WEBHOOK
    
    exit 1
else
    echo "✅ CampaignIQ API is healthy"
    exit 0
fi
"""
        
        health_check_path = os.path.join(self.project_path, "health_check.sh")
        with open(health_check_path, "w") as f:
            f.write(health_check_script)
        
        os.chmod(health_check_path, 0o755)
        
        logger.info("✅ Monitoring configuration created!")
        return prometheus_path, health_check_path
    
    def create_backup_script(self):
        """Create automated backup script"""
        logger.info("💾 Creating backup script...")
        
        backup_script = f"""#!/bin/bash
# CampaignIQ Automated Backup Script

BACKUP_DIR="/var/backups/campaigniq"
PROJECT_DIR="{self.project_path}"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="campaigniq_backup_$DATE"

# Create backup directory
mkdir -p $BACKUP_DIR

# Database backup
echo "📦 Backing up database..."
cp $PROJECT_DIR/campaigniq.db $BACKUP_DIR/$BACKUP_NAME.db

# Application backup
echo "📦 Backing up application files..."
tar -czf $BACKUP_DIR/$BACKUP_NAME.tar.gz \\
    --exclude='__pycache__' \\
    --exclude='*.pyc' \\
    --exclude='.git' \\
    --exclude='logs' \\
    --exclude='venv' \\
    $PROJECT_DIR

# Upload to cloud storage (AWS S3 example)
if command -v aws &> /dev/null; then
    echo "☁️ Uploading to S3..."
    aws s3 cp $BACKUP_DIR/$BACKUP_NAME.db s3://campaigniq-backups/database/
    aws s3 cp $BACKUP_DIR/$BACKUP_NAME.tar.gz s3://campaigniq-backups/application/
fi

# Clean up old backups (keep last 7 days)
find $BACKUP_DIR -name "campaigniq_backup_*" -mtime +7 -delete

echo "✅ Backup completed: $BACKUP_NAME"
"""
        
        backup_path = os.path.join(self.project_path, "backup.sh")
        with open(backup_path, "w") as f:
            f.write(backup_script)
        
        os.chmod(backup_path, 0o755)
        
        logger.info("✅ Backup script created!")
        logger.info("📅 Add to crontab: 0 2 * * * /path/to/backup.sh")
        return backup_path
    
    def generate_deployment_guide(self):
        """Generate comprehensive deployment guide"""
        logger.info("📚 Generating deployment guide...")
        
        guide_content = """# 🚀 CampaignIQ Production Deployment Guide

## 📋 Prerequisites

### System Requirements
- Ubuntu 20.04+ or CentOS 8+
- Python 3.11+
- Docker & Docker Compose
- Nginx
- Redis
- SSL Certificate

### Domain & DNS
- Domain name registered
- DNS A record pointing to server IP
- SSL certificate (Let's Encrypt recommended)

## 🔧 Deployment Steps

### 1. Server Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3 python3-pip python3-venv nginx redis-server docker.io docker-compose

# Create application user
sudo useradd -m -s /bin/bash campaigniq
sudo usermod -aG docker campaigniq
```

### 2. Application Deployment
```bash
# Clone repository
git clone https://github.com/yourusername/campaigniq.git
cd campaigniq

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements_enhanced.txt

# Set up environment
cp .env.production .env
# Edit .env with your actual values

# Upgrade database
python3 database_upgrade.py

# Test application
python3 campaigniq_backend.py
```

### 3. Docker Deployment (Recommended)
```bash
# Build and run with Docker Compose
docker-compose up -d

# Check status
docker-compose ps
docker-compose logs app
```

### 4. Nginx Configuration
```bash
# Copy nginx configuration
sudo cp nginx.conf /etc/nginx/sites-available/campaigniq
sudo ln -s /etc/nginx/sites-available/campaigniq /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default

# Test configuration
sudo nginx -t

# Restart nginx
sudo systemctl restart nginx
```

### 5. SSL Certificate (Let's Encrypt)
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d campaigniq.com -d www.campaigniq.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### 6. Monitoring Setup
```bash
# Install Prometheus
wget https://github.com/prometheus/prometheus/releases/download/v2.40.0/prometheus-2.40.0.linux-amd64.tar.gz
tar xvfz prometheus-*.tar.gz
sudo mv prometheus-2.40.0.linux-amd64 /opt/prometheus

# Copy configuration
sudo cp prometheus.yml /opt/prometheus/

# Create systemd service
sudo systemctl enable prometheus
sudo systemctl start prometheus
```

### 7. Backup Configuration
```bash
# Set up automated backups
sudo cp backup.sh /usr/local/bin/
sudo chmod +x /usr/local/bin/backup.sh

# Add to crontab
sudo crontab -e
# Add: 0 2 * * * /usr/local/bin/backup.sh
```

## 🔐 Security Checklist

- [ ] SSL certificate installed and configured
- [ ] Firewall configured (UFW recommended)
- [ ] SSH key-based authentication
- [ ] Regular security updates
- [ ] Database backups automated
- [ ] Monitoring and alerting configured
- [ ] Rate limiting enabled
- [ ] CORS properly configured
- [ ] Environment variables secured
- [ ] Log rotation configured

## 📊 Performance Optimization

### Database Optimization
```sql
-- Add indexes for better performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_campaigns_user ON campaigns(owner_id);
CREATE INDEX idx_analytics_timestamp ON campaign_analytics(timestamp);
```

### Caching Strategy
- Redis for session storage
- Application-level caching for API responses
- CDN for static assets
- Database query caching

### Load Balancing
```nginx
upstream app_servers {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
    server 127.0.0.1:8003;
}
```

## 🚨 Troubleshooting

### Common Issues
1. **Database connection errors**: Check DATABASE_URL in .env
2. **Stripe webhook failures**: Verify STRIPE_WEBHOOK_SECRET
3. **High memory usage**: Increase server resources or optimize queries
4. **SSL certificate errors**: Check certificate validity and nginx config

### Log Locations
- Application logs: `/var/log/campaigniq/app.log`
- Nginx logs: `/var/log/nginx/access.log`, `/var/log/nginx/error.log`
- System logs: `journalctl -u campaigniq`

### Health Checks
```bash
# API health
curl -f http://localhost:8000/health

# Database connectivity
python3 -c "from campaigniq_backend import engine; print(engine.execute('SELECT 1').scalar())"

# Redis connectivity
redis-cli ping
```

## 📈 Scaling Considerations

### Horizontal Scaling
- Load balancer (HAProxy/Nginx)
- Multiple application instances
- Database read replicas
- Redis clustering

### Vertical Scaling
- Increase server resources
- Optimize database queries
- Implement caching layers
- Use CDN for static content

## 🎯 Success Metrics

### Technical KPIs
- Response time < 500ms
- Uptime > 99.9%
- Error rate < 1%
- Database query time < 100ms

### Business KPIs
- User registration rate
- API usage growth
- Subscription conversion
- Customer satisfaction

## 📞 Support

For deployment support:
- Documentation: https://docs.campaigniq.com
- Support email: support@campaigniq.com
- GitHub Issues: https://github.com/yourusername/campaigniq/issues

---

🎉 **Congratulations! Your CampaignIQ platform is now production-ready!**
"""
        
        guide_path = os.path.join(self.project_path, "DEPLOYMENT_GUIDE.md")
        with open(guide_path, "w") as f:
            f.write(guide_content)
        
        logger.info("✅ Deployment guide created!")
        return guide_path
    
    def run_deployment(self):
        """Run complete deployment setup"""
        logger.info("🚀 Starting CampaignIQ production deployment setup...")
        
        try:
            # Check prerequisites
            if not self.check_prerequisites():
                logger.error("❌ Prerequisites not met. Please install missing tools.")
                return False
            
            # Create all configuration files
            env_file = self.setup_environment()
            dockerfile, compose_file = self.create_docker_config()
            nginx_config = self.create_nginx_config()
            service_file = self.create_systemd_service()
            prometheus_config, health_check = self.create_monitoring_config()
            backup_script = self.create_backup_script()
            deployment_guide = self.generate_deployment_guide()
            
            logger.info("✅ Production deployment setup completed!")
            logger.info("\n📋 Files Created:")
            logger.info(f"   • Environment: {env_file}")
            logger.info(f"   • Docker: {dockerfile}, {compose_file}")
            logger.info(f"   • Nginx: {nginx_config}")
            logger.info(f"   • Service: {service_file}")
            logger.info(f"   • Monitoring: {prometheus_config}, {health_check}")
            logger.info(f"   • Backup: {backup_script}")
            logger.info(f"   • Guide: {deployment_guide}")
            
            logger.info("\n🎯 Next Steps:")
            logger.info("   1. Update .env.production with your actual values")
            logger.info("   2. Set up your domain and SSL certificate")
            logger.info("   3. Run: docker-compose up -d")
            logger.info("   4. Configure monitoring and backups")
            logger.info("   5. Read DEPLOYMENT_GUIDE.md for detailed instructions")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Deployment setup failed: {e}")
            return False

if __name__ == "__main__":
    deployer = ProductionDeployer()
    success = deployer.run_deployment()
    
    if success:
        print("\n🎉 CampaignIQ is ready for production deployment!")
        print("📚 Check DEPLOYMENT_GUIDE.md for complete instructions")
    else:
        print("\n❌ Deployment setup failed!")
        sys.exit(1)
