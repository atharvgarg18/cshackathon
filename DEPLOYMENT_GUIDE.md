# 🚀 Fraud Detection System - Deployment Guide

## 📋 **Deployment Options**

### Option 1: 🖥️ **Local Development Deployment**
### Option 2: ☁️ **Cloud Deployment (Streamlit Cloud)**
### Option 3: 🐳 **Docker Deployment**
### Option 4: 🌐 **Production Server Deployment**

---

## 🖥️ **Option 1: Local Development Deployment**

### **Quick Start (Recommended for Demo)**

```bash
# 1. Navigate to project directory
cd "d:\Downloads\cshackathon"

# 2. Activate virtual environment
.venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch Simple Demo (Port 8504)
python -m streamlit run simple_fraud_demo.py --server.port 8504

# 5. Launch Enhanced Dashboard (Port 8503)
python -m streamlit run enhanced_fraud_dashboard.py --server.port 8503
```

### **Access URLs:**
- **Simple Demo**: http://localhost:8504
- **Enhanced Dashboard**: http://localhost:8503

---

## ☁️ **Option 2: Streamlit Cloud Deployment**

### **Step 1: Prepare for Cloud**
```bash
# Create requirements file for cloud
pip freeze > requirements_cloud.txt
```

### **Step 2: GitHub Repository Setup**
1. Create new GitHub repository
2. Upload all project files
3. Ensure `requirements.txt` is present

### **Step 3: Deploy to Streamlit Cloud**
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Connect your GitHub account
3. Select repository: `your-username/fraud-detection-system`
4. Main file: `simple_fraud_demo.py` or `enhanced_fraud_dashboard.py`
5. Deploy!

**✅ Result**: Public URL like `https://your-app.streamlit.app`

---

## 🐳 **Option 3: Docker Deployment**

### **Step 1: Create Dockerfile**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

ENTRYPOINT ["streamlit", "run", "simple_fraud_demo.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### **Step 2: Build and Run**
```bash
# Build Docker image
docker build -t fraud-detection-system .

# Run container
docker run -p 8501:8501 fraud-detection-system
```

**✅ Result**: Access at http://localhost:8501

---

## 🌐 **Option 4: Production Server Deployment**

### **Step 1: Server Setup (Ubuntu/CentOS)**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.9+
sudo apt install python3.9 python3.9-venv python3-pip

# Install Nginx (reverse proxy)
sudo apt install nginx

# Install systemd service
sudo apt install systemd
```

### **Step 2: Application Setup**
```bash
# Create application directory
sudo mkdir -p /var/www/fraud-detection
cd /var/www/fraud-detection

# Clone repository
git clone https://github.com/your-username/fraud-detection-system.git .

# Create virtual environment
python3.9 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### **Step 3: Systemd Service**
```bash
# Create service file
sudo nano /etc/systemd/system/fraud-detection.service
```

```ini
[Unit]
Description=Fraud Detection Streamlit App
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/fraud-detection
Environment=PATH=/var/www/fraud-detection/venv/bin
ExecStart=/var/www/fraud-detection/venv/bin/streamlit run simple_fraud_demo.py --server.port 8501 --server.address 127.0.0.1
Restart=always

[Install]
WantedBy=multi-user.target
```

### **Step 4: Nginx Configuration**
```bash
# Create Nginx config
sudo nano /etc/nginx/sites-available/fraud-detection
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### **Step 5: Enable Services**
```bash
# Enable Nginx site
sudo ln -s /etc/nginx/sites-available/fraud-detection /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# Enable and start application
sudo systemctl enable fraud-detection
sudo systemctl start fraud-detection
sudo systemctl status fraud-detection
```

**✅ Result**: Access at http://your-domain.com

---

## 🔒 **Security Considerations**

### **1. Environment Variables**
```bash
# Create .env file for sensitive data
echo "SECRET_KEY=your-secret-key" > .env
echo "DATABASE_URL=your-db-url" >> .env
```

### **2. HTTPS Setup (Let's Encrypt)**
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d your-domain.com
```

### **3. Firewall Configuration**
```bash
# Configure UFW
sudo ufw allow ssh
sudo ufw allow 'Nginx Full'
sudo ufw enable
```

---

## 📊 **Performance Optimization**

### **1. Resource Limits**
```python
# Add to streamlit config
import streamlit as st

st.set_page_config(
    page_title="Fraud Detection",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Cache data loading
@st.cache_data
def load_data():
    return generate_sample_data()
```

### **2. Memory Management**
```bash
# Limit memory usage
export STREAMLIT_SERVER_MAXUPLOADSIZE=200
export STREAMLIT_SERVER_MAXMESSAGESIZE=200
```

---

## 🔧 **Monitoring & Logging**

### **1. Application Logs**
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/fraud-detection.log'),
        logging.StreamHandler()
    ]
)
```

### **2. System Monitoring**
```bash
# Install monitoring tools
pip install psutil

# Monitor system resources
htop
```

---

## 🚀 **Quick Deployment Commands**

### **For Immediate Demo:**
```bash
cd "d:\Downloads\cshackathon"
.venv\Scripts\activate
python -m streamlit run simple_fraud_demo.py --server.port 8504
```

### **For Production:**
```bash
# Build and deploy with Docker
docker build -t fraud-detection .
docker run -d -p 80:8501 --name fraud-app fraud-detection
```

---

## 📞 **Support & Troubleshooting**

### **Common Issues:**
1. **Port conflicts**: Change port with `--server.port XXXX`
2. **Missing dependencies**: Run `pip install -r requirements.txt`
3. **Permission errors**: Use `sudo` for system operations
4. **Memory issues**: Reduce data size or increase server memory

### **Health Checks:**
```bash
# Check application status
curl http://localhost:8504/_stcore/health

# Check logs
tail -f /var/log/fraud-detection.log
```

**🎉 Your fraud detection system is ready for deployment!**
