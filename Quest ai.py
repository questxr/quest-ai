import streamlit as st
import urllib.parse, io, contextlib
from google import genai
from google.genai import types

st.set_page_config(page_title="Quest AI", page_icon="🤖", layout="wide")
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
MODEL = "gemini-3.5-flash-lite"

for k, v in {"chat": [], "images": [], "library": [], "projects": [], "memory": [], "color": "#7c3aed", "name": "Quest AI"}.items():
    if k not in st.session_state:
        st.session_state[k] = v
st.markdown(f"""
<style>
.stApp{{
background:
radial-gradient(circle,rgba(255,215,0,.95) 1px,transparent 1.8px),
radial-gradient(circle,rgba(34,211,238,.95) 1px,transparent 1.8px),
radial-gradient(circle,rgba(255,255,255,.9) .8px,transparent 1.5px),
radial-gradient(circle at 80% 0%,#4c1d95 0,transparent 38%),
radial-gradient(circle at 10% 90%,#0e7490 0,transparent 34%),
linear-gradient(135deg,#020617,#111827 45%,#1b0533);
background-size:130px 130px,190px 190px,90px 90px,cover,cover,cover;
background-attachment:fixed;
animation:glitter 4s ease-in-out infinite alternate;
}}
@keyframes glitter{{from{{filter:brightness(1)}}to{{filter:brightness(1.28)}}}}
.stApp::before{{content:"";position:fixed;width:540px;height:540px;border-radius:50%;background:radial-gradient(circle,rgba(56,189,248,.38),transparent 65%);top:-170px;right:-120px;animation:move1 9s ease-in-out infinite alternate;pointer-events:none;z-index:0}}
.stApp::after{{content:"";position:fixed;width:480px;height:480px;border-radius:50%;background:radial-gradient(circle,rgba(217,70,239,.34),transparent 65%);bottom:-180px;left:-120px;animation:move2 11s ease-in-out infinite alternate;pointer-events:none;z-index:0}}
@keyframes move1{{from{{transform:translate(0,0) scale(1)}}to{{transform:translate(-95px,75px) scale(1.18)}}}}
@keyframes move2{{from{{transform:translate(0,0) scale(1.1)}}to{{transform:translate(105px,-85px) scale(.92)}}}}
.block-container{{position:relative;z-index:2}}
h1{{color:white!important;font-size:58px!important;font-weight:900!important;text-shadow:0 0 18px #38bdf8,0 0 42px {st.session_state.color}}}
p,span,label{{color:#f8fafc!important;font-size:18px!important;font-weight:600!important}}
[data-testid="stSidebar"]{{background:linear-gradient(180deg,#020617,#0f172a 60%,#1e1033);border-right:1px solid #155e75}}
button,.stButton>button,.stDownloadButton>button,[data-testid="stLinkButton"] a{{background:linear-gradient(90deg,#d946ef,#ec4899)!important;color:white!important;border:0!important;border-radius:14px!important;padding:9px 16px!important;font-size:15px!important;font-weight:900!important;box-shadow:0 0 22px rgba(217,70,239,.75)!important;opacity:1!important}}
input,textarea,[data-baseweb="input"],[data-baseweb="textarea"]{{background:#0f172a!important;color:white!important;border:2px solid #22d3ee!important;border-radius:16px!important}}
[data-testid="stChatMessage"]{{background:rgba(15,23,42,.94)!important;border:2px solid #22d3ee;border-radius:22px;padding:14px}}[data-testid="stAudioInput"] button{{background:white!important;color:black!important;box-shadow:none!important;padding:10px!important}}
[data-testid="stAudioInput"] *{{color:black!important;fill:black!important}}
</style>
""", unsafe_allow_html=True)
st.title("⚡ " + st.session_state.name)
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

menu = st.sidebar.radio("Menu", ["💬 Chat", "🎨 Create Image", "📎 Attach / Camera", "🧹 Clear chat", "🖼️ Images", "📚 Library", "🎨 Customize", "📁 Projects", "🌐 Remote", "🧭 Explore", "🧠 Memory", "🔗 Cross-App", "🔐 Truth Lock", "🧪 Sandbox", "🏗️ App Builder", "Voice", "Make PDF","downloads"])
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
    if st.button("Create") and p:
        url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(p)
        st.session_state.images.append(url)
        st.image(url)

elif menu == "📎 Attach / Camera":
    f = st.file_uploader("Attach image/file") or st.camera_input("Camera")
    q = st.text_input("Ask about it", "Describe this")
    if f and st.button("Send"):
        part = types.Part.from_bytes(data=f.getvalue(), mime_type=f.type or "image/jpeg")
        st.write(client.models.generate_content(model=MODEL, contents=[q, part]).text)

elif menu == "🧹 Clear chat":
    if st.button("Clear now"):
        st.session_state.chat = []; st.success("Cleared")

elif menu == "🖼️ Images":
    for url in st.session_state.images:
        st.image(url)
    if not st.session_state.images:
        st.write("No images yet boss")

elif menu == "📚 Library":
    t = st.text_area("Save text")
    if st.button("Save") and t:
        st.session_state.library.append(t)
    for x in st.session_state.library:
        st.write(x); st.divider()

elif menu == "🎨 Customize":
    st.session_state.name = st.text_input("App name", st.session_state.name)
    st.session_state.color = st.color_picker("Glow color", st.session_state.color)

elif menu == "📁 Projects":
    p = st.text_input("New project")
    if st.button("Add") and p:
        st.session_state.projects.append(p)
    for x in st.session_state.projects:
        st.write("📁", x)

elif menu == "🌐 Remote":
    idea = st.text_area("Prepare idea in background")
    if st.button("Prepare") and idea:
        st.write(ask("Prepare this idea fully: " + idea))

elif menu == "🧭 Explore":
    topic = st.text_input("Explore topic", "business ideas in Uganda")
    if st.button("Explore"):
        st.write(ask("Give exciting ideas about: " + topic))

elif menu == "🧠 Memory":
    m = st.text_input("Remember this")
    if st.button("Save memory") and m:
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
    if st.button("Verify") and claim:
        st.write(ask("Fact-check strictly. Say TRUE, FALSE or UNSURE, with reasons: " + claim))

elif menu == "🧪 Sandbox":
    code = st.text_area("Python code", "print('Hello boss')")
    if st.button("Run"):
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                exec(code, {})
            st.code(out.getvalue() or "Done")
        except Exception as e:
            st.error(str(e))

elif menu == "🏗️ App Builder":
    idea = st.text_input("App idea")
    if st.button("Build") and idea:
        code = ask("Write full Streamlit Python code only for: " + idea)
        st.code(code, language="python")
        st.download_button("Download app.py", code, "app.py")

elif menu == "Voice":
    audio = st.audio_input("Tap mic, talk boss")
    up = st.file_uploader("Or upload voice note", type=["mp3","wav","m4a","ogg","webm"])
    if up and not audio:
        audio = up
    if audio:
        st.audio(audio)
        if st.button("Send voice"):
            try:
                mime = getattr(audio, "type", None) or "audio/webm"
                part = types.Part.from_bytes(data=audio.getvalue(), mime_type=mime)
                ans = client.models.generate_content(model=MODEL, contents=["Transcribe my voice, then answer as Quest AI", part]).text
                st.write(ans)
                if voice_replies:
                    speak(ans)
            except Exception as e:
                st.error("Mic error: " + str(e))
elif menu == "downloads":
    chat = "\n\n".join([role + ": " + str(text) for role, text in st.session_state.get("chat", [])])  
    if chat:
        st.download_button("⬇️ Download Chat", chat, "quest-chat.txt")
    if st.session_state.get("pdf_text"):
        st.download_button("⬇️ Download PDF", make_pdf(st.session_state.pdf_text), "quest.pdf","application/pdf")                                                                  if st.session_state.get("last_image"):
        st.download_button("⬇️ Download Image", st.session_state.last_image, "quest.png", "image/png")
    if st.session_state.get("app_code"):
        st.download_button("⬇️ Download App Code", st.session_state.app_code, "app.py")
    if not chat:
        st.info("Chat first boss, downloads appear here")
elif menu == "Make PDF":
    topic = st.text_input("PDF topic")
    if st.button("Make PDF") and topic:
        text = ask("Write clear document about: " + topic)
        st.write(text)            
        st.session_state.pdf_text = text
        st.download_button("Download PDF", make_pdf(text), "quest.pdf", "application/pdf")
    if st.session_state.get("pdf_text"):
        st.download_button("⬇️ Save PDF", make_pdf(st.session_state.pdf_text), "quest.pdf","application/pdf")