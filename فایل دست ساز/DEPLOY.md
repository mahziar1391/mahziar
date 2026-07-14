Deploying to Render (quick guide)

This repo includes a GitHub Actions workflow to trigger a Render deploy when you push to `main`.

Steps to get a public, persistent site on Render:

1. Create a Render account: https://render.com
2. In Render dashboard, click "New" → "Web Service" → "Connect a repository" and select this GitHub repository.
   - Choose branch: `main`.
   - Build Command: `python -m pip install -r requirements.txt`
   - Start Command: `gunicorn -k eventlet -w 1 app:app`
   - Runtime: Python 3.11+ recommended.
3. After creating the service, open the service page and locate its Service ID (it will be in the URL or the service settings).
4. In your GitHub repository settings → Secrets -> Actions, add two secrets:
   - `RENDER_API_KEY` — your Render API key (create in Render Dashboard → Account → API Keys).
   - `RENDER_SERVICE_ID` — the Service ID for your newly created web service.
5. Push your code to GitHub `main`. The workflow `.github/workflows/deploy-render.yml` will trigger and call the Render API to start a deploy.

Notes:
- The GitHub Action only triggers a deploy on Render; Render itself will perform builds and start the app.
- If you prefer Railway, Fly.io, or another host, tell me and I can add a workflow for that provider instead.

If you want me to handle the Render setup and trigger the first deploy for you, you must either:
- Add me as a collaborator to your Render account (not recommended), or
- Complete steps 2–4 above and paste the public service URL here; I will verify the deployment and help finalize configuration.
