import io
from gtts import gTTS

LANGUAGE_MAP = {
    "English": "en",
    "Hindi (हिन्दी)": "hi",
    "Spanish (Español)": "es",
    "French (Français)": "fr",
    "German (Deutsch)": "de",
    "Bengali (বাংলা)": "bn",
    "Tamil (தமிழ்)": "ta",
    "Telugu (తెలుగు)": "te",
    "Marathi (मराठी)": "mr"
}

def get_lang_code(language_name: str) -> str:
    """Returns the ISO 639-1 language code for gTTS."""
    return LANGUAGE_MAP.get(language_name, "en")

def generate_speech_audio(text: str, lang: str = "en") -> io.BytesIO:
    """
    Synthesizes speech from text using Google TTS and returns a BytesIO buffer.
    """
    if not text or not text.strip():
        text = "No audio summary available."
    
    # Truncate extremely long text for TTS to ensure quick responsiveness
    if len(text) > 1500:
        text = text[:1500] + "... Please check your full written report."
        
    fp = io.BytesIO()
    tts = gTTS(text=text, lang=lang, slow=False)
    tts.write_to_fp(fp)
    fp.seek(0)
    return fp
