# PyAutoKit — Deployment Guide

> **Author:** Hassan Saleem — [github.com/hassansaleem-aptly](https://github.com/hassansaleem-aptly)

---

## Option 1 — Docker Compose (Recommended)

```bash
git clone https://github.com/hassansaleem-aptly/PyAutoKit.git
cd PyAutoKit
cp config/.env.example .env   # fill in credentials
docker compose up -d
curl http://localhost:8000/health
```

---

## Option 2 — Bare Metal

```bash
pip install -e .
uvicorn pyautokit.api.app:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## Option 3 — Kubernetes

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: pyautokit
spec:
  replicas: 2
  selector:
    matchLabels:
      app: pyautokit
  template:
    metadata:
      labels:
        app: pyautokit
    spec:
      containers:
        - name: pyautokit
          image: ghcr.io/hassansaleem-aptly/pyautokit:latest
          ports:
            - containerPort: 8000
          envFrom:
            - secretRef:
                name: pyautokit-secrets
          livenessProbe:
            httpGet:
              path: /health
              port: 8000
```

---

## Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name api.yourdomain.com;

    location / {
        proxy_pass         http://127.0.0.1:8000;
        proxy_set_header   Host $host;
        proxy_set_header   X-Real-IP $remote_addr;
        proxy_read_timeout 60s;
    }
}
```

---

## Environment Variables

| Variable | Module | Required |
|---|---|---|
| `EMAIL_ADDRESS` | email | For email-sort |
| `EMAIL_PASSWORD` | email | App password |
| `IMAP_SERVER` | email | e.g. `imap.gmail.com` |
| `NOTION_API_KEY` | notion | ✅ |
| `NOTION_DATABASE_ID` | notion | ✅ |
| `SHEETS_CREDS_FILE` | notion | Path to service account JSON |
| `TWITTER_API_KEY` | social | For Twitter posting |
| `LINKEDIN_CLIENT_ID` | social | For LinkedIn posting |

---

## Production Checklist

- [ ] Never commit `.env` — it is in `.gitignore`
- [ ] Set `LOG_LEVEL=INFO` (default) or `WARNING` in production
- [ ] Add authentication middleware to the API before exposing publicly
- [ ] Restrict `allow_origins` in `api/app.py` to your domain
- [ ] Use app-specific passwords for email (not your login password)
- [ ] Run `--workers 4` for multi-core machines
