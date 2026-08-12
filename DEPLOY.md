# Take TruthLens live (not Render)

You have three realistic options. The app is packaged as **one Docker image** that serves both the React UI and the FastAPI API on a single port.

```
Browser  →  https://your-domain.com
                ├── /           React app
                └── /api/...    FastAPI  →  Gemini
```

---

## 0. Before you deploy

1. Create a **Google Gemini API key**
   - Open [Google AI Studio](https://aistudio.google.com/apikey)
   - Create an API key
   - You can still go live without it (demo mode), but live checks need the key

2. Push this project to **GitHub** (Render / Railway / Fly all pull from git)

```bash
cd /path/to/truthlens
git init
git add .
git commit -m "TruthLens MVP"
# create a GitHub repo, then:
git remote add origin https://github.com/YOUR_USER/truthlens.git
git branch -M main
git push -u origin main
```

3. Never commit a real `.env`. Only `.env.example`.

---

## Option A — Railway (easiest alternative to Render)

1. Go to [railway.app](https://railway.app) and sign in with GitHub (or email)
2. **New project → Deploy from GitHub** (or drag-and-drop this folder)
3. Railway reads `Dockerfile` + `railway.json`
4. Variables → add:

| Key | Value |
| --- | --- |
| `GEMINI_API_KEY` | your key |
| `GEMINI_MODEL` | `gemini-2.5-flash` |
| `DEMO_MODE` | `auto` |

5. **Settings → Networking → Generate domain**

You get something like `https://truthlens-production.up.railway.app`.

CLI instead of the website:

```bash
npm i -g @railway/cli
railway login
railway init
railway up
railway domain
```

---

## Option B — Fly.io

```bash
curl -L https://fly.io/install.sh | sh
fly auth login
fly launch --copy-config --name truthlens-YOURNAME
fly secrets set GEMINI_API_KEY=your_key
fly deploy
```

URL will look like `https://truthlens-YOURNAME.fly.dev`.

`fly.toml` is already in the repo.

---

## Option C — Render (easiest free public URL)

1. Go to [render.com](https://render.com) and sign in with GitHub
2. **New → Web Service** → pick the TruthLens repo
3. Settings:
   - **Runtime:** Docker
   - **Dockerfile path:** `Dockerfile`
   - **Health check path:** `/api/health`
4. Environment variables:

| Key | Value |
| --- | --- |
| `GEMINI_API_KEY` | your key |
| `GEMINI_MODEL` | `gemini-2.5-flash` |
| `DATABASE_URL` | `sqlite:///./truthlens.db` |
| `CORS_ORIGINS` | `*` |
| `DEMO_MODE` | `auto` |

5. Create the service. After the first build you get a URL like:

```
https://truthlens.onrender.com
```

That URL is live. Share it.

**Note:** Free Render services sleep after idle time. The first visit after sleep can take ~30–60 seconds.

**Optional Postgres:** New → PostgreSQL, then paste the internal `DATABASE_URL` Render gives you into the web service.

There is also a `render.yaml` in the repo. **New → Blueprint** will read it.

---

## Option D — Your own VPS (DigitalOcean, Lightsail, Hetzner)

On a fresh Ubuntu server:

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2 git
git clone https://github.com/YOUR_USER/truthlens.git
cd truthlens

# create secrets — do not commit this file
cat > .env <<'EOF'
GEMINI_API_KEY=paste_your_key_here
GEMINI_MODEL=gemini-2.5-flash
DATABASE_URL=sqlite:///./truthlens.db
CORS_ORIGINS=*
DEMO_MODE=auto
EOF

docker compose up -d --build
```

The site is on `http://YOUR_SERVER_IP:8000`.

Put **Caddy** or **Nginx** in front for HTTPS:

```caddy
yourdomain.com {
    reverse_proxy 127.0.0.1:8000
}
```

Point the domain’s A record at the server IP. Caddy issues a Let’s Encrypt certificate automatically.

---

## Local “production” check (before you pay for hosting)

```bash
# from the project root
cd frontend && npm run build && cd ..

cd backend
source .venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000
```

Open `http://127.0.0.1:8000` — you should see the full website, not JSON.  
`/api/health` should still work.

Or with Docker:

```bash
docker compose up --build
# http://127.0.0.1:8000
```

---

## Custom domain

After Render/Railway give you a `*.onrender.com` / `*.up.railway.app` URL:

1. Buy a domain (Namecheap, Cloudflare, Google Domains)
2. In the host’s dashboard: **Custom domain** → `app.yourdomain.com`
3. Add the CNAME they show you at your DNS provider
4. Wait for HTTPS to provision
5. Set `CORS_ORIGINS=https://app.yourdomain.com` if you later split frontend and API

With the one-container setup, same-origin is enough. CORS is a backup.

---

## What must stay secret

| Keep private | Safe to expose |
| --- | --- |
| `GEMINI_API_KEY` | The website URL |
| Postgres password | `/api/health` |
| `.env` | Demo analyses |

The frontend never talks to Gemini. Only the backend does.

---

## After it is live — checklist

- [ ] Open the public URL on your phone
- [ ] Run **Try a demo analysis**
- [ ] Paste a real claim (needs `GEMINI_API_KEY`)
- [ ] Confirm History saves a check
- [ ] Confirm `/api/health` shows `"gemini": true` when the key is set

If Gemini is missing, the product still works in demo mode so you can share it immediately.
