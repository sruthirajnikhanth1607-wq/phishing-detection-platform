# Deployment Guide

This guide covers deploying the Phishing Detection Platform to production environments.

## Deployment Options

### Option 1: Vercel (Frontend) + Render (Backend) [Recommended]

**Pros**: Free tier available, easy setup, automatic deployments
**Best for**: MVPs, portfolios, demos

### Option 2: Docker Containers

**Pros**: Consistent environments, easy scaling
**Best for**: Production deployments, enterprise

### Option 3: Traditional VPS

**Pros**: Full control, cost-effective at scale
**Best for**: Custom requirements

---

## Option 1: Vercel + Render (Recommended for Portfolio)

### Step 1: Prepare Your Code

```bash
# Ensure your code is committed
git add .
git commit -m "Prepare for deployment"
git push origin main
```

### Step 2: Deploy Backend to Render

1. **Create Render Account**
   - Go to [render.com](https://render.com)
   - Sign up with GitHub

2. **Create New Web Service**
   - Click "New +" → "Web Service"
   - Connect your repository
   - Configure:
     ```
     Name: phishing-detector-api
     Environment: Python 3
     Build Command: pip install -r backend/requirements.txt
     Start Command: cd backend && python main.py
     ```

3. **Add Environment Variables**
   ```
   PYTHON_VERSION=3.10
   PORT=8000
   ```

4. **Deploy**
   - Click "Create Web Service"
   - Wait for build to complete
   - Note your API URL: `https://phishing-detector-api.onrender.com`

### Step 3: Train and Upload Model

```bash
# Train model locally
cd model
python train_model.py

# Upload model file to your repository
git add phishing_model.pkl
git commit -m "Add trained model"
git push
```

Or use Render's persistent disk for model storage.

### Step 4: Deploy Frontend to Vercel

1. **Create Vercel Account**
   - Go to [vercel.com](https://vercel.com)
   - Sign up with GitHub

2. **Import Project**
   - Click "Add New..." → "Project"
   - Import your repository
   - Configure:
     ```
     Framework Preset: Create React App
     Root Directory: frontend
     Build Command: npm run build
     Output Directory: build
     ```

3. **Add Environment Variables**
   ```
   REACT_APP_API_URL=https://phishing-detector-api.onrender.com
   ```

4. **Deploy**
   - Click "Deploy"
   - Wait for build to complete
   - Your app is live at: `https://your-app.vercel.app`

### Step 5: Configure CORS

Update `backend/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-app.vercel.app",
        "http://localhost:3000"  # for development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Commit and push to trigger redeployment.

---

## Option 2: Docker Deployment

### Prerequisites

- Docker installed
- Docker Compose installed

### Step 1: Build and Test Locally

```bash
# Build images
docker-compose build

# Run containers
docker-compose up -d

# Check logs
docker-compose logs -f

# Test
curl http://localhost:8000/health
```

### Step 2: Deploy to Cloud

#### Using Docker Hub

```bash
# Tag images
docker tag phishing-detector_backend:latest yourusername/phishing-detector-backend:latest
docker tag phishing-detector_frontend:latest yourusername/phishing-detector-frontend:latest

# Push to Docker Hub
docker push yourusername/phishing-detector-backend:latest
docker push yourusername/phishing-detector-frontend:latest
```

#### Using AWS ECS

1. Create ECR repositories
2. Push images to ECR
3. Create ECS task definitions
4. Create ECS service
5. Configure load balancer

#### Using DigitalOcean App Platform

1. Create App
2. Add component from Dockerfile
3. Configure environment variables
4. Deploy

---

## Option 3: Traditional VPS (Ubuntu)

### Prerequisites

- Ubuntu 20.04+ VPS
- Domain name (optional but recommended)
- SSH access

### Step 1: Server Setup

```bash
# SSH into server
ssh root@your-server-ip

# Update system
apt update && apt upgrade -y

# Install dependencies
apt install -y python3.10 python3-pip nodejs npm nginx certbot python3-certbot-nginx

# Create application user
useradd -m -s /bin/bash phishing
su - phishing
```

### Step 2: Deploy Application

```bash
# Clone repository
git clone https://github.com/yourusername/phishing-detector.git
cd phishing-detector

# Setup backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Train model
cd ../model
python train_model.py

# Setup frontend
cd ../frontend
npm install
npm run build
```

### Step 3: Configure systemd Services

**Backend Service** (`/etc/systemd/system/phishing-backend.service`):

```ini
[Unit]
Description=Phishing Detector Backend
After=network.target

[Service]
User=phishing
WorkingDirectory=/home/phishing/phishing-detector/backend
Environment="PATH=/home/phishing/phishing-detector/backend/venv/bin"
ExecStart=/home/phishing/phishing-detector/backend/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

**Enable and start**:

```bash
sudo systemctl enable phishing-backend
sudo systemctl start phishing-backend
sudo systemctl status phishing-backend
```

### Step 4: Configure Nginx

```nginx
# /etc/nginx/sites-available/phishing-detector

server {
    listen 80;
    server_name yourdomain.com;

    # Frontend
    location / {
        root /home/phishing/phishing-detector/frontend/build;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

**Enable site**:

```bash
sudo ln -s /etc/nginx/sites-available/phishing-detector /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 5: SSL Certificate (HTTPS)

```bash
sudo certbot --nginx -d yourdomain.com
```

---

## Environment Variables

### Backend (.env)

```bash
# Production
HOST=0.0.0.0
PORT=8000
DEBUG=False

# CORS
CORS_ORIGINS=["https://yourdomain.com"]

# Optional: External APIs
VIRUSTOTAL_API_KEY=your_key_here
PHISHTANK_API_KEY=your_key_here
```

### Frontend (.env)

```bash
# Production
REACT_APP_API_URL=https://api.yourdomain.com

# Development
# REACT_APP_API_URL=http://localhost:8000
```

---

## Security Checklist

- [ ] HTTPS enabled (SSL certificate)
- [ ] Environment variables secured
- [ ] CORS properly configured
- [ ] Rate limiting implemented
- [ ] Input validation enabled
- [ ] Error messages sanitized
- [ ] Secrets not in repository
- [ ] Database credentials secured (if applicable)
- [ ] API keys in environment variables
- [ ] Regular security updates enabled

---

## Monitoring Setup

### Health Check Endpoints

Test these regularly:

```bash
# Backend health
curl https://api.yourdomain.com/health

# Frontend status
curl https://yourdomain.com
```

### Uptime Monitoring

Set up monitoring with:
- UptimeRobot (free)
- Pingdom
- DataDog
- New Relic

### Log Monitoring

**Backend logs**:
```bash
# Render/Vercel: Check dashboard
# VPS: 
sudo journalctl -u phishing-backend -f
```

**Nginx logs**:
```bash
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

---

## Performance Optimization

### Frontend

1. **Enable Compression**
   ```nginx
   gzip on;
   gzip_types text/plain text/css application/json application/javascript;
   ```

2. **Browser Caching**
   ```nginx
   location ~* \.(jpg|jpeg|png|gif|ico|css|js)$ {
       expires 1y;
       add_header Cache-Control "public, immutable";
   }
   ```

3. **CDN** (optional)
   - Cloudflare (free)
   - AWS CloudFront
   - Vercel Edge Network (automatic)

### Backend

1. **Enable Gunicorn** (for production)
   ```bash
   pip install gunicorn
   gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
   ```

2. **Add Caching** (Redis)
   ```python
   from fastapi_cache import FastAPICache
   from fastapi_cache.backends.redis import RedisBackend
   ```

3. **Rate Limiting**
   ```python
   from slowapi import Limiter
   
   limiter = Limiter(key_func=get_remote_address)
   app.state.limiter = limiter
   ```

---

## Troubleshooting

### Backend won't start

```bash
# Check logs
docker-compose logs backend
# or
sudo journalctl -u phishing-backend -n 50

# Common issues:
# - Missing model file
# - Port already in use
# - Missing dependencies
```

### Frontend build fails

```bash
# Check Node version
node --version  # Should be 16+

# Clear cache
rm -rf node_modules package-lock.json
npm install

# Check environment variables
cat .env
```

### CORS errors

Update backend CORS configuration:
```python
allow_origins=["https://your-frontend-domain.com"]
```

### Model not found

```bash
# Check model file exists
ls model/phishing_model.pkl

# Retrain if needed
cd model
python train_model.py
```

---

## Continuous Deployment

### GitHub Actions (Vercel)

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Vercel

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Vercel
        uses: amondnet/vercel-action@v20
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.VERCEL_ORG_ID }}
          vercel-project-id: ${{ secrets.VERCEL_PROJECT_ID }}
```

### Auto-deployment

- Render: Automatic on push to main
- Vercel: Automatic on push to main
- Docker: Setup CI/CD pipeline

---

## Scaling Strategy

### Vertical Scaling (Single Server)
1. Increase CPU/RAM
2. Optimize code
3. Add caching

### Horizontal Scaling (Multiple Servers)
1. Add load balancer
2. Deploy multiple instances
3. Use shared database/cache
4. CDN for static assets

---

## Cost Estimates

### Free Tier (Portfolio)
- Frontend: Vercel Free ($0/month)
- Backend: Render Free ($0/month)
- **Total: $0/month**
- Limitations: Cold starts, usage limits

### Production (Small)
- Frontend: Vercel Pro ($20/month)
- Backend: Render Starter ($7/month)
- **Total: $27/month**

### Production (Medium)
- Frontend: Vercel Pro ($20/month)
- Backend: Render Standard ($25/month)
- Database: PostgreSQL ($7/month)
- **Total: $52/month**

---

## Post-Deployment Checklist

- [ ] Both frontend and backend are accessible
- [ ] Health check endpoints work
- [ ] Test analysis functionality
- [ ] HTTPS is enabled
- [ ] CORS is working
- [ ] Environment variables set correctly
- [ ] Monitoring is active
- [ ] Logs are accessible
- [ ] Backups configured (if using database)
- [ ] Domain DNS configured (if applicable)

---

## Getting Help

If you encounter issues:

1. Check logs first
2. Review this guide
3. Search common errors
4. Open GitHub issue
5. Contact support of your hosting provider

---

## Next Steps

After successful deployment:

1. Add your live URL to portfolio
2. Create demo video
3. Update README with live link
4. Share on LinkedIn
5. Apply to internships with live demo!

Good luck! 🚀
