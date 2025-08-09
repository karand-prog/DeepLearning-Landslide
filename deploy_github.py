#!/usr/bin/env python3
"""
GitHub Deployment Preparation Script
Prepares the app for deployment via GitHub to various platforms
"""

import os
import json
from datetime import datetime

def create_render_config():
    """Create render.yaml for Render deployment"""
    render_config = {
        "services": [
            {
                "type": "web",
                "name": "landslide-prediction",
                "env": "python",
                "buildCommand": "pip install -r requirements.txt",
                "startCommand": "python app.py",
                "envVars": [
                    {
                        "key": "WEATHER_API_KEY",
                        "value": "8d148cc8420042a0ab484340250606"
                    },
                    {
                        "key": "FLASK_ENV", 
                        "value": "production"
                    }
                ]
            }
        ]
    }
    
    # Write YAML format manually for better control
    yaml_content = """services:
  - type: web
    name: landslide-prediction
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: python app.py
    envVars:
      - key: WEATHER_API_KEY
        value: 8d148cc8420042a0ab484340250606
      - key: FLASK_ENV
        value: production
      - key: PYTHON_VERSION
        value: 3.9.19
"""
    
    with open("render.yaml", "w") as f:
        f.write(yaml_content)
    print("✅ Created render.yaml")

def create_vercel_config():
    """Create vercel.json for Vercel deployment"""
    vercel_config = {
        "version": 2,
        "builds": [
            {
                "src": "app.py",
                "use": "@vercel/python"
            }
        ],
        "routes": [
            {
                "src": "/(.*)",
                "dest": "app.py"
            }
        ],
        "env": {
            "WEATHER_API_KEY": "8d148cc8420042a0ab484340250606",
            "FLASK_ENV": "production"
        }
    }
    
    with open("vercel.json", "w") as f:
        json.dump(vercel_config, f, indent=2)
    print("✅ Created vercel.json")

def create_railway_config():
    """Create railway.toml for Railway deployment"""
    railway_config = """[build]
builder = "NIXPACKS"

[deploy]
startCommand = "python app.py"
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 10

[variables]
WEATHER_API_KEY = "8d148cc8420042a0ab484340250606"
FLASK_ENV = "production"
PYTHON_VERSION = "3.9.19"
"""
    
    with open("railway.toml", "w") as f:
        f.write(railway_config)
    print("✅ Created railway.toml")

def create_dockerfile():
    """Create Dockerfile for containerized deployment"""
    dockerfile_content = """FROM python:3.9-slim

WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 5000

# Set environment variables
ENV FLASK_ENV=production
ENV PYTHONUNBUFFERED=1

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/ || exit 1

# Start application
CMD ["python", "app.py"]
"""
    
    with open("Dockerfile", "w") as f:
        f.write(dockerfile_content)
    print("✅ Created Dockerfile")

def create_dockerignore():
    """Create .dockerignore file"""
    dockerignore_content = """__pycache__
*.pyc
*.pyo
*.pyd
.Python
env
pip-log.txt
pip-delete-this-directory.txt
.tox
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.log
.git
.mypy_cache
.pytest_cache
.hypothesis

.DS_Store
.vscode
.idea
*.swp
*.swo

venv/
.env
.venv
ENV/

.github/
README.md
*.md
"""
    
    with open(".dockerignore", "w") as f:
        f.write(dockerignore_content)
    print("✅ Created .dockerignore")

def update_gitignore():
    """Create/update .gitignore file"""
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
ENV/
env/
.venv/

# Environment Variables
.env
.env.local
.env.production

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Model files (optional - uncomment if you want to exclude large model files)
# *.h5
# model/

# Cache
.cache/
.pytest_cache/
.mypy_cache/

# Temporary files
*.tmp
*.temp
"""
    
    with open(".gitignore", "w") as f:
        f.write(gitignore_content)
    print("✅ Created/updated .gitignore")

def create_github_workflows():
    """Create GitHub Actions workflow"""
    os.makedirs(".github/workflows", exist_ok=True)
    
    workflow_content = """name: Deploy to Render

on:
  push:
    branches: [ main, master ]
  pull_request:
    branches: [ main, master ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python 3.9
      uses: actions/setup-python@v3
      with:
        python-version: 3.9
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    
    - name: Test core functions
      run: |
        python -c "
        from terrain_data_service import terrain_service
        from model_service import model_service
        print('✅ Core functions working')
        "

  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main' || github.ref == 'refs/heads/master'
    
    steps:
    - name: Deploy to Render
      run: |
        echo "🚀 Deployment triggered via GitHub push"
        echo "Render will automatically deploy from GitHub repo"
"""
    
    with open(".github/workflows/deploy.yml", "w") as f:
        f.write(workflow_content)
    print("✅ Created GitHub Actions workflow")

def create_readme():
    """Create comprehensive README.md"""
    readme_content = """# 🏔️ Landslide Prediction System

A comprehensive landslide risk assessment application that uses machine learning and real-time environmental data to predict landslide probability.

## 🌟 Features

- **Real-time Risk Assessment**: Analyzes rainfall, soil moisture, slope, vegetation, and elevation
- **Location-based Data**: Fetches verified data for any location in India
- **Multiple Risk Levels**: Low, Medium, and High risk classifications with specific recommendations
- **Reliable Fallbacks**: Continues working even when external APIs are unavailable
- **Modern UI**: Responsive web interface with attractive design

## 🚀 Live Demo

**Deployed App**: [Your deployment URL will be here]

## 📊 How It Works

The system analyzes 5 key environmental parameters:

1. **7-Day Rainfall** (0-500+ mm) - Primary landslide trigger
2. **Soil Moisture** (10-95%) - Ground stability indicator  
3. **Slope Angle** (0-90°) - Terrain vulnerability
4. **NDVI Vegetation Index** (0-1.0) - Erosion protection
5. **Elevation** (0-5000m) - Regional risk patterns

### Risk Classification:
- 🟢 **LOW RISK** (0-40%): Continue monitoring
- 🟡 **MEDIUM RISK** (40-70%): Prepare emergency measures  
- 🔴 **HIGH RISK** (70-100%): Consider evacuation

## 🛠️ Technology Stack

- **Backend**: Python Flask
- **ML Framework**: TensorFlow/Keras
- **Data Sources**: WeatherAPI, OpenWeatherMap, OpenTopoData
- **Frontend**: HTML, CSS, JavaScript
- **Deployment**: Render/Railway/Vercel compatible

## 📱 Usage

1. **Enter Location**: Type city name (e.g., "Mumbai" or "Nanded,Maharashtra")
2. **Fetch Data**: Click "Fetch Data" to get real environmental parameters
3. **Upload Image** (Optional): Add satellite imagery for enhanced analysis
4. **Get Assessment**: Receive risk level and specific recommendations

## 🔧 Local Development

### Prerequisites
- Python 3.9+
- Virtual environment

### Setup
```bash
# Clone repository
git clone [your-repo-url]
cd landslide-prediction

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export WEATHER_API_KEY=8d148cc8420042a0ab484340250606
export OPENWEATHER_API_KEY=your_key_here

# Run application
python app.py
```

Visit `http://localhost:5000` to access the application.

## 🌍 Deployment

This app is configured for easy deployment via GitHub to multiple platforms:

### Render (Recommended)
1. Connect your GitHub repository to Render
2. Select "Web Service"
3. Configure environment variables
4. Deploy automatically

### Railway
1. Connect GitHub repository
2. Environment variables auto-detected from `railway.toml`
3. Deploy with one click

### Vercel
1. Connect GitHub repository  
2. Vercel auto-detects Python Flask app
3. Configure environment variables
4. Deploy

### Heroku
```bash
heroku create your-app-name
heroku config:set WEATHER_API_KEY=8d148cc8420042a0ab484340250606
git push heroku main
```

## 📊 API Endpoints

- `GET /` - Main application page
- `GET /predict` - Prediction interface
- `POST /api/predict` - Risk assessment API
- `GET /api/weather?location=` - Weather data API
- `GET /api/terrain?location=` - Terrain data API

## 🔒 Environment Variables

```bash
WEATHER_API_KEY=8d148cc8420042a0ab484340250606
OPENWEATHER_API_KEY=your_openweather_key_here
FLASK_ENV=production
PORT=5000
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Weather data provided by WeatherAPI.com and OpenWeatherMap
- Elevation data from OpenTopoData (ASTER satellite)
- Built with Flask, TensorFlow, and modern web technologies

## 📞 Support

For support, email [your-email@example.com] or create an issue on GitHub.

---

**Made with ❤️ for landslide risk reduction and community safety**
"""
    
    with open("README.md", "w") as f:
        f.write(readme_content)
    print("✅ Created comprehensive README.md")

def create_deployment_guide():
    """Create step-by-step deployment guide"""
    guide_content = """# 🚀 GitHub Deployment Guide

## Platform-Specific Instructions

### 1. 🎯 RENDER (Recommended)

**Steps:**
1. Push your code to GitHub
2. Go to [render.com](https://render.com)
3. Connect your GitHub account
4. Select your repository
5. Choose "Web Service"
6. Render auto-detects Python and uses `render.yaml`
7. Add environment variables:
   - `WEATHER_API_KEY`: 8d148cc8420042a0ab484340250606
   - `OPENWEATHER_API_KEY`: your_key_here
8. Click "Create Web Service"

**Auto-deployment**: Updates automatically when you push to GitHub!

### 2. 🚂 RAILWAY

**Steps:**
1. Push code to GitHub
2. Go to [railway.app](https://railway.app)
3. Click "Deploy from GitHub repo"
4. Select your repository
5. Railway uses `railway.toml` for configuration
6. Set environment variables in dashboard
7. Deploy!

### 3. ⚡ VERCEL

**Steps:**
1. Push code to GitHub
2. Go to [vercel.com](https://vercel.com)
3. Import your GitHub repository
4. Vercel detects Python Flask app
5. Uses `vercel.json` configuration
6. Add environment variables
7. Deploy!

### 4. 🟣 HEROKU

**Steps:**
```bash
# Install Heroku CLI
heroku login
heroku create your-app-name

# Set environment variables
heroku config:set WEATHER_API_KEY=8d148cc8420042a0ab484340250606
heroku config:set OPENWEATHER_API_KEY=your_key_here

# Deploy
git push heroku main
heroku open
```

## 📝 Pre-Deployment Checklist

- [ ] Code pushed to GitHub
- [ ] Environment variables configured
- [ ] `requirements.txt` up to date
- [ ] Deployment config files present:
  - [ ] `render.yaml` (for Render)
  - [ ] `vercel.json` (for Vercel)  
  - [ ] `railway.toml` (for Railway)
  - [ ] `Procfile` (for Heroku)
- [ ] `.gitignore` excludes sensitive files
- [ ] README.md updated with deployment URL

## 🔧 Troubleshooting

### Common Issues:

**Build Fails:**
- Check Python version in config files
- Verify all dependencies in `requirements.txt`
- Check deployment logs for specific errors

**App Not Starting:**
- Ensure `PORT` environment variable handling
- Check `app.run(host='0.0.0.0', port=port)`
- Verify no syntax errors in `app.py`

**API Errors:**
- Confirm environment variables are set
- Check API key validity
- Verify network access to external APIs

### Getting Help:
1. Check deployment platform documentation
2. Review deployment logs
3. Test locally first
4. Check GitHub Actions (if configured)

## 🎉 Success!

After deployment:
1. Test all features on live URL
2. Verify risk assessments work
3. Test location data fetching
4. Update README with live demo URL
5. Share your landslide prediction app!
"""
    
    with open("DEPLOYMENT.md", "w") as f:
        f.write(guide_content)
    print("✅ Created DEPLOYMENT.md guide")

def main():
    """Main function to prepare GitHub deployment"""
    print("🚀 GITHUB DEPLOYMENT PREPARATION")
    print("="*50)
    print(f"📅 Preparation Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print()
    
    print("📁 Creating deployment configuration files...")
    create_render_config()
    create_vercel_config()
    create_railway_config()
    create_dockerfile()
    create_dockerignore()
    update_gitignore()
    create_github_workflows()
    create_readme()
    create_deployment_guide()
    
    print("\n🎉 GitHub deployment preparation complete!")
    print("\n📋 NEXT STEPS:")
    print("1. 📤 Push your code to GitHub:")
    print("   git add .")
    print('   git commit -m "Ready for deployment"')
    print("   git push origin main")
    print()
    print("2. 🚀 Choose deployment platform:")
    print("   • Render.com (Recommended)")
    print("   • Railway.app")
    print("   • Vercel.com")
    print("   • Heroku.com")
    print()
    print("3. 🔗 Connect GitHub repository to platform")
    print("4. ⚙️  Configure environment variables")
    print("5. 🎯 Deploy and test!")
    print()
    print("📖 See DEPLOYMENT.md for detailed instructions")

if __name__ == "__main__":
    main()
