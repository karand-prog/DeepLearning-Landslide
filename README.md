# 🏔️ Landslide Prediction System

A comprehensive landslide risk assessment application that uses machine learning and real-time environmental data to predict landslide probability.

## 🌟 Features

- **Real-time Risk Assessment**: Analyzes rainfall, soil moisture, slope, vegetation, and elevation
- **Location-based Data**: Fetches verified data for any location in India
- **Multiple Risk Levels**: Low, Medium, and High risk classifications with specific recommendations
- **Reliable Fallbacks**: Continues working even when external APIs are unavailable
- **Modern UI**: Responsive web interface with attractive design

## 🚀 Live Demo

**Deploy this app**: Use the deployment instructions below to get your own live version!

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
- **ML Framework**: TensorFlow/Keras (with rule-based fallback)
- **Data Sources**: WeatherAPI, OpenWeatherMap, OpenTopoData
- **Frontend**: HTML, CSS, JavaScript
- **Deployment**: Render/Railway/Vercel compatible

## 📱 Usage

1. **Enter Location**: Type city name (e.g., "Mumbai" or "Nanded,Maharashtra")
2. **Fetch Data**: Click "Fetch Data" to get real environmental parameters
3. **Upload Image** (Optional): Add satellite imagery for enhanced analysis
4. **Get Assessment**: Receive risk level and specific recommendations

## 🚀 Deploy to GitHub Platforms

### Option 1: Render (Recommended)
1. Fork this repository
2. Go to [render.com](https://render.com) and sign up
3. Click "New" → "Web Service"
4. Connect your GitHub repository
5. Render auto-detects the `render.yaml` configuration
6. Add environment variables:
   - `WEATHER_API_KEY`: `8d148cc8420042a0ab484340250606`
   - `OPENWEATHER_API_KEY`: Your OpenWeatherMap key (optional)
7. Click "Create Web Service"
8. Your app will be live in ~5 minutes!

### Option 2: Railway
1. Fork this repository
2. Go to [railway.app](https://railway.app)
3. Click "Deploy from GitHub repo"
4. Select your forked repository
5. Railway uses the `railway.toml` configuration
6. Add environment variables in the dashboard
7. Deploy!

### Option 3: Vercel
1. Fork this repository
2. Go to [vercel.com](https://vercel.com)
3. Import your GitHub repository
4. Vercel detects the `vercel.json` configuration
5. Add environment variables
6. Deploy!

## 🔧 Local Development

### Prerequisites
- Python 3.9+
- Virtual environment

### Setup
```bash
# Clone repository
git clone https://github.com/yourusername/landslide-prediction.git
cd landslide-prediction

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables (optional)
export WEATHER_API_KEY=8d148cc8420042a0ab484340250606
export OPENWEATHER_API_KEY=your_key_here

# Run application
python app.py
```

Visit `http://localhost:5000` to access the application.

## 📊 API Endpoints

- `GET /` - Main application page
- `GET /predict` - Prediction interface
- `POST /api/predict` - Risk assessment API
- `GET /api/weather?location=` - Weather data API
- `GET /api/terrain?location=` - Terrain data API

## 🔒 Environment Variables

```bash
WEATHER_API_KEY=8d148cc8420042a0ab484340250606
OPENWEATHER_API_KEY=your_openweather_key_here  # Optional
FLASK_ENV=production
PORT=5000
```

## 🎯 Example Risk Assessments

### Low Risk Example:
- **Input**: Rain=15mm, Soil=45%, Slope=8°, NDVI=0.75, Elevation=350m
- **Result**: 5% probability - Continue monitoring

### Medium Risk Example:
- **Input**: Rain=85mm, Soil=68%, Slope=25°, NDVI=0.45, Elevation=520m
- **Result**: 54% probability - Stay alert, prepare emergency kit

### High Risk Example:
- **Input**: Rain=185mm, Soil=88%, Slope=42°, NDVI=0.25, Elevation=680m
- **Result**: 84% probability - Consider evacuation if conditions worsen

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Weather data provided by WeatherAPI.com and OpenWeatherMap
- Elevation data from OpenTopoData (ASTER satellite)
- Built with Flask, TensorFlow, and modern web technologies

---

**Made with ❤️ for landslide risk reduction and community safety**