# PrimeAlpha Securities – Deployment Guide

## Server setup (Ubuntu 22.04 recommended)

```bash
# 1. Install dependencies
sudo apt update && sudo apt install python3.11 python3.11-venv nginx certbot python3-certbot-nginx -y

# 2. Clone / upload project
sudo mkdir -p /var/www/primealpha
sudo chown $USER /var/www/primealpha
# scp or git clone your code here

# 3. Virtual environment
cd /var/www/primealpha
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. Environment
cp .env.example .env
nano .env   # fill in your real values

# 5. Django setup
python manage.py migrate          # only needed for sessions DB
python manage.py collectstatic --noinput

# 6. SSL (Certbot)
sudo certbot --nginx -d primealphasecu.com -d www.primealphasecu.com \
             -d investor.primealphasecu.com -d worker.primealphasecu.com

# 7. Nginx
sudo cp deployment/nginx.conf /etc/nginx/sites-available/primealpha
sudo ln -s /etc/nginx/sites-available/primealpha /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

# 8. Systemd service
sudo cp deployment/primealpha.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable primealpha
sudo systemctl start primealpha
```

## DNS Records required
```
A    @                  → your_server_ip
A    www                → your_server_ip
A    investor           → your_server_ip
A    worker             → your_server_ip
```

## DynamoDB Tables (Terraform)
All table names must match DYNAMO_*_TABLE values in .env.
Primary keys:
- primealpha_investors       → investor_id (S)
- primealpha_portfolios      → investor_id (S)
- primealpha_documents       → document_id (S)
- primealpha_workers         → worker_id (S)
- primealpha_calendar        → event_id (S)
- primealpha_pe_companies    → company_id (S)
- primealpha_credit_applications → application_id (S)
- primealpha_real_estate     → property_id (S)
- primealpha_articles        → article_id (S)
- primealpha_enquiries       → enquiry_id (S)

## AWS SES
1. Verify your sending domain in SES (eu-west-2)
2. Add DKIM/SPF/DMARC DNS records
3. Request production access (lift sandbox) via AWS console
4. The IAM user needs: ses:SendEmail, ses:SendRawEmail

## First worker account
Run this once on the server to create the first worker:
```bash
python manage.py shell
>>> from core.dynamo import workers as w
>>> from core.auth_utils import hash_password
>>> w.create({"email":"admin@primealphasecu.com","password_hash":hash_password("YourPassword1!"),"full_name":"Admin User","role":"admin"})
```
