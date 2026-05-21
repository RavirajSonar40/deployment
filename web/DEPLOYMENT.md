# Vercel + Render Deployment

This project can run on Render free only in dataset-only mode. In this mode the
backend accepts images from the existing `train` dataset, matches the uploaded
image by hash, loads the matching CSV, and returns the same ECG result flow used
by the local app.

## 1. Generate Dataset Assets Locally

From the repository root:

```powershell
cd /d D:\mdm_proj\Digitization-of-ECG-Image
python web\backend\scripts\generate_dataset_assets.py --copy-csv --zip
```

This creates:

```text
web/backend/data/train_manifest.json
web/backend/data/csv/*.csv
web/backend/data/dataset_assets.zip
```

Commit `web/backend/data/train_manifest.json`. Do not commit the CSV folder or
zip file.

Upload `web/backend/data/dataset_assets.zip` to storage that gives you a direct
download URL, such as a GitHub Release asset, Hugging Face dataset repo, S3, or
Supabase Storage.

## 2. Deploy Backend On Render

Use the repository's `render.yaml` blueprint, or create a Render Web Service
manually with:

```text
Root Directory: web/backend
Build Command: pip install -r requirements.render.txt
Start Command: python scripts/prepare_assets.py && uvicorn main:app --host 0.0.0.0 --port $PORT
```

Set these Render environment variables:

```text
DATASET_ONLY_MODE=true
DATASET_ASSET_ZIP_URL=<direct URL to dataset_assets.zip>
CORS_ORIGINS=https://your-vercel-app.vercel.app,http://localhost:3000
```

The free Render service will sleep when inactive. The first request after sleep
can be slow, but it should not load the heavy PyTorch models in dataset-only
mode.

## 3. Deploy Frontend On Vercel

Use:

```text
Root Directory: web/frontend
Build Command: npm run build
Output: Next.js default
```

Set these Vercel environment variables:

```text
NEXT_PUBLIC_API_URL=https://your-render-service.onrender.com
NEXT_PUBLIC_WS_URL=wss://your-render-service.onrender.com
```

Redeploy after setting the variables.

## 4. Expected Deployed Flow

```text
Vercel frontend
-> upload dataset PNG
-> Render saves upload
-> Render matches image in train_manifest.json
-> Render loads matching CSV
-> WebSocket sends progress
-> frontend shows extracted leads and downloads
```

Images that are not from the local `train` dataset will be rejected in
dataset-only mode.
