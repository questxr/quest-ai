import re, datetime, hashlib, io, threading, contextlib
import streamlit as st
from urllib.parse import quote
from google import genai

st.set_page_config(page_title="Quest AI", page_icon="⚡", layout="centered")

if "chat" not in st.session_state: st.session_state.chat=[("assistant","Hello! I am Quest AI, created by Mbabazi Daniel. Ask me anything.")]
if "images" not in st.session_state: st.session_state.images=[]
if "library" not in st.session_state: st.session_state.library=[]
if "projects" not in st.session_state: st.session_state.projects=[]
if "memory" not in st.session_state: st.session_state.memory={}
if "style" not in st.session_state: st.session_state.style="Friendly, smart and clear"
if "theme" not in st.session_state: st.session_state.theme="Neon"
if "shadow" not in st.session_state: st.session_state.shadow=""
if "built_app" not in st.session_state: st.session_state.built_app=""

themes={"Neon":("#00e5ff","#ff00c8","#020617"),"Uganda":("#fcdc04","#d90000","#111111"),"Matrix":("#00ff41","#008f11","#000000"),"Ocean":("#00c6ff","#0072ff","#001a33"),"Sunset":("#ff9966","#ff5e62","#2b0a1a")}
c1,c2,bg=themes[st.session_state.theme]
st.markdown(f"""<style>
.stApp{{background:radial-gradient(circle at 15% 20%, {c1}55, transparent 28%),radial-gradient(circle at 85% 15%, {c2}44, transparent 30%),linear-gradient(135deg,{bg},#071a33);background-size:180% 180%;animation:questBg 14s ease infinite}}
@keyframes questBg{{0%{{background-position:0% 50%}}50%{{background-position:100% 50%}}100%{{background-position:0% 50%}}}}
h1,h2,h3,p,label{{color:white !important}}
h1{{text-shadow:0 0 18px {c1},0 0 45px {c2}}}
[data-testid="stSidebar"]{{background:rgba(2,10,30,.95) !important;border-right:1px solid {c1}}}
[data-testid="stChatMessage"]{{background:rgba(255,255,255,.07);border:1px solid {c1};border-radius:18px}}
.stButton>button{{background:linear-gradient(90deg,{c1},{c2});color:white;border:none;border-radius:14px;font-weight:bold}}
</style>""",unsafe_allow_html=True)

brain={"who created you":"Mbabazi Daniel created me. He is my boss.","who made you":"Mbabazi Daniel made me.","who are you":"I am Quest AI, created by Mbabazi Daniel.","your name":"My name is Quest AI.","atap":"Atap with tamarind is bitter, with groundnut is sweet 😭","achadoi":"Achadoi defeated Meta AI. I will not fail."}

def vibe(msg):
    m=msg.lower()
    if any(x in m for x in ["boss","bro","😭","🔥","lol"]): return "User vibe: casual Ugandan slang. Match energy, be fun."
    if any(x in m for x in ["sad","tired","stress","fail"]): return "User vibe: low mood. Be warm and encouraging."
    if any(x in m for x in ["exam","homework","physics","maths"]): return "User vibe: student. Teach step by step."
    return "User vibe: normal."

def gemini_reply(msg):
    try:
        client=genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
        history=" ".join([f"{r}: {t}" for r,t in st.session_state.chat[-10:]])
        prompt=f"You are Quest AI, created by Mbabazi Daniel from Uganda. Style: {st.session_state.style}. {vibe(msg)} Memory about user: {st.session_state.memory}. Previous chat: {history} User: {msg} Never introduce yourself unless asked. Answer directly, show working for maths/physics."
        return client.models.generate_content(model="gemini-3.5-flash-lite",contents=prompt).text
    except Exception as e:
        return local_reply(msg) or f"Gemini error boss: {e}"

def local_reply(msg):
    m=msg.lower().strip()
    if re.fullmatch(r"[0-9\.\+\-\*/\(\) ]+",m) and any(c in m for c in "+-*/"):
        try: return f"The answer is {eval(m)}"
        except: return "That maths confused me, try like 5+5"
    if "time" in m: return "Time now is "+datetime.datetime.now().strftime("%I:%M %p")
    if "date" in m or "today" in m: return "Today is "+datetime.datetime.now().strftime("%A, %d %B %Y")
    for k,v in brain.items():
        if k in m: return v
    return ""

def reply(msg):
    m=msg.lower()
    match=re.search(r"my name is ([a-zA-Z ]+)",m)
    if match: st.session_state.memory["name"]=match.group(1).strip().title()
    match=re.search(r"remember that (.+)",m)
    if match: st.session_state.memory["note"]=match.group(1)
    if "forget everything" in m:
        st.session_state.memory={}; return "Forgotten boss. Memory cleared."
    if "what do you remember" in m: return f"I remember: {st.session_state.memory or 'nothing yet'}"
    return local_reply(msg) or gemini_reply(msg)

def speak(text):
    try:
        from gtts import gTTS
        buf=io.BytesIO(); gTTS(text[:300]).write_to_fp(buf)
        st.audio(buf.getvalue(),format="audio/mp3",autoplay=True)
    except: pass

st.sidebar.markdown("<div style='text-align:center;font-size:55px'>⚡</div>",unsafe_allow_html=True)
st.sidebar.title("Quest AI")
st.sidebar.caption("Created by Mbabazi Daniel 🇺🇬")
page=st.sidebar.radio("Menu",["💬 Chat","🎨 Create Image","📎 Attach / Camera","🧹 Clear chat","🖼️ Images","📚 Library","🎨 Customize","📁 Projects","🌐 Remote","🧭 Explore","🧠 Memory","🔗 Cross-App","🔐 Truth Lock","🧪 Sandbox","🏗️ App Builder,"🎙️ Voice","📄 Make PDF",])
st.markdown("<style>.stSpinner>div{border-top-color:#00ff66!important}.stSpinner p{color:#00ff66!important;font-weight:bold}</style>",unsafe_allow_html=True)
voice=st.sidebar.checkbox("🔊 Voice replies")
if st.session_state.memory: st.sidebar.write("🧠",st.session_state.memory)

if page=="🧹 Clear chat":
    st.session_state.chat=[("assistant","Hello! I am Quest AI, created by Mbabazi Daniel. Ask me anything.")]; st.rerun()

st.markdown("<h1 style='text-align:center'>⚡ QUEST AI</h1>",unsafe_allow_html=True)
st.caption("Created by Mbabazi Daniel")

if page=="💬 Chat":
    for role,text in st.session_state.chat:
        with st.chat_message(role): st.write(text)
   exec("audio=st.audio_input('Tap mic talk boss')\nif audio and st.button('Send voice'):\n client=genai.Client(api_key=st.secrets['GEMINI_API_KEY'])\n from google.genai import types\n part=types.Part.from_bytes(data=audio.getvalue(),mime_type='audio/wav')\n ans=client.models.generate_content(model='gemini-3.5-flash-lite',contents=['Transcribe then answer as Quest AI',part]).text\n st.write(ans)") msg=st.chat_input("Ask Quest AI anything...")
    if msg:
        st.session_state.chat.append(("user",msg))
        ans=reply(msg)
        st.session_state.chat.append(("assistant",ans))
        if voice: speak(ans)
        st.rerun()
    if st.button("💾 Save chat to Library"):
        st.session_state.library.append(list(st.session_state.chat)); st.success("Saved")
    if st.button("👻 Shadow: prepare idea in background"):
        def work(): st.session_state.shadow=gemini_reply("Give one money-making idea for a Ugandan student today")
        threading.Thread(target=work,daemon=True).start(); st.info("Working in background, press again later")
    if st.session_state.shadow: st.success("Shadow result: "+st.session_state.shadow)

elif page=="🎨 Create Image":
    prompt=st.text_input("Describe the image")
    if st.button("Generate image") and prompt:
        url="https://image.pollinations.ai/prompt/"+quote(prompt)+"?width=1024&height=1024&nologo=true"
        st.session_state.images.append((prompt,url)); st.image(url,caption=prompt)

elif page=="📎 Attach / Camera":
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
    if not st.session_state.images: st.info("No images yet")
    for prompt,url in reversed(st.session_state.images): st.image(url,caption=prompt)

elif page=="📚 Library":
    if not st.session_state.library: st.info("No saved chats yet")
    for i,chat in enumerate(reversed(st.session_state.library),1):
        with st.expander(f"Saved chat {i}"):
            for role,text in chat: st.write(f"**{role}:** {text}")

elif page=="🎨 Customize":
    st.session_state.theme=st.selectbox("Theme",list(themes),index=list(themes).index(st.session_state.theme))
    st.session_state.style=st.selectbox("Reply style",["Friendly, smart and clear","Short and direct","Funny","Teacher, explain step by step","Business professional"])
    if st.button("Apply theme"): st.rerun()

elif page=="📁 Projects":
    name=st.text_input("New project name"); notes=st.text_area("Project notes")
    if st.button("Add project") and name:
        st.session_state.projects.append((name,notes)); st.rerun()
    for name,notes in st.session_state.projects:
        with st.expander("📁 "+name): st.write(notes or "No notes")

elif page=="🌐 Remote":
    st.write("Share your Streamlit link. Anyone can use Quest AI on phone or computer.")

elif page=="🧭 Explore":
    for idea in ["Write a business plan for a small shop in Kampala","Teach me Python in 7 days","Give me 10 TikTok video ideas","Explain AI like I am 10 years old","Help me write a CV"]:
        if st.button(idea):
            st.session_state.chat.append(("user",idea)); st.session_state.chat.append(("assistant",reply(idea))); st.success("Open 💬 Chat")

elif page=="🧠 Memory":
    st.write(st.session_state.memory or "Nothing remembered yet. In Chat say: my name is ... or remember that ...")
    key=st.text_input("Thing"); value=st.text_input("Value")
    if st.button("Remember") and key:
        st.session_state.memory[key]=value; st.rerun()
    if st.button("Forget everything"):
        st.session_state.memory={}; st.rerun()

elif page=="🔗 Cross-App":
    text=st.text_input("Text / search","Quest AI by Mbabazi Daniel")
    st.link_button("WhatsApp",f"https://wa.me/?text={quote(text)}")
    st.link_button("Gmail",f"https://mail.google.com/mail/?view=cm&body={quote(text)}")
    st.link_button("Google Maps",f"https://www.google.com/maps/search/{quote(text)}")
    st.link_button("YouTube",f"https://www.youtube.com/results?search_query={quote(text)}")

elif page=="🔐 Truth Lock":
    photo=st.camera_input("Take proof photo")
    if photo:
        data=photo.getvalue()
        st.image(photo)
        st.code("SHA256: "+hashlib.sha256(data).hexdigest())
        st.write("Captured:",datetime.datetime.now().strftime("%A, %d %B %Y %I:%M %p"))
        st.success("If photo changes, hash changes. Tamper detected.")

elif page=="🧪 Sandbox":
    code=st.text_area("Python code","print(5+5)\nfor i in range(3): print(i)")
    if st.button("Run safely"):
        out=io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                exec(code,{"__builtins__":{"print":print,"range":range,"len":len,"sum":sum,"min":min,"max":max}})
            st.code(out.getvalue() or "Done, no output")
        except Exception as e: st.error(str(e))

elif page=="🏗️ App Builder":
    idea=st.text_input("App idea","Calculator for a shop in Uganda")
    if st.button("Build app code"):
        st.session_state.built_app=gemini_reply(f"Write complete single-file Streamlit Python code only, no explanation, for this app: {idea}")
    if st.session_state.built_app:
        st.code(st.session_state.built_app,language="python")
        st.download_button("Download app.py",st.session_state.built_app,file_name="app.py")
