import streamlit as st
import requests
import io

# Page config
st.set_page_config(page_title="TTS Generator", page_icon="🎤")

# Title
st.title("🎤 IIITH AIML - Text-to-Speech Generator")
st.markdown("""
<div style="
    background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    padding: 15px;
    border-radius: 10px;
    text-align: center;
    color: white;
    margin-bottom: 20px;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
">
    <h3 style="margin: 0; font-weight: bold;">Group 11</h3>
    <p style="margin: 5px 0 0 0; font-size: 16px;">Developed by Ramesh Reddy & Nikhil Reddy</p>
    <p style="margin: 5px 0 0 0; font-size: 16px;">Mentor: Ravi Shastry</p>
</div>
""", unsafe_allow_html=True)

# API URL
API_URL = "http://localhost:8000"

# Check API status
try:
    response = requests.get(f"{API_URL}/model")
    model_info = response.json()

    # Display model status
    col1, col2 = st.columns(2)

    with col1:
        if model_info["english"]["status"] == "loaded":
            st.success("✅ English model loaded successfully")
        else:
            st.error("❌ English model not loaded")

    with col2:
        if model_info["telugu"]["status"] == "loaded":
            st.success("✅ Telugu model loaded successfully")
        else:
            st.error("❌ Telugu model not loaded")

    # Stop if both models failed to load
    if model_info["english"]["status"] != "loaded" and model_info["telugu"]["status"] != "loaded":
        st.error("❌ No TTS models loaded")
        st.stop()

except requests.exceptions.ConnectionError:
    st.error(
        "❌ Cannot connect to TTS API. Make sure the FastAPI server is running on port 8000.")
    st.stop()

# Language selection
language = st.radio(
    "Select language:",
    options=["English", "Telugu"],
    horizontal=True
)

# Text input
placeholder = "Type your text here..." if language == "English" else "మీ టెక్స్ట్ ఇక్కడ టైప్ చేయండి..."
text_input = st.text_area(
    "Enter text to synthesize:",
    placeholder=placeholder,
    height=100
)

# Generate button
if st.button("🎵 Generate Speech", type="primary"):
    if text_input.strip():
        with st.spinner("Generating speech..."):
            try:
                # Call API
                response = requests.post(
                    f"{API_URL}/synthesize",
                    json={
                        "text": text_input,
                        "language": language.lower()
                    },
                    stream=True
                )

                if response.status_code == 200:
                    # Play audio
                    audio_bytes = response.content
                    st.audio(audio_bytes, format="audio/wav")

                    # Download button
                    st.download_button(
                        label="📥 Download Audio",
                        data=audio_bytes,
                        file_name=f"speech_{language.lower()}.wav",
                        mime="audio/wav"
                    )

                else:
                    st.error(
                        f"Error: {response.json().get('detail', 'Unknown error')}")

            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.warning("Please enter some text to synthesize.")

# Footer
# st.markdown("---")
# st.markdown("*Powered by Coqui TTS*")
