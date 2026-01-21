#!/bin/bash

# Configuration
DROPLET_IP="139.59.23.27"
USER="root"
PROJECT_NAME="neurotonin_neuropsychiatry"
REMOTE_DIR="/var/www/$PROJECT_NAME"

echo "🚀 Starting Deployment to $DROPLET_IP..."

# 1. Archive the project (excluding junk)
echo "📦 Zipping project..."
tar --exclude='venv' --exclude='__pycache__' --exclude='*.sqlite3' --exclude='.git' --exclude='.DS_Store' -czf project.tar.gz .

# 2. Upload to Server
echo "☁️  Uploading to server..."
scp project.tar.gz $USER@$DROPLET_IP:/tmp/

# 3. Remote Setup & Deployment
echo "🔧 Configuring server..."
ssh $USER@$DROPLET_IP << 'EOF'

# A. System Updates & Dependencies
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y python3-pip python3-venv nginx

# B. Project Setup
PROJECT_NAME="neurotonin_neuropsychiatry"
REMOTE_DIR="/var/www/$PROJECT_NAME"

mkdir -p $REMOTE_DIR
tar -xzf /tmp/project.tar.gz -C $REMOTE_DIR

# C. Virtual Environment
cd $REMOTE_DIR
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate

# D. Dependencies
pip install -r requirements.txt

# E. Static Files
python3 manage.py collectstatic --noinput

# F. Migrations
python3 manage.py migrate

# G. Gunicorn Config
# Create a systemd service file for Gunicorn
cat > /etc/systemd/system/gunicorn.service << SERVICE_EOF
[Unit]
Description=gunicorn daemon
After=network.target

[Service]
User=root
Group=www-data
WorkingDirectory=$REMOTE_DIR
ExecStart=$REMOTE_DIR/venv/bin/gunicorn --access-logfile - --workers 3 --bind unix:$REMOTE_DIR/gunicorn.sock neurotonin.wsgi:application

[Install]
WantedBy=multi-user.target
SERVICE_EOF

# Start/Restart Gunicorn
systemctl daemon-reload
systemctl enable gunicorn
systemctl restart gunicorn

# H. Nginx Config
cat > /etc/nginx/sites-available/$PROJECT_NAME << NGINX_EOF
server {
    listen 80;
    server_name 139.59.23.27;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        root $REMOTE_DIR;
    }
    
    location /media/ {
        root $REMOTE_DIR;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:$REMOTE_DIR/gunicorn.sock;
    }
}
NGINX_EOF

# Enable Site
ln -sf /etc/nginx/sites-available/$PROJECT_NAME /etc/nginx/sites-enabled
rm -f /etc/nginx/sites-enabled/default

# Test Nginx & Restart
nginx -t
systemctl restart nginx

echo "✅ Deployment Complete! Visit http://139.59.23.27"
EOF

# Cleanup
rm project.tar.gz
echo "🎉 Done."
