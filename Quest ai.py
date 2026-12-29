import streamlit as st
import urllib.parse, io, contextlib
from google import genai
from google.genai import types

st.set_page_config(page_title="Quest AI", page_icon="🤖", layout="wide")
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
MODEL = "gemini-3.5-flash-lite"

for k, v in {"chat": [], "images": [], "library": [], "projects": [], "memory": [], "name": "Quest AI"}.items():
    if k not in st.session_state:
        st.session_state[k] = v

st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#020617,#172554 40%,#581c87 75%,#831843);background-attachment:fixed}
.stApp::before{content:"✨ ⭐ 💎 ✨ 🌟 💠 ✨ ⭐ 💎 🌟 ✨ 💠 ⭐ ✨ 💎 🌟";position:fixed;top:70px;left:0;width:100%;font-size:42px;letter-spacing:35px;opacity:.95;z-index:0;pointer-events:none;text-shadow:0 0 18px gold,0 0 28px cyan}
.stApp::after{content:"💎 ✨ ⭐ 🌟 💠 ✨ 💎 ⭐ ✨ 🌟 💠 ✨ ⭐ 💎";position:fixed;bottom:25px;left:0;width:100%;font-size:38px;letter-spacing:40px;opacity:.9;z-index:0;pointer-events:none;text-shadow:0 0 18px #ff00c8,0 0 28px gold}
.block-container{position:relative;z-index:2;background:rgba(2,6,23,.72);border:2px solid rgba(255,215,0,.65);border-radius:24px;padding:28px;box-shadow:0 0 35px rgba(0,229,255,.55)}
h1{color:#fff!important;font-size:52px!important;text-shadow:0 0 12px cyan,0 0 30px #ff00c8,0 0 50px gold}
p,span,label{color:#fff!important;font-size:18px!important;font-weight:700!important}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#020617,#312e81,#831843);border-right:3px solid gold}
[data-testid="stSidebar"] label{background:rgba(255,255,255,.14);border:1px solid gold;border-radius:12px;padding:8px;margin:4px 0}
button,.stButton>button,.stDownloadButton>button,[data-testid="stLinkButton"] a{background:linear-gradient(90deg,#00c6ff,#ff00c8,#ffb300)!important;color:white!important;border:2px solid white!important;border-radius:16px!important;padding:14px 22px!important;font-size:19px!important;font-weight:900!important;box-shadow:0 0 20px rgba(255,0,200,.85)!important;opacity:1!important}
input,textarea,[data-baseweb="input"],[data-baseweb="textarea"]{background:white!important;color:black!important;border:3px solid gold!important;border-radius:14px!important;font-size:18px!important}
[data-testid="stChatMessage"]{background:rgba(255,255,255,.16)!important;border:1px solid cyan;border-radius:18px}
</style>
""", unsafe_allow_html=True)

st.title("⚡ " + st.session_state.name + " ✨💎")
st.write("Created by Mbabazi Daniel 🇺🇬")

def ask(prompt):
    mem = "; ".join(st.session_state.memory)
    return client.models.generate_content(model=MODEL, contents=f"You are Quest AI by Mbabazi Daniel. Memory: {mem}\n{prompt}").text

def speak(text):
    safe = text.replace("'", " ").replace("\n", " ")[:500]
    st.components.v1.html(f"<script>speechSynthesis.speak(new SpeechSynthesisUtterance('{safe}'))</script>", height=0)

def make_pdf(text):
    text = text.encode("latin-1", "ignore").decode("latin-1")
    lines = []
    for line in text.split("\n"):
        while len(line) > 90:
            lines.append(line[:90]); line = line[90:]
        lines.append(line)
    content = "BT /F1 12 Tf 50 800 Td "
    for line in lines[:45]:
        line = line.replace("\\", "").replace("(", "").replace(")", "")
        content += f"({line}) Tj 0 -16 Td "
    content += "ET"
    pdf = f"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>endobj\n4 0 obj<</Length {len(content)}>>stream\n{content}\nendstream endobj\n5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj\ntrailer<</Root 1 0 R>>%%EOF"
    return pdf.encode("latin-1")

menu = st.sidebar.radio("Menu", ["💬 Chat", "🎨 Create Image", "📎 Attach / Camera", "🧹 Clear chat", "🖼️ Images", "📚 Library", "🎨 Customize", "📁 Projects", "🌐 Remote", "🧭 Explore", "🧠 Memory", "🔗 Cross-App", "🔐 Truth Lock", "🧪 Sandbox", "🏗️ App Builder", "Voice", "Make PDF"])
voice_replies = st.sidebar.checkbox("🔊 Voice replies")

if menu == "💬 Chat":
    for role, text in st.session_state.chat:
        with st.chat_message(role):
            st.write(text)
    msg = st.chat_input("Ask Quest AI anything...")
    if msg:
        ans = ask(msg)
        st.session_state.chat += [("user", msg), ("assistant", ans)]
        if voice_replies:
            speak(ans)
        st.rerun()
elif menu == "🎨 Create Image":
    p = st.text_input("Describe image")
    if st.button("🎨 Create Image") and p:
        url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(p)
        st.session_state.images.append(url); st.image(url)
elif menu == "📎 Attach / Camera":
    f = st.file_uploader("Attach image/file") or st.camera_input("Camera")
    q = st.text_input("Ask about it", "Describe this")
    if f and st.button("📎 Send"):
        part = types.Part.from_bytes(data=f.getvalue(), mime_type=f.type or "image/jpeg")
        st.write(client.models.generate_content(model=MODEL, contents=[q, part]).text)
elif menu == "🧹 Clear chat":
    if st.button("🧹 Clear now"):
        st.session_state.chat = []; st.success("Cleared")
elif menu == "🖼️ Images":
    for url in st.session_state.images:
        st.image(url)
    if not st.session_state.images:
        st.write("No images yet boss")
elif menu == "📚 Library":
    t = st.text_area("Save text")
    if st.button("📚 Save") and t:
        st.session_state.library.append(t)
    for x in st.session_state.library:
        st.write(x); st.divider()
elif menu == "🎨 Customize":
    st.session_state.name = st.text_input("App name", st.session_state.name)
elif menu == "📁 Projects":
    p = st.text_input("New project")
    if st.button("📁 Add Project") and p:
        st.session_state.projects.append(p)
    for x in st.session_state.projects:
        st.write("📁", x)
elif menu == "🌐 Remote":
    idea = st.text_area("Prepare idea in background")
    if st.button("🌐 Prepare") and idea:
        st.write(ask("Prepare this idea fully: " + idea))
elif menu == "🧭 Explore":
    topic = st.text_input("Explore topic", "business ideas in Uganda")
    if st.button("🧭 Explore"):
        st.write(ask("Give exciting ideas about: " + topic))
elif menu == "🧠 Memory":
    m = st.text_input("Remember this")
    if st.button("🧠 Save Memory") and m:
        st.session_state.memory.append(m)
    for x in st.session_state.memory:
        st.write("🧠", x)
elif menu == "🔗 Cross-App":
    st.link_button("WhatsApp", "https://wa.me")
    st.link_button("YouTube", "https://youtube.com")
    st.link_button("Google", "https://google.com")
    st.download_button("Export chat", "\n".join(a + ": " + b for a, b in st.session_state.chat), "chat.txt")
elif menu == "🔐 Truth Lock":
    claim = st.text_input("Check claim")
    if st.button("🔐 Verify") and claim:
        st.write(ask("Fact-check strictly. Say TRUE, FALSE or UNSURE, with reasons: " + claim))
elif menu == "🧪 Sandbox":
    code = st.text_area("Python code", "print('Hello boss')")
    if st.button("🧪 Run Code"):
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                exec(code, {})
            st.code(out.getvalue() or "Done")
        except Exception as e:
            st.error(str(e))
elif menu == "🏗️ App Builder":
    idea = st.text_input("App idea")
    if st.button("🏗️ Build App") and idea:
        code = ask("Write full Streamlit Python code only for: " + idea)
        st.code(code, language="python")
        st.download_button("Download app.py", code, "app.py")
elif menu == "Voice":
    audio = st.audio_input("Tap mic, talk boss")
    if audio and st.button("🎙️ Send Voice"):
        part = types.Part.from_bytes(data=audio.getvalue(), mime_type="audio/wav")
        ans = client.models.generate_content(model=MODEL, contents=["Transcribe then answer as Quest AI", part]).text
        st.write(ans)
        if voice_replies:
            speak(ans)
elif menu == "Make PDF":
    topic = st.text_input("PDF topic")
    if st.button("📄 Make PDF") and topic:
        text = ask("Write clear document about: " + topic)
        st.write(text)
        st.download_button("Download PDF", make_pdf(text), "quest.pdf", "application/pdf")