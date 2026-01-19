# Ollama Service for Railway

This folder contains the Dockerfile to deploy Ollama as a separate Railway service.

## How to Deploy

1. **In Railway Dashboard:**
   - Click **"New"** → **"Empty Service"**
   - Name it: `eduverse-ollama`

2. **Connect Repository:**
   - Option A: Create a new GitHub repo with just this `ollama/` folder
   - Option B: Use Railway's file upload feature
   - Option C: Use Railway CLI to upload

3. **Deploy:**
   - Railway will auto-detect the Dockerfile
   - Wait for deployment (5-10 minutes)

4. **Generate Domain:**
   - Go to Ollama service → **Settings** → **Networking**
   - Click **"Generate Domain"**
   - Copy the URL

5. **Pull Models:**
   - Go to Ollama service → **Deployments** → Latest → **Shell**
   - Run:
   ```bash
   ollama pull llama3.2
   ollama pull nomic-embed-text
   ```
   - Wait 10-20 minutes

6. **Update Django Service:**
   - Go to `eduverse-production` → **Variables**
   - Set `OLLAMA_BASE_URL` to your Ollama service URL

## Alternative: Quick Deploy via Railway CLI

```bash
railway login
railway init
railway up
```
