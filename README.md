# AI Music Composition Tool

An AI-powered music composition tool that uses Google's Magenta (MusicVAE) to generate music based on user parameters like mood, tempo, and genre.

## Features

- 🎵 AI-powered music generation using Magenta's MusicVAE model
- 🎛️ Customizable parameters: genre, mood, tempo, and duration
- 🎧 Playback functionality (MIDI playback)
- 💾 Export compositions as MIDI files
- 🎨 Modern, user-friendly React interface
- 🔧 Flask backend API

## Project Structure

```
musicComposition/
├── backend/
│   └── app.py              # Flask API server
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── App.js          # Main React component
│   │   ├── App.css         # Styles
│   │   ├── index.js        # React entry point
│   │   └── index.css       # Global styles
│   └── package.json
├── requirements.txt        # Python dependencies
└── README.md
```

## Setup Instructions

### Backend Setup

1. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Download Magenta models (first run will download automatically, but you can also download manually):
```bash
# The model will be downloaded automatically on first use
# Or download manually from: https://github.com/magenta/magenta/tree/main/magenta/models/music_vae
```

4. Start the Flask server:
```bash
cd backend
python app.py
```

The API will be available at `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The frontend will be available at `http://localhost:3000`

## Usage

1. Open the web interface in your browser
2. Select your preferred parameters:
   - **Genre**: Classical, Jazz, Pop, or Rock
   - **Mood**: Happy, Sad, Energetic, or Calm
   - **Tempo**: Adjust the slider (60-180 BPM)
   - **Duration**: Choose the length in bars (8-32 bars)
3. Click "Generate Music"
4. Once generated, you can:
   - Play the composition (requires MIDI player)
   - Download the MIDI file

## API Endpoints

- `GET /api/health` - Health check
- `POST /api/generate` - Generate music with parameters
  - Body: `{ "genre": "classical", "mood": "happy", "tempo": 120, "duration": 16 }`
- `GET /api/download/<path>` - Download generated MIDI file
- `GET /api/convert-to-wav/<path>` - Convert MIDI to WAV (placeholder)

## Technical Details

### Music Generation

The tool uses Google's Magenta MusicVAE model, specifically the `hierdec-trio_16bar` configuration. The model generates musical sequences that are then adjusted based on the user's mood and tempo preferences.

### Limitations

- MIDI playback in the browser requires additional libraries (Tone.js, Web Audio API, or a MIDI player)
- WAV conversion requires FluidSynth (not included in this basic setup)
- Model download happens on first run (may take time)
- Generation quality depends on the model checkpoint used

## Future Enhancements

- [ ] Add real-time MIDI playback using Web Audio API
- [ ] Implement WAV export with FluidSynth
- [ ] Add more genre-specific models
- [ ] Support for custom chord progressions
- [ ] Music visualization
- [ ] Save/load compositions
- [ ] User accounts and composition history

## Dependencies

### Backend
- Flask: Web framework
- Magenta: Music generation models
- Note-seq: Music sequence manipulation
- TensorFlow: Deep learning framework

### Frontend
- React: UI framework
- Axios: HTTP client

## License

This project is for educational purposes. Magenta models are subject to their respective licenses.

## Troubleshooting

### Model Download Issues
If the model fails to download automatically, you may need to:
1. Check your internet connection
2. Download models manually from the Magenta repository
3. Set the checkpoint path in `app.py`

### TensorFlow Issues
If you encounter TensorFlow compatibility issues:
- Ensure you're using Python 3.8-3.11
- Try installing TensorFlow 2.13.0 specifically
- On Apple Silicon (M1/M2), you may need TensorFlow-Metal

### Port Conflicts
If ports 5000 or 3000 are in use:
- Change the Flask port in `backend/app.py`
- Change the React port by setting `PORT=3001 npm start`

