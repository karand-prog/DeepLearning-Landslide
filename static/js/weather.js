// Weather API integration
async function fetchWeatherData() {
    try {
        const location = document.getElementById('location').value || 'Purna,Maharashtra';
        const loadingIndicator = createLoadingIndicator();
        const weatherCard = document.querySelector('.parameter-card:nth-child(2)');
        weatherCard.appendChild(loadingIndicator);

        const data = await fetchWeatherAPI(location);
        const { totalRainfall, avgHumidity } = calculateWeatherMetrics(data);
        updateWeatherInputs(totalRainfall, avgHumidity);
        updateWeatherSummary(data, totalRainfall, avgHumidity);

    } catch (error) {
        console.error('Error fetching weather data:', error);
        alert('Error fetching weather data. Please try again.');
    } finally {
        removeLoadingIndicator();
    }
}

// Helper Functions
function createLoadingIndicator() {
    const loadingIndicator = document.createElement('div');
    loadingIndicator.className = 'loading-indicator';
    loadingIndicator.innerHTML = `
        <i class="fas fa-spinner fa-spin"></i>
        Fetching weather data...
    `;
    return loadingIndicator;
}

async function fetchWeatherAPI(location) {
    const response = await fetch(`/api/weather?location=${encodeURIComponent(location)}`);
    const data = await response.json();
    
    if (data.error) {
        throw new Error(data.error.message);
    }
    
    return data;
}

function calculateWeatherMetrics(data) {
    let totalRainfall = data.current.precip_mm;
    let totalHumidity = data.current.humidity;
    
    data.forecast.forecastday.forEach(day => {
        totalRainfall += day.day.totalprecip_mm;
        totalHumidity += day.day.avghumidity;
    });

    const avgHumidity = Math.min(100, Math.round(totalHumidity / (data.forecast.forecastday.length + 1)));
    
    return { totalRainfall, avgHumidity };
}

function updateWeatherInputs(totalRainfall, avgHumidity) {
    const rainfallInput = document.querySelector('input[name="rainfall"]');
    const soilMoistureInput = document.querySelector('input[name="soil_moisture"]');
    
    animateValue(rainfallInput, parseFloat(rainfallInput.value) || 0, totalRainfall, 1000);
    animateValue(soilMoistureInput, parseFloat(soilMoistureInput.value) || 0, avgHumidity, 1000);
}

function updateWeatherSummary(data, totalRainfall, avgHumidity) {
    const weatherSummary = createWeatherSummary(data, totalRainfall, avgHumidity);
    const existingSummary = document.querySelector('.weather-summary');
    
    if (existingSummary) {
        existingSummary.replaceWith(weatherSummary);
    } else {
        document.querySelector('.parameter-card:nth-child(2)').appendChild(weatherSummary);
    }
}

function createWeatherSummary(data, totalRainfall, avgHumidity) {
    const weatherSummary = document.createElement('div');
    weatherSummary.className = 'weather-summary';
    weatherSummary.innerHTML = `
        <div class="summary-card">
            <h4>7-Day Weather Summary</h4>
            <p><i class="fas fa-cloud-rain"></i> Total Rainfall: ${totalRainfall.toFixed(1)} mm</p>
            <p><i class="fas fa-tint"></i> Avg. Humidity: ${avgHumidity}%</p>
            <small>Data from: ${data.location.name}, ${data.location.region}</small>
        </div>
    `;
    return weatherSummary;
}

function removeLoadingIndicator() {
    const loadingIndicator = document.querySelector('.loading-indicator');
    if (loadingIndicator) {
        loadingIndicator.remove();
    }
}

// Animation Functions
function animateValue(element, start, end, duration) {
    const range = end - start;
    const startTime = performance.now();
    
    function updateValue(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        const value = start + (range * progress);
        element.value = value.toFixed(1);
        
        if (progress < 1) {
            requestAnimationFrame(updateValue);
        }
    }
    
    requestAnimationFrame(updateValue);
}

// Initialize Weather Form
function initializeWeatherForm() {
    document.querySelector('.parameter-card:nth-child(2)').insertAdjacentHTML('afterbegin', `
        <div class="form-group">
            <label>Location
                <span class="info-tooltip" data-tooltip="Location for weather data">
                    <i class="fas fa-info-circle"></i>
                </span>
            </label>
            <div class="location-input">
                <input type="text" class="form-control" id="location" placeholder="Enter city name">
                <button type="button" class="fetch-btn" onclick="fetchWeatherData()">
                    <i class="fas fa-sync-alt"></i> Fetch Weather
                </button>
            </div>
        </div>
    `);
} 