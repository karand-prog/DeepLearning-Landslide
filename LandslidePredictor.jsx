import React, { useState } from "react";
import axios from "axios";
import "./LandslidePredictor.css";

const API_URL = "http://localhost:5000/api/predict"; // Local Flask API endpoint

const LandslidePredictor = () => {
  const [formData, setFormData] = useState({
    rainfall_7d: "",
    soil_moisture: "",
    slope: "",
    ndvi: "",
    elevation: ""
  });

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: parseFloat(e.target.value) });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const response = await axios.post(API_URL, formData);
      setResult(response.data);
    } catch (error) {
      console.error("Error:", error);
      setError("Failed to get prediction. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="landslide-predictor">
      <h2>Landslide Risk Prediction</h2>
      <form onSubmit={handleSubmit}>
        <div className="input-group">
          <label htmlFor="rainfall_7d">Rainfall (7 days)</label>
          <input
            type="number"
            id="rainfall_7d"
            name="rainfall_7d"
            placeholder="Enter rainfall in mm"
            step="0.01"
            min="0"
            max="1000"
            onChange={handleChange}
            required
          />
          <span className="help-text">Typical range: 100-370 mm</span>
        </div>

        <div className="input-group">
          <label htmlFor="soil_moisture">Soil Moisture</label>
          <input
            type="number"
            id="soil_moisture"
            name="soil_moisture"
            placeholder="Enter soil moisture %"
            step="0.01"
            min="0"
            max="100"
            onChange={handleChange}
            required
          />
          <span className="help-text">Typical range: 45-95%</span>
        </div>

        <div className="input-group">
          <label htmlFor="slope">Slope</label>
          <input
            type="number"
            id="slope"
            name="slope"
            placeholder="Enter slope in degrees"
            step="0.01"
            min="0"
            max="90"
            onChange={handleChange}
            required
          />
          <span className="help-text">Typical range: 45-80 degrees</span>
        </div>

        <div className="input-group">
          <label htmlFor="ndvi">NDVI</label>
          <input
            type="number"
            id="ndvi"
            name="ndvi"
            placeholder="Enter NDVI value"
            step="0.001"
            min="-1"
            max="1"
            onChange={handleChange}
            required
          />
          <span className="help-text">Typical range: 0.5-2.0</span>
        </div>

        <div className="input-group">
          <label htmlFor="elevation">Elevation</label>
          <input
            type="number"
            id="elevation"
            name="elevation"
            placeholder="Enter elevation in meters"
            step="0.1"
            min="0"
            max="9000"
            onChange={handleChange}
            required
          />
          <span className="help-text">Typical range: 280-690 meters</span>
        </div>

        <button type="submit" disabled={loading}>
          {loading ? "Predicting..." : "Predict Risk"}
        </button>
      </form>

      {error && <div className="error-message">{error}</div>}

      {result && (
        <div className={`result-container ${result.risk_level.toLowerCase()}`}>
          <h3>Prediction Result</h3>
          <div className="risk-level">
            Risk Level: <span>{result.risk_level}</span>
          </div>
          <div className="probability">
            Probability: {result.probability.toFixed(2)}%
          </div>
          <div className="risk-factors">
            <h4>Risk Factors:</h4>
            <ul>
              {result.risk_factors.map((factor, index) => (
                <li key={index}>{factor}</li>
              ))}
            </ul>
          </div>
          <div className="recommendations">
            <h4>Recommendations:</h4>
            <ul>
              {result.recommendations.map((rec, index) => (
                <li key={index}>{rec}</li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
};

export default LandslidePredictor; 