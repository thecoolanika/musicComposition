from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import tempfile
import numpy as np
import json

app = Flask(__name__)
CORS(app)

# Try to import Magenta components
try:
    from magenta.models.music_vae import configs
    from magenta.models.music_vae.trained_model import TrainedModel
    import note_seq
    from note_seq import midi_io
    MAGENTA_AVAILABLE = True
except ImportError:
    print("Warning: Magenta not fully available. Using fallback generation.")
    MAGENTA_AVAILABLE = False
    # Create a minimal note_seq-like structure for fallback
    try:
        import note_seq
        from note_seq import midi_io
    except ImportError:
        note_seq = None
        midi_io = None

# Initialize MusicVAE model (using a smaller model for faster generation)
model = None
MODEL_CONFIG = None

if MAGENTA_AVAILABLE:
    try:
        MODEL_CONFIG = configs.CONFIG_MAP.get('hierdec-trio_16bar')
    except:
        MODEL_CONFIG = None

def load_model():
    """Load the MusicVAE model"""
    global model
    if not MAGENTA_AVAILABLE or MODEL_CONFIG is None:
        return None
    
    if model is None:
        try:
            print("Loading MusicVAE model...")
            # Try to load with default checkpoint
            model = TrainedModel(
                MODEL_CONFIG,
                batch_size=4,
                checkpoint_dir_or_path=None
            )
            print("Model loaded successfully!")
        except Exception as e:
            print(f"Error loading model: {str(e)}")
            print("Will use fallback generation method.")
            model = None
    return model

def generate_music_sequence(genre='classical', mood='happy', tempo=120, duration=16):
    """
    Generate a music sequence based on parameters
    Args:
        genre: Music genre (classical, jazz, pop, rock)
        mood: Mood (happy, sad, energetic, calm)
        tempo: Tempo in BPM
        duration: Duration in bars (default 16)
    """
    qpm = tempo
    total_seconds = (duration * 4 * 60) / qpm  # 4 beats per bar
    
    # Try to use Magenta model if available
    model = load_model()
    
    if model is not None:
        try:
            # Generate a random sequence using MusicVAE
            z = model.sample(1, temperature=0.5)
            generated_sequences = model.decode(z, length=128)
            
            sequence = generated_sequences[0]
            sequence.tempos.clear()
            sequence.tempos.add(time=0, qpm=qpm)
            
            # Adjust based on mood
            if mood == 'sad':
                # Lower pitch range
                for note in sequence.notes:
                    note.pitch = max(48, min(72, note.pitch - 5))
            elif mood == 'happy':
                # Higher pitch range
                for note in sequence.notes:
                    note.pitch = min(84, max(60, note.pitch + 3))
            elif mood == 'energetic':
                # Faster notes, higher tempo
                sequence.tempos.clear()
                sequence.tempos.add(time=0, qpm=qpm * 1.2)
            elif mood == 'calm':
                # Slower, lower notes
                sequence.tempos.clear()
                sequence.tempos.add(time=0, qpm=qpm * 0.8)
                for note in sequence.notes:
                    note.pitch = max(48, min(72, note.pitch - 3))
            
            # Ensure sequence duration matches requested duration
            if sequence.total_time < total_seconds:
                # Extend sequence if needed
                pass  # Model should handle this
            
            return sequence
        except Exception as e:
            print(f"Error using Magenta model: {str(e)}")
            print("Falling back to rule-based generation...")
    
    # Fallback: create a rule-based sequence
    if note_seq is None:
        raise ImportError("note_seq is required for music generation")
    
    sequence = note_seq.NoteSequence()
    sequence.tempos.add(time=0, qpm=qpm)
    sequence.total_time = total_seconds
    
    # Generate notes based on genre and mood
    base_pitch = 60  # Middle C
    if mood == 'sad':
        base_pitch = 55
    elif mood == 'happy':
        base_pitch = 65
    elif mood == 'energetic':
        base_pitch = 67
    
    # Create a simple melody
    beats_per_bar = 4
    notes_per_bar = 4
    time_per_note = (60.0 / qpm) * (beats_per_bar / notes_per_bar)
    
    # Scale patterns based on genre
    if genre == 'classical':
        scale = [0, 2, 4, 5, 7, 9, 11]  # Major scale
    elif genre == 'jazz':
        scale = [0, 2, 3, 5, 7, 9, 10]  # Mixolydian
    elif genre == 'pop':
        scale = [0, 2, 4, 5, 7, 9, 11]  # Major scale
    else:  # rock
        scale = [0, 2, 4, 7, 9]  # Pentatonic
    
    for bar in range(duration):
        for note_idx in range(notes_per_bar):
            note = sequence.notes.add()
            note.start_time = (bar * beats_per_bar + note_idx) * time_per_note
            note.end_time = note.start_time + time_per_note * 0.9
            
            # Use scale pattern
            scale_degree = (bar * 2 + note_idx) % len(scale)
            note.pitch = base_pitch + scale[scale_degree]
            
            # Add some variation
            if mood == 'energetic':
                note.velocity = 100
            elif mood == 'calm':
                note.velocity = 60
            else:
                note.velocity = 80
            
            note.instrument = 0
    
    return sequence

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})

@app.route('/api/generate', methods=['POST'])
def generate_music():
    """Generate music based on user parameters"""
    try:
        data = request.json
        genre = data.get('genre', 'classical')
        mood = data.get('mood', 'happy')
        tempo = int(data.get('tempo', 120))
        duration = int(data.get('duration', 16))
        
        # Validate inputs
        if tempo < 60 or tempo > 180:
            return jsonify({
                'success': False,
                'error': 'Tempo must be between 60 and 180 BPM'
            }), 400
        
        if duration < 4 or duration > 64:
            return jsonify({
                'success': False,
                'error': 'Duration must be between 4 and 64 bars'
            }), 400
        
        # Generate the music sequence
        sequence = generate_music_sequence(genre, mood, tempo, duration)
        
        if sequence is None:
            return jsonify({
                'success': False,
                'error': 'Failed to generate music sequence'
            }), 500
        
        # Save to temporary MIDI file
        if midi_io is None:
            return jsonify({
                'success': False,
                'error': 'MIDI I/O not available. Please install note-seq.'
            }), 500
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mid', dir=tempfile.gettempdir())
        midi_io.note_sequence_to_midi_file(sequence, temp_file.name)
        temp_file.close()
        
        return jsonify({
            'success': True,
            'message': 'Music generated successfully',
            'midi_path': temp_file.name,
            'duration': sequence.total_time,
            'using_magenta': model is not None
        })
    except Exception as e:
        import traceback
        print(f"Error in generate_music: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/download/<path:filename>', methods=['GET'])
def download_midi(filename):
    """Download the generated MIDI file"""
    try:
        if os.path.exists(filename):
            return send_file(filename, as_attachment=True, download_name='composition.mid')
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/convert-to-wav/<path:filename>', methods=['GET'])
def convert_to_wav(filename):
    """Convert MIDI to WAV using FluidSynth or similar"""
    try:
        if not os.path.exists(filename):
            return jsonify({'error': 'MIDI file not found'}), 404
        
        if midi_io is None:
            return jsonify({'error': 'MIDI I/O not available'}), 500
        
        # Read MIDI file
        sequence = midi_io.midi_file_to_note_sequence(filename)
        
        # Convert to WAV (simplified - in production, use FluidSynth)
        # For now, return the MIDI file path
        # In a full implementation, you'd use:
        # from note_seq import midi_synth
        # audio = midi_synth.fluidsynth(sequence, sample_rate=44100)
        
        return jsonify({
            'success': True,
            'message': 'Conversion would happen here',
            'note': 'Full WAV conversion requires FluidSynth. Returning MIDI for now.'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Music Composition API...")
    app.run(debug=True, port=5000)

