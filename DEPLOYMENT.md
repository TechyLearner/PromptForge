# Deploying PromptForge to Vercel

This guide explains how to deploy the full-stack PromptForge application to Vercel using a serverless architecture.

## 🚀 Deployment Steps

### 1. Prerequisites
- A Vercel account.
- A hosted PostgreSQL database (Vercel Postgres, Neon, or Supabase).
  - *Note: SQLite will not work on Vercel as the file system is read-only and ephemeral.*

### 2. Preparation
The project is already configured for Vercel with:
- `vercel.json`: Routes `/api/*` to Python functions and `/*` to the React app.
- `api/index.py`: The entry point for the Flask backend.
- `package.json` (root): Coordinates the frontend build.

### 3. Deploy via Vercel Dashboard
1. Go to [vercel.com/new](https://vercel.com/new).
2. Import your repository.
3. **Project Settings**:
   - **Framework Preset**: Other (it will detect `package.json`).
   - **Root Directory**: Leave as `.` (root).
4. **Environment Variables**:
   Add the following variables in the Vercel dashboard:
   - `DATABASE_URL`: Your PostgreSQL connection string (starts with `postgres://` or `postgresql://`).
   - `FLASK_ENV`: `production`
   - `SECRET_KEY`: A random secure string.
5. Click **Deploy**.

### 4. Database Initialization
Since Vercel Serverless Functions are ephemeral, you need to initialize your database schema once. You can do this by running a local script pointing to your production DB:

```bash
# Set your production DB URL locally
export DATABASE_URL="your-production-db-url"

# Run the seed script (from the backend directory)
cd backend
python seed.py
```

## 🛠️ Architecture on Vercel
- **Frontend**: The Vite/React app is built and served as static assets from Vercel's Edge Network.
- **Backend**: The Flask API runs as a **Vercel Serverless Function** (Python 3.9+).
- **Communication**: The frontend sends requests to `/api`, which Vercel routes internally to the Python function.

## ⚠️ Important Considerations
- **Cold Starts**: Serverless functions may have a slight delay on the first request after inactivity.
- **Persistence**: You **must** use a managed database. Vercel Postgres is highly recommended for zero-config integration.
