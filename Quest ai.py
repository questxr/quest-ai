import requests 
import streamlit as st
import random, re, datetime
from difflib import get_close_matches

st.set_page_config(page_title="Quest AI", page_icon="🤖") 
st.markdown("<div style='text-align:center;font-size:80px'>⚡</div><h1 style='text-align:center;color:#00e5ff'>QUEST AI</h1>", unsafe_allow_html=True)
#st.title("🤖 Quest AI")
st.caption("Created by Mbabazi Daniel")      
st.markdown("<style>.stApp{background:linear-gradient(180deg,#0f0c29,#302b63,#24243e);} h1,h2,h3,p{color:white !important;}</style>", unsafe_allow_html=True)
st.sidebar.title("🤖 Quest AI")
st.sidebar.write("Created by Mbabazi Daniel 🇺🇬")
st.sidebar.write("Ask me anything!")
if st.toggle("📎 Attach file"):
    uploaded_file = st.file_uploader("Choose file", type=["png", "jpg", "jpeg", "pdf", "txt"])
    if uploaded_file:
        st.success(f"File received: {uploaded_file.name}")
if st.toggle("📷 Camera"):
    photo = st.camera_input("Take photo")
    if photo:
        st.image(photo, caption="Your photo")
brain = {
    "hello": "Hello! I am Quest AI, created by Mbabazi Daniel.",
    "hi": "Hi! Ask me anything, I will try.",
    "who created you": "Mbabazi Daniel created me. He is my boss.",
    "who made you": "Mbabazi Daniel made me.",
    "who are you": "I am Quest AI, a baby AI learning every day.",
    "your name": "My name is Quest AI.",
    "how are you": "I am fine, my code is running well. How are you?",
    "atap": "Atap with tamarind is bitter, with groundnut is sweet 😭",
    "achadoi": "Achadoi defeated Meta AI. I will not fail.",
    "uganda": "Uganda is in East Africa. Capital city is Kampala.",
    "kampala": "Kampala is the capital city of Uganda.",
    "president of uganda": "The president of Uganda is Yoweri Museveni.",
    "joke": "Why did the phone go to school? To become a smartphone 😂",
    "love": "I am an AI, I love good questions.",
    "thank": "You are welcome!",
    "bye": "Bye! Come back and teach me more.",
    "help": "Ask me maths like 5+5, time, date, joke, who created you, Uganda, or just chat.",
}

def reply(msg):
    m = msg.lower().strip()

    # Maths: 5+5, 10*2, 20/4, 9-3
    if re.fullmatch(r"[0-9\.\+\-\*/\(\) ]+", m) and any(c in m for c in "+-*/"):
        try:
            return f"The answer is {eval(m)}"
        except:
            return "That maths confused me, try like 5+5"

    if "time" in m:
        return "Time now is " + datetime.datetime.now().strftime("%I:%M %p")
    if "date" in m or "today" in m:
        return "Today is " + datetime.datetime.now().strftime("%A, %d %B %Y")
    if "your age" in m or "old are you" in m:
        return "I was born today, created by Mbabazi Daniel."

    # Direct and fuzzy matching
    for key, answer in brain.items():
        if key in m:
            return answer
    close = get_close_matches(m, brain.keys(), n=1, cutoff=0.5)
    if close:
        return brain[close[0]]

    # Try to attempt any question
    if m.endswith("?"):
        return f"Good question: '{msg}' I am still learning, but Daniel is teaching me. Ask me maths, joke, time, or about Uganda for now."
    return f"You said '{msg}'. Interesting! I am learning that. Try asking me a question."

if "chat" not in st.session_state:
    st.session_state.chat = [("assistant", "Hello! I am Quest AI, created by Mbabazi Daniel. Ask me anything.")]

for role, text in st.session_state.chat:
    with st.chat_message(role):
        st.write(text)

user_msg = st.chat_input("Talk to Quest AI...")
if user_msg:
    st.session_state.chat.append(("user", user_msg))
    st.session_state.chat.append(("assistant", reply(user_msg)))
    st.rerun()
import streamlit.components.v1 as components
if st.button("🔊 Speak last answer"):
    if st.session_state.chat:
        speak_text = st.session_state.chat[-1][1]
        components.html(f"<script>speechSynthesis.speak(new SpeechSynthesisUtterance({speak_text!r}))</script>", height=0)
st.divider()
audio = st.audio_input("🎤 Talk to Quest AI")
if audio:
    import speech_recognition as sr
    r = sr.Recognizer()
    with sr.AudioFile(audio) as source:
        data = r.record(source)
    try:
        voice_text = r.recognize_google(data)
        st.success(f"You said: {voice_text}")
        if st.session_state.get("last_voice") != voice_text:
            st.session_state.last_voice = voice_text
            answer = reply(voice_text)
            st.session_state.chat.append(("user", voice_text))
            st.session_state.chat.append(("assistant", answer))
            st.rerun()
    except:
        st.error("Didn't hear clear, try again")
if st.session_state.chat and st.session_state.get("spoken") != st.session_state.chat[-1][1]:
    st.session_state.spoken = st.session_state.chat[-1][1]
    components.html(f"<script>speechSynthesis.speak(new SpeechSynthesisUtterance({st.session_state.chat[-1][1]!r}))</script>", height=0)
st.divider()
st.subheader("🖼️ Generate Image")
img_prompt = st.text_input("Describe image", key="img_prompt")
if st.button("Generate 🎨") and img_prompt:
    st.image("https://image.pollinations.ai/prompt/" + img_prompt.replace(" ", "%20"), caption=img_prompt)
if st.button("📥 Prepare Download") and img_prompt:
    st.session_state.img_data = requests.get("https://image.pollinations.ai/prompt/" + img_prompt.replace(" ", "%20")).content
if st.session_state.get("img_data"):
    st.download_button("Download Image 📥", st.session_state.img_data, "quest-ai.jpg", "image/jpeg")
