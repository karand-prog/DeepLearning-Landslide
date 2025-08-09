import React from 'react';
import LandslidePredictor from './components/LandslidePredictor';
import './App.css';

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <h1>Landslide Risk Assessment System</h1>
      </header>
      <main>
        <LandslidePredictor />
      </main>
      <footer>
        <p>© 2024 Landslide Risk Assessment System. All rights reserved.</p>
      </footer>
    </div>
  );
}

export default App; 