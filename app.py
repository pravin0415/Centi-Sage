import os
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv

# ---------- Config ----------
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-1.5-flash"

st.set_page_config(
    page_title="Centi Sage",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Load custom CSS
if os.path.exists("style.css"):
    with open("style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Gemini init (optional)
model = None
if GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(MODEL_NAME)
    except Exception as e:
        st.error(f"⚠️ Could not initialize Gemini: {e}")

# ---------- Read current page from query params (robust across Streamlit versions) ----------
try:
    params = st.query_params  # newer Streamlit
    page = params.get("page", "home")
except Exception:
    params = st.experimental_get_query_params()  # fallback
    page = params.get("page", ["home"])[0]

page = (page or "home").lower()

# ---------- Navbar (no JS; CSS-checkbox based) ----------
def navbar(active_page: str):
    # compute active class
    def cls(name):
        return "active" if active_page == name else ""

    st.markdown(
        f"""
<style>
/* ===== NAVBAR ===== */
.navbar {{
  position: sticky;
  top: 0;
  z-index: 999;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #111;
  border-bottom: 1px solid #333;
  padding: 12px 20px;
}}

/* logo */
.navbar-logo {{
  color: #f5f5f5;
  font-weight: 600;
  font-size: 18px;
}}

/* links (desktop) */
.navbar-links {{
  display: flex;
  gap: 18px;
  align-items: center;
}}

.navbar-links a {{
  text-decoration: none;
  color: #e5e5e5;
  font-weight: 500;
  padding: 8px 12px;
  border-radius: 6px;
  transition: background 0.25s ease;
  border: 1px solid transparent;
}}

.navbar-links a:hover {{
  background: #2563eb;
  color: #fff;
}}

.navbar-links a.active {{
  background: #1e3a8a;
  color: #fff;
  border-color: #2563eb33;
}}

/* mobile toggle (three dots) */
.navbar-toggle {{
  display: none;
  font-size: 22px;
  color: #f5f5f5;
  cursor: pointer;
  user-select: none;
  padding: 6px 10px;
  border-radius: 6px;
  border: 1px solid #333;
}}

.navbar-toggle:hover {{
  background: #1a1a1a;
}}

/* hidden checkbox that controls mobile menu */
#nav-toggle {{
  display: none;
}}

/* mobile dropdown menu (hidden by default) */
.navbar-menu {{
  display: none;
  flex-direction: column;
  gap: 10px;
  background: #1a1a1a;
  border-top: 1px solid #333;
  padding: 10px 16px;
}}

/* responsive rules */
@media (max-width: 768px) {{
  .navbar-links {{ display: none; }}
  .navbar-toggle {{ display: block; }}

  /* when checkbox checked, show the dropdown */
  #nav-toggle:checked ~ .navbar-menu {{
    display: flex;
  }}

  .navbar-menu a {{
    text-decoration: none;
    color: #e5e5e5;
    font-weight: 500;
    padding: 10px;
    border-radius: 6px;
  }}

  .navbar-menu a:hover {{
    background: #2563eb;
    color: #fff;
  }}

  .navbar-menu a.active {{
    background: #1e3a8a;
    color: #fff;
    border: 1px solid #2563eb33;
  }}
}}
</style>

<div class="navbar">
  <div class="navbar-logo">💬 ChatGPT Clone</div>

  <!-- Desktop links -->
  <div class="navbar-links">
    <a class="{cls('home')}" href="?page=home">Home</a>
    <a class="{cls('about')}" href="?page=about">About</a>
    <a class="{cls('chat')}" href="?page=chat">Chat</a>
    <a class="{cls('login')}" href="?page=login">Login/Register</a>
  </div>

  <!-- Mobile toggle (three dots) -->
  <label for="nav-toggle" class="navbar-toggle">⋮</label>
</div>

<!-- Hidden checkbox controls mobile dropdown -->
<input type="checkbox" id="nav-toggle" />

<!-- Mobile dropdown menu -->
<div class="navbar-menu">
  <a class="{cls('home')}" href="?page=home">Home</a>
  <a class="{cls('about')}" href="?page=about">About</a>
  <a class="{cls('chat')}" href="?page=chat">Chat</a>
  <a class="{cls('login')}" href="?page=login">Login/Register</a>
</div>
        """,
        unsafe_allow_html=True,
    )

navbar(page)

# ---------- Pages ----------
if page == "home":
    st.title("🏠 Home")
    st.write("Welcome to our **ChatGPT-style** app built with Streamlit and Gemini.")
    st.write("Use the navbar to navigate: Home | About | Chat | Login/Register.")

elif page == "about":
    st.title("ℹ️ About")
    st.write(
        """
This app uses:
- **Streamlit** for the UI
- **Google Gemini API** for responses (optional)
- **Custom CSS** for a ChatGPT-like dark theme and bubbles
        """
    )

elif page == "chat":
    st.markdown("<h1 class='app-title'>💬Centi Sage</h1>", unsafe_allow_html=True)

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I'm your AI assistant. How can I help you today?"}
        ]

    # Show history
    for msg in st.session_state.messages:
        with st.chat_message("user" if msg["role"] == "user" else "assistant"):
            st.markdown(msg["content"])

    # Input
    if prompt := st.chat_input("Type your message..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # AI reply (or fallback)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                if model:
                    try:
                        resp = model.generate_content(prompt)
                        reply = resp.text if resp and getattr(resp, "text", None) else "⚠️ No response."
                    except Exception as e:
                        reply = f"⚠️ Error: {e}"
                else:
                    reply = "⚠️ No API key set. (UI works, but AI replies are disabled)"
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})

elif page == "login":
    st.title("🔑 Login / Register")
    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        u = st.text_input("Username", key="login_u")
        p = st.text_input("Password", type="password", key="login_p")
        if st.button("Login"):
            if u and p:
                st.success(f"✅ Welcome back, {u}!")
            else:
                st.error("⚠️ Please enter both username and password.")

    with tab2:
        u2 = st.text_input("Choose Username", key="reg_u")
        p2 = st.text_input("Choose Password", type="password", key="reg_p")
        if st.button("Register"):
            if u2 and p2:
                st.success(f"🎉 Account created for {u2}!")
            else:
                st.error("⚠️ Please enter both username and password.")
