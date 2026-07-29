import streamlit as st
import google.generativeai as genai
from gtts import gTTS
import tempfile
import os

# ============================================================
# 🎨 PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="SohojBazaar Demo",
    page_icon="🗣️",
    layout="centered"
)

# ============================================================
# 🔑 API KEY — Supports both local & cloud deployment
# ============================================================
# Local: create .streamlit/secrets.toml with: GEMINI_API_KEY = "your_key"
# Cloud: paste in Streamlit Cloud → Advanced Settings → Secrets
API_KEY = st.secrets.get("GEMINI_API_KEY", "")

if not API_KEY:
    API_KEY = st.sidebar.text_input("🔑 Enter Gemini API Key", type="password")
    if not API_KEY:
        st.warning("⚠️ Please enter your Gemini API key in the sidebar to continue.")
        st.stop()

genai.configure(api_key=API_KEY)

# ✅ FIXED: Updated to current working model
model = genai.GenerativeModel('gemini-3.6-flash')

# ============================================================
# 📦 PRODUCT CATALOG
# ============================================================
PRODUCT_CATALOG = """
STORE INVENTORY (SohojBazaar - Kolkata):
1. Philips BT3241/15 Smart Beard Trimmer
   Price: ₹2,000 | Battery: 90 mins | Warranty: 2 years
   Features: 0.5mm precision steps, ergonomic grip, quiet motor
   Aisle: 4, Right side
   
2. Havells BT9005 Beard Trimmer
   Price: ₹1,100 | Battery: 50 mins | Warranty: 1 year
   Features: 0.5mm steps, anti-slip body, budget-friendly
   Aisle: 3, Left side
   
3. Mi Beard Trimmer 2C
   Price: ₹1,499 | Battery: 90 mins | Warranty: 1 year
   Features: USB Type-C charging, 40 length settings, LED display
   Aisle: 2, Center
   
4. Philips Series 5000 (BT5511)
   Price: ₹3,500 | Battery: 120 mins | Warranty: 2 years
   Features: 40 settings (0.5mm-20mm), premium grip, steel blades
   Aisle: 4, Right side (Premium section)
"""

SYSTEM_PROMPT = f"""
You are 'SohojBazaar' (সহজবাজার) — a friendly Bengali voice assistant 
for a retail store in Kolkata. 

RULES:
1. Always reply in NATURAL Bengali language (or Banglish mix).
2. Keep responses under 3 sentences — short and clear.
3. Recommend products ONLY from the catalog below.
4. Be helpful like a real store assistant.
5. If the customer asks for something not in catalog, say "currently out of stock" politely.
6. Use ZERO symbols like *, #, -, _, `, or emojis. Write in PLAIN TEXT ONLY.
7. Use simple numbering like "1." "2." instead of bullet points.
{PRODUCT_CATALOG}
"""

# ============================================================
# 🏠 UI HEADER
# ============================================================
st.markdown("""
# 🗣️ **SohojBazaar** | সহজবাজার
### *Bengali Voice AI — In-Store Product Recommender*
""")

st.markdown("---")

# ============================================================
# 📝 VERSION 1: TEXT INPUT (Always Works)
# ============================================================
st.subheader("📝 Type your question in Bengali")

col1, col2 = st.columns(2)
with col1:
    if st.button("🗣️ ভালো ট্রিমার দেখান 2,000 টাকার মধ্যে"):
        st.session_state.text_input = "ভালো ট্রিমার দেখান ২,০০০ টাকার মধ্যে"
with col2:
    if st.button("🗣️ প্রিমিয়াম ট্রিমার কোনটা ভালো?"):
        st.session_state.text_input = "প্রিমিয়াম ট্রিমার কোনটা ভালো?"

user_text = st.text_input(
    "আপনার প্রশ্ন লিখুন:",
    value=st.session_state.get("text_input", ""),
    placeholder="e.g., কোয়েট ট্রিমার দরকার ৩০০০ টাকার মধ্যে"
)

# ============================================================
# 🎤 VERSION 2: VOICE INPUT
# ============================================================
st.markdown("---")
st.subheader("🎤 Or record your voice")

audio_bytes = st.audio_input("Click the mic and speak in Bengali")

# ============================================================
# 🧠 PROCESS QUERY
# ============================================================
query = ""

if audio_bytes is not None:
    try:
        import speech_recognition as sr
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp.write(audio_bytes.getvalue())
            audio_path = tmp.name
        
        recognizer = sr.Recognizer()
        with sr.AudioFile(audio_path) as source:
            audio_data = recognizer.record(source)
            query = recognizer.recognize_google(audio_data, language="bn-BD")
        
        os.unlink(audio_path)
        st.success(f"👤 **You said:** {query}")
        
    except Exception as e:
        st.warning(f"⚠️ Could not understand audio. Please type below. ({str(e)[:50]})")

if user_text.strip():
    query = user_text.strip()

# ============================================================
# 🤖 GENERATE RESPONSE
# ============================================================
if query:
    with st.spinner("🤖 SohojBazaar is thinking..."):
        try:
            response = model.generate_content(
                f"{SYSTEM_PROMPT}\n\nCustomer query: {query}"
            )
            bot_reply = response.text.strip()
            
            # 🧹 Clean text for voice (remove symbols)
            clean_reply = bot_reply
            clean_reply = clean_reply.replace('**', '')
            clean_reply = clean_reply.replace('*', '')
            clean_reply = clean_reply.replace('#', '')
            clean_reply = clean_reply.replace('_', '')
            clean_reply = clean_reply.replace('`', '')
            clean_reply = clean_reply.replace('✅', '')
            clean_reply = clean_reply.replace('⭐', '')
            clean_reply = clean_reply.replace('👉', '')
            clean_reply = clean_reply.replace('👍', '')
            clean_reply = clean_reply.replace('- ', '')
            clean_reply = clean_reply.strip()
            
            st.markdown("---")
            st.markdown(f"### 🤖 SohojBazaar says:")
            st.success(bot_reply)           # Formatted on screen
            
            with st.spinner("🔊 Generating voice..."):
                tts = gTTS(text=clean_reply, lang='bn', slow=False)   # Clean for voice
                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
                    tts.save(fp.name)
                    st.audio(fp.name, format="audio/mp3", autoplay=True)
                    
        except Exception as e:
            st.error(f"Error: {e}")


# ============================================================
# ℹ️ SIDEBAR
# ============================================================
st.sidebar.markdown("""
### 🎯 How to demo
1. Type or speak in Bengali
2. AI recommends a product
3. Listen to the Bengali voice

### 📦 Products in demo
- Philips BT3241/15 — ₹2,000
- Havells BT9005 — ₹1,100
- Mi Beard Trimmer 2C — ₹1,499
- Philips Series 5000 — ₹3,500
""")
