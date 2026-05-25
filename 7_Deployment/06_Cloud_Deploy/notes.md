# Cloud Deployment

Get your FastAPI app live with HTTPS. Three popular options compared.

## Option 1: Railway (Easiest)

### Setup
1. Push code to GitHub
2. Connect Railway to your repo
3. Railway auto-detects Python + Dockerfile

### Configuration
```
# Railway settings (web UI or railway.toml)
[deploy]
startCommand = "uvicorn app.main:app --host 0.0.0.0 --port $PORT"

# Or with Dockerfile (auto-detected)
```

### Environment Variables
Set in Railway dashboard: `DATABASE_URL`, `SECRET_KEY`, etc.
Railway provides `$PORT` — always use it (don't hardcode 8000).

### Procfile (Alternative)
```
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 2
```

### Railway gives you:
- Free subdomain (yourapp.up.railway.app)
- Auto HTTPS
- Auto redeploy on git push
- PostgreSQL/Redis as add-ons

---

## Option 2: Render

### Setup
1. New Web Service → connect GitHub repo
2. Set build command: `pip install -r requirements.txt`
3. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### render.yaml (Infrastructure as Code)
```yaml
services:
  - type: web
    name: my-fastapi-api
    runtime: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 2
    envVars:
      - key: DATABASE_URL
        fromDatabase:
          name: mydb
          property: connectionString

databases:
  - name: mydb
    plan: free
```

### Render gives you:
- Free tier available
- Auto HTTPS
- PostgreSQL managed
- Auto deploy from GitHub

---

## Option 3: Azure App Service

### Setup with Azure CLI
```bash
# Login
az login

# Create resource group
az group create --name myapi-rg --location centralindia

# Create App Service plan
az appservice plan create --name myapi-plan --resource-group myapi-rg --sku B1 --is-linux

# Create web app
az webapp create \
    --resource-group myapi-rg \
    --plan myapi-plan \
    --name my-fastapi-app \
    --runtime "PYTHON:3.12"

# Set startup command
az webapp config set \
    --resource-group myapi-rg \
    --name my-fastapi-app \
    --startup-file "uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2"

# Deploy from local
az webapp up --name my-fastapi-app
```

### Azure gives you:
- Custom domains + auto HTTPS
- Scaling (manual & auto)
- Azure Database for PostgreSQL
- Better for production/enterprise

---

## Essential Production Checklist

```
[ ] Environment variables (no secrets in code)
[ ] HTTPS enabled (auto on Railway/Render/Azure)
[ ] Health check endpoint (/health)
[ ] Rate limiting enabled
[ ] CORS restricted to your frontend domain
[ ] Structured logging (JSON)
[ ] Database backups configured
[ ] Error monitoring (Sentry)
[ ] Multiple workers (2-4 minimum)
[ ] .env NOT in git (.gitignore)
```

## Custom Domain + HTTPS

All three platforms:
1. Add custom domain in dashboard
2. Update DNS: CNAME record → platform subdomain
3. HTTPS certificate auto-provisioned (Let's Encrypt)

```
DNS: api.myapp.com → CNAME → yourapp.up.railway.app
```

## Sentry (Error Monitoring)

```bash
pip install sentry-sdk[fastapi]
```

```python
import sentry_sdk

sentry_sdk.init(
    dsn="https://your-key@sentry.io/project-id",
    traces_sample_rate=0.1,  # 10% of requests traced
)
```

Now unhandled exceptions → alert in Sentry dashboard.

## Cost Comparison (2024)

| Platform | Free Tier | Paid Start |
|----------|-----------|------------|
| Railway | $5 credit/month | $5/month |
| Render | 750 hrs/month | $7/month |
| Azure | 12 months free | ~$13/month (B1) |

## Key Points

- Always use `$PORT` env var (platforms assign dynamic ports)
- Never hardcode secrets — use environment variables
- All three platforms auto-deploy from GitHub on push
- Start with Railway/Render (simpler), move to Azure when you need scale
- Add Sentry from day one — you need to know when things break
- Health check endpoint is required for most platforms
