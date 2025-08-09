// Prediction Form Handling
async function handlePrediction(event) {
    event.preventDefault();
    
    const formData = collectFormData();
    if (!validateFormData(formData)) {
        return false;
    }

    try {
        // Show loading state
        const submitButton = document.querySelector('.submit-btn');
        const originalText = submitButton.innerHTML;
        submitButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
        submitButton.disabled = true;

        // Call prediction API
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });

        const data = await response.json();

        if (!data.success) {
            throw new Error(data.error || 'Prediction failed');
        }

        // Show prediction result
        showPredictionResult(data.prediction);

    } catch (error) {
        console.error('Prediction error:', error);
        alert('Error making prediction: ' + error.message);
    } finally {
        // Restore button state
        const submitButton = document.querySelector('.submit-btn');
        submitButton.innerHTML = '<i class="fas fa-calculator"></i> Calculate Prediction';
        submitButton.disabled = false;
    }

    return false;
}

function collectFormData() {
    return {
        terrain: {
            slope: parseFloat(document.querySelector('input[name="slope"]').value),
            elevation: parseFloat(document.querySelector('input[name="elevation"]').value),
            ndvi: parseFloat(document.querySelector('input[name="ndvi"]').value)
        },
        weather: {
            rainfall: parseFloat(document.querySelector('input[name="rainfall"]').value),
            soilMoisture: parseFloat(document.querySelector('input[name="soil_moisture"]').value)
        }
    };
}

function validateFormData(data) {
    // Validate terrain data
    if (isNaN(data.terrain.slope) || data.terrain.slope < 0 || data.terrain.slope > 90) {
        alert('Please enter a valid slope angle (0-90 degrees)');
        return false;
    }

    if (isNaN(data.terrain.elevation) || data.terrain.elevation < 0) {
        alert('Please enter a valid elevation');
        return false;
    }

    if (isNaN(data.terrain.ndvi) || data.terrain.ndvi < -1 || data.terrain.ndvi > 1) {
        alert('Please enter a valid NDVI value (-1 to 1)');
        return false;
    }

    // Validate weather data
    if (isNaN(data.weather.rainfall) || data.weather.rainfall < 0) {
        alert('Please enter a valid 7-day rainfall amount');
        return false;
    }

    if (isNaN(data.weather.soilMoisture) || data.weather.soilMoisture < 0 || data.weather.soilMoisture > 500) {
        alert('Please enter a valid 7-day soil moisture percentage (0-500)');
        return false;
    }

    return true;
}

function showPredictionResult(prediction) {
    // Show result section with animation
    const resultSection = document.getElementById('resultSection');
    resultSection.classList.add('show');
    
    // Update prediction result
    const predictionResult = document.getElementById('predictionResult');
    predictionResult.innerHTML = generateResultHTML(prediction);
}

function generateResultHTML(prediction) {
    return `
        <div class="prediction-result">
            <div class="result-grid">
                <div class="result-details">
                    <div class="probability-gauge">
                        <div class="gauge-container">
                            <div class="gauge" style="--percentage: ${prediction.probability}%">
                                <div class="gauge-value">${Math.round(prediction.probability)}%</div>
                            </div>
                        </div>
                        <div class="risk-level ${getRiskLevelClass(prediction.risk_level)}">
                            ${prediction.risk_level} Risk Level
                        </div>
                    </div>
                    <div class="risk-details">
                        <h3 style="color: var(--${getRiskLevelClass(prediction.risk_level)}-color);">
                            Risk Assessment
                        </h3>
                        <p>Based on the model analysis, there is a ${prediction.risk_level.toLowerCase()} risk of landslide in this area.</p>
                        <div class="risk-factors">
                            <h4>Risk Factors:</h4>
                            <ul>
                                ${prediction.risk_factors.map(factor => `<li>${factor}</li>`).join('')}
                            </ul>
                        </div>
                        <div class="recommendations">
                            <h4>Recommendations:</h4>
                            <ul>
                                ${prediction.recommendations.map(rec => `<li>${rec}</li>`).join('')}
                            </ul>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
}

function getRiskLevelClass(level) {
    switch (level.toLowerCase()) {
        case 'high':
            return 'danger';
        case 'medium':
            return 'warning';
        default:
            return 'success';
    }
}

// Add these styles to your predict.html
const styles = `
    .prediction-result {
        padding: 2rem;
        background: var(--bg-secondary);
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }

    .result-grid {
        display: grid;
        grid-template-columns: 1fr 2fr;
        gap: 2rem;
    }

    .result-image-section {
        background: var(--bg-primary);
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }

    .analyzed-image {
        width: 100%;
        height: 300px;
        border-radius: 8px;
        overflow: hidden;
        margin-top: 1rem;
    }

    .analyzed-image img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }

    .probability-gauge {
        text-align: center;
        margin-bottom: 2rem;
    }

    .gauge-container {
        width: 200px;
        height: 100px;
        margin: 0 auto 1rem;
        position: relative;
        overflow: hidden;
    }

    .gauge {
        width: 200px;
        height: 200px;
        border-radius: 50%;
        background: conic-gradient(
            var(--accent-color) calc(var(--percentage) * 1%),
            var(--bg-primary) calc(var(--percentage) * 1%)
        );
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        transform: rotate(-90deg);
    }

    .gauge::before {
        content: '';
        position: absolute;
        width: 160px;
        height: 160px;
        background: var(--bg-secondary);
        border-radius: 50%;
    }

    .gauge-value {
        position: absolute;
        font-size: 2rem;
        font-weight: bold;
        color: var(--text-primary);
        transform: rotate(90deg);
    }

    .risk-level {
        font-size: 1.2rem;
        font-weight: 600;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        display: inline-block;
    }

    .risk-level.danger {
        background-color: var(--danger-color);
        color: white;
    }

    .risk-level.warning {
        background-color: var(--warning-color);
        color: white;
    }

    .risk-level.success {
        background-color: var(--success-color);
        color: white;
    }

    .risk-details {
        margin-top: 2rem;
        padding: 1.5rem;
        background: var(--bg-primary);
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }

    .risk-factors, .recommendations {
        margin-top: 1.5rem;
    }

    .risk-factors h4, .recommendations h4 {
        color: var(--accent-color);
        margin-bottom: 1rem;
    }

    .risk-factors ul, .recommendations ul {
        list-style: none;
        padding-left: 1.5rem;
    }

    .risk-factors li, .recommendations li {
        position: relative;
        margin-bottom: 0.5rem;
        line-height: 1.6;
    }

    .risk-factors li::before, .recommendations li::before {
        content: '•';
        color: var(--accent-color);
        position: absolute;
        left: -1.5rem;
        font-weight: bold;
    }

    @media (max-width: 768px) {
        .result-grid {
            grid-template-columns: 1fr;
        }

        .analyzed-image {
            height: 200px;
        }
    }
`;

// Add styles to the page
const styleSheet = document.createElement("style");
styleSheet.textContent = styles;
document.head.appendChild(styleSheet); 