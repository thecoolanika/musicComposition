import React, { useState } from 'react';
import './App.css';
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

function App() {
  const [genre, setGenre] = useState('classical');
  const [mood, setMood] = useState('happy');
  const [tempo, setTempo] = useState(120);
  const [duration, setDuration] = useState(16);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [midiPath, setMidiPath] = useState(null);
  const [audioUrl, setAudioUrl] = useState(null);
  const [isPlaying, setIsPlaying] = useState(false);

  const handleGenerate = async () => {
    setLoading(true);
    setError(null);
    setMidiPath(null);
    setAudioUrl(null);
    setIsPlaying(false);

    try {
      const response = await axios.post(`${API_BASE_URL}/api/generate`, {
        genre,
        mood,
        tempo,
        duration
      });

      if (response.data.success) {
        setMidiPath(response.data.midi_path);
        // Create audio URL for playback
        // Note: Browser MIDI playback requires Web Audio API or a MIDI player library
        setAudioUrl(response.data.midi_path);
      } else {
        setError(response.data.error || 'Failed to generate music');
      }
    } catch (err) {
      setError(err.response?.data?.error || err.message || 'Failed to generate music');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (midiPath) {
      window.open(`${API_BASE_URL}/api/download/${encodeURIComponent(midiPath)}`, '_blank');
    }
  };

  const handlePlay = () => {
    if (midiPath && !isPlaying) {
      // For MIDI playback, we'll use a simple approach
      // In production, you'd use a MIDI player library like Tone.js or Web Audio API
      setIsPlaying(true);
      // Note: Direct MIDI playback in browser requires additional libraries
      // This is a placeholder - you'd integrate a MIDI player here
      alert('MIDI playback requires a MIDI player library. Please download the file to play it.');
      setIsPlaying(false);
    }
  };

  return (
    <div className="App">
      <div className="container">
        <header className="header">
          <h1>🎵 AI Music Composer</h1>
          <p>Create beautiful music with AI</p>
        </header>

        <div className="controls">
          <div className="control-group">
            <label htmlFor="genre">Genre</label>
            <select
              id="genre"
              value={genre}
              onChange={(e) => setGenre(e.target.value)}
            >
              <option value="classical">Classical</option>
              <option value="jazz">Jazz</option>
              <option value="pop">Pop</option>
              <option value="rock">Rock</option>
            </select>
          </div>

          <div className="control-group">
            <label htmlFor="mood">Mood</label>
            <select
              id="mood"
              value={mood}
              onChange={(e) => setMood(e.target.value)}
            >
              <option value="happy">Happy</option>
              <option value="sad">Sad</option>
              <option value="energetic">Energetic</option>
              <option value="calm">Calm</option>
            </select>
          </div>

          <div className="control-group">
            <label htmlFor="tempo">Tempo: {tempo} BPM</label>
            <input
              type="range"
              id="tempo"
              min="60"
              max="180"
              value={tempo}
              onChange={(e) => setTempo(parseInt(e.target.value))}
            />
          </div>

          <div className="control-group">
            <label htmlFor="duration">Duration: {duration} bars</label>
            <input
              type="range"
              id="duration"
              min="8"
              max="32"
              step="4"
              value={duration}
              onChange={(e) => setDuration(parseInt(e.target.value))}
            />
          </div>

          <button
            className="generate-btn"
            onClick={handleGenerate}
            disabled={loading}
          >
            {loading ? 'Generating...' : 'Generate Music'}
          </button>
        </div>

        {error && (
          <div className="error-message">
            <p>Error: {error}</p>
          </div>
        )}

        {midiPath && (
          <div className="result-panel">
            <h2>Your Composition is Ready!</h2>
            <div className="action-buttons">
              <button className="action-btn play-btn" onClick={handlePlay}>
                {isPlaying ? '⏸️ Pause' : '▶️ Play'}
              </button>
              <button className="action-btn download-btn" onClick={handleDownload}>
                ⬇️ Download MIDI
              </button>
            </div>
            <p className="info-text">
              Note: For best playback experience, download the MIDI file and use a MIDI player or DAW.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;

