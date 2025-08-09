# 🚀 GitHub Deployment Guide

Your landslide prediction app is now ready for deployment via GitHub! Here are your options:

## 📋 Quick Start

**All deployment files are ready!** ✅
- `render.yaml` - For Render deployment
- `vercel.json` - For Vercel deployment  
- `railway.toml` - For Railway deployment
- `Dockerfile` - For Docker/containerized deployment
- `Procfile` - For Heroku deployment
- `requirements.txt` - Python dependencies
- `README.md` - Project documentation

## 🎯 RECOMMENDED: Render.com

**Why Render?**
- ✅ Perfect for Python Flask apps
- ✅ Free tier available
- ✅ Automatic GitHub deployments
- ✅ Easy environment variable setup

**Steps:**
1. **Push to GitHub** (see steps below)
2. Go to [render.com](https://render.com)
3. Sign up/login with GitHub
4. Click "New" → "Web Service"
5. Connect your repository
6. Render auto-detects `render.yaml` config
7. Add environment variables:
   - `WEATHER_API_KEY`: `8d148cc8420042a0ab484340250606`
8. Click "Create Web Service"
9. **Done!** Your app will be live in ~5 minutes

## 🚂 Alternative: Railway.app

**Steps:**
1. **Push to GitHub** (see steps below)
2. Go to [railway.app](https://railway.app)
3. Click "Deploy from GitHub repo"
4. Select your repository
5. Railway uses `railway.toml` config
6. Add environment variables in dashboard
7. Deploy!

## ⚡ Alternative: Vercel.com

**Steps:**
1. **Push to GitHub** (see steps below)
2. Go to [vercel.com](https://vercel.com)
3. Import your GitHub repository
4. Vercel uses `vercel.json` config
5. Add environment variables
6. Deploy!

---

## 📤 Push to GitHub (Required First Step)

### If you don't have a GitHub repository yet:

1. **Create GitHub repository:**
   - Go to [github.com](https://github.com)
   - Click "New repository"
   - Name it `landslide-prediction` (or any name you like)
   - Make it public
   - Don't initialize with README (we already have one)

2. **Connect your local code to GitHub:**
```bash
# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit - Landslide prediction app ready for deployment"

# Add GitHub remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/landslide-prediction.git

# Push to GitHub
git push -u origin main
```

### If you already have a GitHub repository:

```bash
# Add all new deployment files
git add .

# Commit changes
git commit -m "Add deployment configurations for Render, Railway, and Vercel"

# Push to GitHub
git push origin main
```

---

## ✅ Verification Checklist

Before deploying, make sure you have:
- [ ] Pushed code to GitHub
- [ ] `render.yaml` file present
- [ ] `requirements.txt` with all dependencies
- [ ] `app.py` configured for deployment (port handling)
- [ ] Environment variables noted down

## 🔧 Environment Variables to Set

On your deployment platform, add these environment variables:

| Variable | Value | Required |
|----------|-------|----------|
| `WEATHER_API_KEY` | `8d148cc8420042a0ab484340250606` | Yes |
| `OPENWEATHER_API_KEY` | Your OpenWeatherMap key | Optional |
| `FLASK_ENV` | `production` | Auto-set |
| `PYTHON_VERSION` | `3.9.19` | Auto-set |

## 🎉 After Deployment

1. **Test your live app:**
   - Try the prediction page
   - Test location data fetching
   - Verify risk assessments work

2. **Update README:**
   - Add your live demo URL
   - Share with others!

3. **Monitor:**
   - Check deployment logs
   - Monitor performance
   - Watch for any errors

## 🚨 Troubleshooting

**Build fails?**
- Check deployment logs
- Verify `requirements.txt` is complete
- Ensure Python version compatibility

**App not starting?**
- Check environment variables are set
- Verify port configuration in `app.py`
- Review startup logs

**Features not working?**
- Confirm API keys are set correctly
- Test individual endpoints
- Check network connectivity to external APIs

## 📞 Need Help?

1. Check deployment platform documentation
2. Review your app logs
3. Test locally first: `python app.py`
4. Verify all files are committed to GitHub

---

**Your landslide prediction app is ready to help communities worldwide assess landslide risk!** 🌍🏔️
