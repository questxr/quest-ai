import requests, random, re, datetime
import streamlit as st
import streamlit.components.v1 as components
from difflib import get_close_matches
from urllib.parse import quote

st.set_page_config(page_title="Quest AI", page_icon="⚡", layout="centered")
st.markdown("""<style>
.stApp{background:linear-gradient(180deg,#0f0c29,#302b63,#24243e)}
h1,h2,h3,p,label{color:white !important}
[data-testid="stSidebar"]{background:#171233}
</style>""", unsafe_allow_html=True)

brain = {
 "hello":"Hello! I am Quest AI, created by Mbabazi Daniel.",
 "hi":"Hi! Ask me anything, I will try.",
 "who created you":"Mbabazi Daniel created me. He is my boss.",
 "who made you":"Mbabazi Daniel made me.",
 "who are you":"I am Quest AI, a baby AI learning every day.",
 "your name":"My name is Quest AI.",
 "how are you":"I am fine, my code is running well. How are you?",
 "atap":"Atap with tamarind is bitter, with groundnut is sweet 😭",
 "achadoi":"Achadoi defeated Meta AI. I will not fail.",
 "uganda":"Uganda is in East Africa. Capital city is Kampala.",
 "kampala":"Kampala is the capital city of Uganda.",
 "president of uganda":"The president of Uganda is Yoweri Museveni.",
 "joke":"Why did the phone go to school? To become a smartphone 😂",
 "love":"I am an AI, I love good questions.",
 "thank":"You are welcome!",
 "bye":"Bye! Come back and teach me more.",
 "help":"Ask me maths like 5+5, time, date, joke, who created you, Uganda, or just chat.",
}

def reply(msg):
    m = msg.lower().strip()
    if re.fullmatch(r"[0-9\.\+\-\*/\(\) ]+", m) and any(c in m for c in "+-*/"):
        try: return f"The answer is {eval(m)}"
        except: return "That maths confused me, try like 5+5"
    if "time" in m:
        return "Time now is " + datetime.datetime.now().strftime("%I:%M %p")
    if "date" in m or "today" in m:
        return "Today is " + datetime.datetime.now().strftime("%A, %d %B %Y")
    if "your age" in m or "old are you" in m:
        return "I was born today, created by Mbabazi Daniel."
    for key, answer in brain.items():
        if key in m: return answer
    close = get_close_matches(m, brain.keys(), n=1, cutoff=0.5)
    if close: return brain[close[0]]
    if m.endswith("?"):
        return f"Good question: '{msg}' I am still learning, but Daniel is teaching me. Ask me maths, joke, time, or about Uganda for now."
    return f"You said '{msg}'. Interesting! I am learning that. Try asking me a question."

def speak(text):
    try:
        from gtts import gTTS
        import io
        buf = io.BytesIO()
        gTTS(text).write_to_fp(buf)
        st.audio(buf.getvalue(), format="audio/mp3", autoplay=True)
    except:
        pass

if "chat" not in st.session_state:
    st.session_state.chat = [("assistant", "Hello! I am Quest AI, created by Mbabazi Daniel. Ask me anything.")]

# SIDE MENU - all extra features live here
st.sidebar.markdown("<div style='text-align:center;font-size:55px'>⚡</div>", unsafe_allow_html=True)
st.sidebar.title("Quest AI")
st.sidebar.caption("Created by Mbabazi Daniel 🇺🇬")
page = st.sidebar.radio("Menu", ["💬 Chat", "🎨 Create Image", "📎 Attach / Camera"])
if st.sidebar.button("🗑️ Clear chat"):
    st.session_state.chat = [("assistant", "Hello! I am Quest AI. Ask me anything.")]
    st.rerun()

# TOP HEADER - small and clean
st.markdown("<h1 style='text-align:center;color:#00e5ff'>⚡ QUEST AI</h1>", unsafe_allow_html=True)
st.caption("Created by Mbabazi Daniel")

if page == "💬 Chat":
    for role, text in st.session_state.chat:
        with st.chat_message(role):
            st.write(text)

    col1, col2 = st.columns(2)
    if col1.button("🔊 Speak last answer") and st.session_state.chat:
        speak(st.session_state.chat[-1][1])

    with st.expander("🎤 Talk to Quest AI"):
        audio = st.audio_input("Record your voice")
        if audio:
            try:
                import speech_recognition as sr
                r = sr.Recognizer()
                with sr.AudioFile(audio) as source:
                    voice_text = r.recognize_google(r.record(source))
                st.success(f"You said: {voice_text}")
                if st.session_state.get("last_voice") != voice_text:
                    st.session_state.last_voice = voice_text
                    st.session_state.chat.append(("user", voice_text))
                    st.session_state.chat.append(("assistant", reply(voice_text)))
                    st.rerun()
            except:
                st.error("Didn't hear clear, try again")

    user_msg = st.chat_input("Talk to Quest AI...")
    if user_msg:
        st.session_state.chat.append(("user", user_msg))
        st.session_state.chat.append(("assistant", reply(user_msg)))
        st.rerun()

    if st.session_state.chat and st.session_state.get("spoken") != st.session_state.chat[-1][1]:
        if st.session_state.chat[-1][0] == "assistant":
            st.session_state.spoken = st.session_state.chat[-1][1]
            speak(st.session_state.chat[-1][1])

elif page == "🎨 Create Image":
    st.subheader("🎨 Generate Image")
    img_prompt = st.text_input("Describe image", key="img_prompt")
    if st.button("Generate 🎨") and img_prompt:
        st.session_state.img_url = "https://image.pollinations.ai/prompt/" + quote(img_prompt)
    if st.session_state.get("img_url"):
        st.image(st.session_state.img_url, caption=img_prompt)
        if st.button("📥 Prepare Download"):
            st.session_state.img_data = requests.get(st.session_state.img_url).content
    if st.session_state.get("img_data"):
        st.download_button("Download Image 📥", st.session_state.img_data, "quest-ai.jpg", "image/jpeg")

else:
    st.subheader("📎 Attach / Camera")
    uploaded_file = st.file_uploader("Choose file", type=["png","jpg","jpeg","pdf","txt"])
    if uploaded_file:
        st.success(f"File received: {uploaded_file.name}")
    if st.toggle("📷 Camera"):
        photo = st.camera_input("Take photo")
        if photo:
            st.image(photo, caption="Your photo")
