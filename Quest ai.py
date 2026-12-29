import requests, re, datetime
import streamlit as st
from urllib.parse import quote
from google import genai

st.set_page_config(page_title="Quest AI", page_icon="⚡", layout="centered")

st.markdown("""<style>
.stApp{background:radial-gradient(circle at 15% 20%, rgba(0,229,255,.35), transparent 28%),radial-gradient(circle at 85% 15%, rgba(255,0,200,.28), transparent 30%),radial-gradient(circle at 50% 90%, rgba(0,255,170,.22), transparent 35%),linear-gradient(135deg,#020617,#071a33,#0b0033,#001f2e);background-size:180% 180%;animation:questBg 14s ease infinite}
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

if "chat" not in st.session_state:
    st.session_state.chat=[("assistant","Hello! I am Quest AI, created by Mbabazi Daniel. Ask me anything.")]
if "images" not in st.session_state: st.session_state.images=[]
if "library" not in st.session_state: st.session_state.library=[]
if "projects" not in st.session_state: st.session_state.projects=[]
if "style" not in st.session_state: st.session_state.style="Friendly, smart and clear"

def gemini_reply(msg):
    try:
        client=genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
        history=" ".join([f"{r}: {t}" for r,t in st.session_state.get("chat",[])[-10:]])
        prompt=f"You are Quest AI, created by Mbabazi Daniel from Uganda. Style: {st.session_state.style}. Answer in same language as user.\nPrevious chat: {history}\nUser: {msg}\nNever introduce yourself unless asked who you are. Answer directly, step by step, show working for maths and physics."
        return client.models.generate_content(model="gemini-3.5-flash-lite",contents=prompt).text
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

st.sidebar.markdown("<div style='text-align:center;font-size:55px'>⚡</div>",unsafe_allow_html=True)
st.sidebar.title("Quest AI")
st.sidebar.caption("Created by Mbabazi Daniel 🇺🇬")
page = st.sidebar.radio("Menu", ["💬 Chat", "🎨 Create Image", "📎 Attach / Camera", "🧹 Clear chat", "🖼️ Images", "📚 Library", "🎨 Customize", "📁 Projects", "🌐 Remote", "🧭 Explore"])
voice = st.sidebar.checkbox("🔊 Voice replies")

if page == "🧹 Clear chat":
    st.session_state.chat = [("assistant", "Hello! I am Quest AI, created by Mbabazi Daniel. Ask me anything.")]
    st.rerun()

st.markdown("<h1 style='text-align:center;color:#00e5ff'>⚡ QUEST AI</h1>",unsafe_allow_html=True)
st.caption("Created by Mbabazi Daniel")

if page=="💬 Chat":
    for role,text in st.session_state.chat:
        with st.chat_message(role):
            st.write(text)
    msg=st.chat_input("Ask Quest AI anything...")
    if msg:
        st.session_state.chat.append(("user",msg))
        with st.spinner("Quest AI thinking..."):
            ans=reply(msg)
        st.session_state.chat.append(("assistant",ans))
        if voice: speak(ans)
        st.rerun()
    if st.button("💾 Save chat to Library"):
        st.session_state.library.append(list(st.session_state.chat))
        st.success("Saved to 📚 Library")

elif page=="🎨 Create Image":
    st.title("🎨 Create Image")
    prompt=st.text_input("Describe the image")
    if st.button("Generate image") and prompt:
        url="https://image.pollinations.ai/prompt/"+quote(prompt)+"?width=1024&height=1024&nologo=true"
        st.session_state.images.append((prompt,url))
        st.image(url,caption=prompt)

elif page=="📎 Attach / Camera":
    st.title("📎 Attach / Camera")
    tab1,tab2=st.tabs(["Upload","Camera"])
    with tab1:
        file=st.file_uploader("Upload image or file")
        if file:
            st.success(file.name)
            if file.type.startswith("image"): st.image(file)
    with tab2:
        photo=st.camera_input("Take a photo")
        if photo: st.image(photo)

elif page=="🖼️ Images":
    st.title("🖼️ Images")
    if not st.session_state.images: st.info("No images yet. Go to 🎨 Create Image.")
    for prompt,url in reversed(st.session_state.images):
        st.image(url,caption=prompt)

elif page=="📚 Library":
    st.title("📚 Library")
    if not st.session_state.library: st.info("No saved chats yet. Save one from 💬 Chat.")
    for i,chat in enumerate(reversed(st.session_state.library),1):
        with st.expander(f"Saved chat {i}"):
            for role,text in chat: st.write(f"**{role}:** {text}")

elif page=="🎨 Customize":
    st.title("🎨 Customize")
    st.session_state.style=st.selectbox("Reply style",["Friendly, smart and clear","Short and direct","Funny","Teacher, explain step by step","Business professional"])
    st.success("Saved. Chat will use this style.")

elif page=="📁 Projects":
    st.title("📁 Projects")
    name=st.text_input("New project name")
    notes=st.text_area("Project notes")
    if st.button("Add project") and name:
        st.session_state.projects.append((name,notes)); st.rerun()
    for name,notes in st.session_state.projects:
        with st.expander("📁 "+name): st.write(notes or "No notes")

elif page=="🌐 Remote":
    st.title("🌐 Remote")
    st.write("Quest AI is online. Share your Streamlit app link, anyone can use it on phone or computer.")
    st.write("Chats, images and projects stay in the current session.")

elif page=="🧭 Explore":
    st.title("🧭 Explore")
    ideas=["Write a business plan for a small shop in Kampala","Teach me Python in 7 days","Give me 10 TikTok video ideas","Explain AI like I am 10 years old","Help me write a CV","Create a study timetable"]
    for idea in ideas:
        if st.button(idea):
            st.session_state.chat.append(("user",idea))
            st.session_state.chat.append(("assistant",reply(idea)))
            st.success("Done. Open 💬 Chat to see reply.")