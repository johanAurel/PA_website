# PrimeAlpha Securities – Web Platform

A full-stack Django web application with three access tiers:
- **Public** – Firm website accessible globally
- **Investor Portal** – `investor.[domain]` – Client dashboards with 2FA
- **Worker Portal** – `worker.[domain]` – Internal CRM, deal management, publishing

## Stack
| Layer | Technology |
|---|---|
| Backend | Django 4.2 |
| Database (business data) | AWS DynamoDB (eu-west-2) |
| Database (sessions only) | SQLite (dev) / PostgreSQL (prod) |
| Email | AWS SES (eu-west-2) |
| Authentication | Email + Password + 2FA (10-char code, 5min TTL) |
| Frontend | Vanilla HTML/CSS/JS with Cormorant Garamond + DM Sans |
| Charts | Chart.js, FullCalendar |
| Hosting | Any Linux server (Nginx + Gunicorn + Systemd) |

## Quick Start (local dev)
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in AWS keys
python manage.py migrate
python manage.py runserver
```

For subdomain routing locally, add to `/etc/hosts`:
```
127.0.0.1  localhost
127.0.0.1  investor.localhost
127.0.0.1  worker.localhost
```
Then visit `http://investor.localhost:8000/login/`

## Project Structure
```
primealpha/
├── config/             # Django settings, root URLs, WSGI
├── core/               # Shared: DynamoDB client, auth utils, middleware
│   └── dynamo/         # One module per DynamoDB table
├── public/             # Public website (views + URLs)
├── investor_portal/    # Investor portal (views + URLs)
├── worker_portal/      # Worker/staff portal (views + URLs)
├── templates/
│   ├── base.html       # Public site base
│   ├── portal_base.html# Shared portal sidebar layout
│   ├── public/         # All public page templates
│   ├── investor/       # Investor portal templates
│   └── worker/         # Worker portal templates
├── static/
│   ├── css/main.css    # Public site styles
│   ├── css/portal.css  # Portal styles
│   └── js/             # JS
├── terraform/          # DynamoDB table definitions
├── deployment/         # Nginx, Systemd, deploy guide
├── .env.example        # All environment variable documentation
└── requirements.txt
```

## Changing Branding
All firm-specific text is driven from `.env`:
```
FIRM_NAME=PrimeAlpha Securities
FIRM_TAGLINE=Precision. Performance. Partnership.
FIRM_EMAIL=info@primealphasecu.com
```
Change these and restart — the entire site updates instantly.

## Creating First Worker Account
```python
python manage.py shell
>>> from core.dynamo import workers as w
>>> from core.auth_utils import hash_password
>>> w.create({
...   "email": "admin@primealphasecu.com",
...   "password_hash": hash_password("StrongPassword1!"),
...   "full_name": "Admin",
...   "role": "admin"
... })
```

## AWS IAM Policy Required
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["dynamodb:*"],
      "Resource": "arn:aws:dynamodb:eu-west-2:*:table/primealpha_*"
    },
    {
      "Effect": "Allow",
      "Action": ["ses:SendEmail", "ses:SendRawEmail"],
      "Resource": "*"
    }
  ]
}
```
# PA_website
# PA_website
# PA_website
