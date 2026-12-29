import requests, re, datetime
import streamlit as st
from urllib.parse import quote
from google import genai

st.set_page_config(page_title="Quest AI", page_icon="⚡", layout="centered")

st.markdown("""<style>
.stApp{
background:
radial-gradient(circle at 15% 20%, rgba(0,229,255,.35), transparent 28%),
radial-gradient(circle at 85% 15%, rgba(255,0,200,.28), transparent 30%),
radial-gradient(circle at 50% 90%, rgba(0,255,170,.22), transparent 35%),
linear-gradient(135deg,#020617,#071a33,#0b0033,#001f2e);
background-size:180% 180%;
animation:questBg 14s ease infinite;
}
@keyframes questBg{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
.stApp::before{content:"";position:fixed;inset:0;background-image:linear-gradient(rgba(0,229,255,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(0,229,255,.07) 1px,transparent 1px);background-size:42px 42px;pointer-events:none}
h1,h2,h3,p,label{color:white !important}
h1{text-shadow:0 0 18px #00e5ff,0 0 45px #ff00c8}
[data-testid="stSidebar"]{background:rgba(2,10,30,.92) !important;border-right:1px solid rgba(0,229,255,.35)}
[data-testid="stChatMessage"]{background:rgba(255,255,255,.07);border:1px solid rgba(0,229,255,.25);border-radius:18px;backdrop-filter:blur(8px)}
.stButton>button{background:linear-gradient(90deg,#00c6ff,#ff00c8);color:white;border:none;border-radius:14px;font-weight:bold}
</style>""", unsafe_allow_html=True)

brain={
 "who created you":"Mbabazi Daniel created me. He is my boss.",
 "who made you":"Mbabazi Daniel made me.",
 "who are you":"I am Quest AI, created by Mbabazi Daniel.",
 "your name":"My name is Quest AI.",
 "atap":"Atap with tamarind is bitter, with groundnut is sweet 😭",
 "achadoi":"Achadoi defeated Meta AI. I will not fail.",
}

def gemini_reply(msg):
    try:
                  client=genai.Client(api_key=st.secrets["GEMINI_API_KEY"]);history=" ".join([f"{r}: {t}" for r,t in st.session_state.get("chat",[])[-10:]]);prompt=f"You are Quest AI, created by Mbabazi Daniel from Uganda. Be friendly, smart and clear. Answer in same language as user.\nPrevious chat: {history}\nUser: {msg} Never introduce yourself unless asked who you are. Answer the question directly, step by step, show working for maths and physics.";return client.models.generate_content(model="gemini-3.5-flash-lite",contents=prompt).text
    except Exception as e:
        return f"Gemini error boss: {e}"

def reply(msg):
    m=msg.lower().strip()
    if re.fullmatch(r"[0-9\.\+\-\*/\(\) ]+",m) and any(c in m for c in "+-*/"):
        try: return f"The answer is {eval(m)}"
        except: return "That maths confused me, try like 5+5"
    if "time" in m: return "Time now is "+datetime.datetime.now().strftime("%I:%M %p")
    if "date" in m or "today" in m: return "Today is "+datetime.datetime.now().strftime("%A, %d %B %Y")
    for k,v in brain.items():
        if k in m: return v
    return gemini_reply(msg)

def speak(text):
    try:
        from gtts import gTTS
        import io
        buf=io.BytesIO(); gTTS(text[:300]).write_to_fp(buf)
        st.audio(buf.getvalue(),format="audio/mp3",autoplay=True)
    except: pass

if "chat" not in st.session_state:
    st.session_state.chat=[("assistant","Hello! I am Quest AI, created by Mbabazi Daniel. Ask me anything.")]

st.sidebar.markdown("<div style='text-align:center;font-size:55px'>⚡</div>",unsafe_allow_html=True)
st.sidebar.title("Quest AI")
st.sidebar.caption("Created by Mbabazi Daniel 🇺🇬")
page = st.sidebar.radio("Menu", ["💬 Chat", "🎨 Create Image", "📎 Attach / Camera", "🧹 Clear chat", "🖼️ Images", "📚 Library", "🎨 Customize", "📁 Projects", "🌐 Remote", "🧭 Explore"])
if page == "🧹 Clear chat":
    st.session_state.chat = [("assistant", "Hello! I am Quest AI, created by Mbabazi Daniel. Ask me anything.")]
    st.rerun()

st.markdown("<h1 style='text-align:center;color:#00e5ff'>⚡ QUEST AI</h1>",unsafe_allow_html=True)
st.caption("Created by Mbabazi Daniel")

if page=="💬 Chat":
    for role,text in st.session_state.chat:
        with st.chat_message(role): st.write(text)
    if st.button("🔊 Speak last answer") and st.session_state.chat:
        speak(st.session_state.chat[-1][1])
    with st.expander("🎤 Talk to Quest AI"):
        audio=st.audio_input("Record your voice")
        if audio:
            try:
                import speech_recognition as sr
                r=sr.Recognizer()
                with sr.AudioFile(audio) as s: voice=r.recognize_google(r.record(s))
                st.success(f"You said: {voice}")
                if st.session_state.get("last_voice")!=voice:
                    st.session_state.last_voice=voice
                    st.session_state.chat.append(("user",voice))
                    st.session_state.chat.append(("assistant",reply(voice))); st.rerun()
            except: st.error("Didn't hear clear, try again")
    user_msg=st.chat_input("Talk to Quest AI...")
    if user_msg:
        st.session_state.chat.append(("user",user_msg))
        with st.spinner("Quest AI thinking..."):
            st.session_state.chat.append(("assistant",reply(user_msg)))
        st.rerun()

elif page=="🎨 Create Image":
    st.subheader("🎨 Generate Image")
    p=st.text_input("Describe image",key="img_prompt")
    if st.button("Generate 🎨") and p:
        st.session_state.img_url="https://image.pollinations.ai/prompt/"+quote(p)
    if st.session_state.get("img_url"):
        st.image(st.session_state.img_url,caption=p)
        if st.button("📥 Prepare Download"):
            st.session_state.img_data=requests.get(st.session_state.img_url).content
    if st.session_state.get("img_data"):
        st.download_button("Download Image 📥",st.session_state.img_data,"quest-ai.jpg","image/jpeg")

else:
    st.subheader("📎 Attach / Camera")
    f=st.file_uploader("Choose file",type=["png","jpg","jpeg","pdf","txt"])
    if f: st.success(f"File received: {f.name}")
    if st.toggle("📷 Camera"):
        photo=st.camera_input("Take photo")
        if photo: st.image(photo,caption="Your photo")
