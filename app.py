import streamlit as st
from pydub import AudioSegment
import io

# --- CONFIGURATION ---
st.set_page_config(page_title="Slowed + Reverb Generator", page_icon="🎵")

# --- AUDIO PROCESSING FUNCTIONS ---
def speed_change(sound, speed=1.0):
    """
    Manually overrides the frame rate to slow down audio.
    Lowering the frame rate makes it sound deeper (lower pitch) and slower.
    """
    sound_with_altered_frame_rate = sound._spawn(sound.raw_data, overrides={
        "frame_rate": int(sound.frame_rate * speed)
    })
    return sound_with_altered_frame_rate.set_frame_rate(sound.frame_rate)

def add_reverb(sound, decay=0.5, delay_ms=50):
    """
    Simulates reverb by layering the track over itself with a slight delay and volume drop.
    """
    # Create a copy of the sound that is quieter (decay)
    delayed_sound = sound - (10 * (1 / decay)) # Reduce volume (dB calculation approximate)
    
    # We overlay the delayed sound on top of the original
    # This acts like an "echo" or "room reflection"
    # Loop it 3 times for a "richer" reverb feel
    output = sound
    for i in range(1, 4):
        # Create a delay of i * delay_ms
        delay = AudioSegment.silent(duration=delay_ms * i)
        # Add the delay to the start of the decay track
        decay_track = delay + delayed_sound
        # Overlay it
        output = output.overlay(decay_track)
    
    return output

# --- THE APP UI ---
st.title("🎵 Slowed + Reverb Generator")
st.write("Upload an MP3, and I'll slow it down and add atmospheric reverb.")

# 1. File Uploader
uploaded_file = st.file_uploader("Choose an MP3 file", type=["mp3"])

if uploaded_file is not None:
    st.audio(uploaded_file, format='audio/mp3')
    st.write("Processing... this might take a second.")

    # 2. Load the Audio
    # We use io.BytesIO because pydub expects a file-like object, 
    # and Streamlit gives us a memory buffer, not a file path.
    audio = AudioSegment.from_file(uploaded_file, format="mp3")

    # 3. Apply Effects
    # Standard "Slowed + Reverb" is usually 0.85x speed.
    slowed_audio = speed_change(audio, speed=0.85)
    
    # Add Reverb
    final_audio = add_reverb(slowed_audio)

    # 4. Export to Memory Buffer
    # We don't want to save to the hard drive (servers handle that poorly).
    # We write the file to RAM (buffer) instead.
    buffer = io.BytesIO()
    final_audio.export(buffer, format="mp3")
    buffer.seek(0) # Rewind the buffer to the beginning so it can be read

    # 5. Download Button
    st.success("Done! Your track is ready.")
    st.download_button(
        label="Download Slowed + Reverb Version",
        data=buffer,
        file_name="slowed_reverb_remix.mp3",
        mime="audio/mp3"
    )