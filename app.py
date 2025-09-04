import streamlit as st 
import random
import string

# ---------- Page Setup ----------
st.set_page_config(page_title="Hangman 🪢", page_icon="🪢", layout="centered")

# ---------- Styling ----------
st.markdown("""
<style>
  :root{
    --bg:#0f172a;       /* dark blue */
    --card:#1e293b;     /* slate */
    --ink:#f1f5f9;      /* light text */
    --accent:#3b82f6;   /* bright blue */
    --accent-2:#22c55e; /* green */
    --warn:#ef4444;     /* red */
    --muted:#94a3b8;    /* slate-400 */
  }

  body, .stApp { background: var(--bg) !important; }

  .app-wrap{ max-width: 720px; margin: 8px auto 24px; padding: 0 12px; }
  .header{ text-align:center; margin:12px 0; }
  .title { color: var(--accent); font-size: clamp(26px,6vw,42px); font-weight: 800; }

  .card {
    background: var(--card); border-radius:16px;
    padding: 20px; box-shadow: 0 8px 16px rgba(0,0,0,.6);
  }

  .status { color: var(--muted); font-weight:600; text-align:center; margin-bottom: 8px; }
  .word {
    color: var(--ink); font-weight: 800;
    font-size: clamp(28px,7vw,48px); letter-spacing: .25em;
    text-align:center; margin: 12px 0 20px;
  }

  .kb {
    display:grid; grid-template-columns: repeat(7, 1fr);
    gap: 8px; margin-top: 14px;
  }
  @media (max-width: 520px){ .kb{ grid-template-columns: repeat(6,1fr);} }
  @media (max-width: 380px){ .kb{ grid-template-columns: repeat(5,1fr);} }

  .msg-win { color: var(--accent-2); font-weight:800; text-align:center; margin-top: 12px; }
  .msg-lose{ color: var(--warn); font-weight:800; text-align:center; margin-top: 12px; }
  .hangman { color: var(--ink); font-family: monospace; white-space: pre; text-align:center; }
</style>
""", unsafe_allow_html=True)

# ---------- Words ----------
WORDS = words_with_hints = [
    # 🟢 Easy (Quick Wins)
    ("python", "Programming language 🐍"),
    ("pizza", "Cheesy Italian dish 🍕"),
    ("pakistan", "Land of the Indus Valley 🇵🇰"),
    ("function", "You call me with ()"),
    ("sushi", "Japanese rice & fish 🍣"),

    # 🔴 Hard (Challenging)
    ("neural", "AI inspired by the brain 🧠"),
    ("compiler", "Turns code into machine language ⚙️"),
    ("brazil", "Carnival & football ⚽🎉"),
    ("algorithm", "Step-by-step instructions 📐"),
    ("dataset", "Fuel for training models 📊"),

    # 🟡 Medium (Balanced Fun)
    ("agent", "Autonomous AI helper 🤖"),
    ("biryani", "Spiced rice & meat dish 🍲"),
    ("javascript", "Language of the web 🌐"),
    ("japan", "Land of the rising sun 🌅"),
    ("prompt", "Input text for AI 💬"),

    # 🎲 Bonus Mix
    ("taco", "Mexican folded tortilla 🌮"),
    ("egypt", "Home of the pyramids 🏜️"),
    ("streamlit", "Easy web apps for Python"),
    ("hangman", "This game’s name"),
    ("variable", "Box that stores a value 📦"),
]

MAX_WRONG = 6

# ---------- Hangman Stages ----------
HANGMAN_PICS = [
"""
   +---+
   |   |
       |
       |
       |
       |
=========""",
"""
   +---+
   |   |
   O   |
       |
       |
       |
=========""",
"""
   +---+
   |   |
   O   |
   |   |
       |
       |
=========""",
"""
   +---+
   |   |
   O   |
  /|   |
       |
       |
=========""",
"""
   +---+
   |   |
   O   |
  /|\\  |
       |
       |
=========""",
"""
   +---+
   |   |
   O   |
  /|\\  |
  /    |
       |
=========""",
"""
   +---+
   |   |
   O   |
  /|\\  |
  / \\  |
       |
========="""
]

# ---------- State ----------
if "secret" not in st.session_state:
    word, hint = random.choice(WORDS)
    st.session_state.secret = word
    st.session_state.hint = hint
    st.session_state.good = set()
    st.session_state.bad = set()
    st.session_state.over = False
    st.session_state.win = False

def reset_game():
    word, hint = random.choice(WORDS)
    st.session_state.secret = word
    st.session_state.hint = hint
    st.session_state.good = set()
    st.session_state.bad = set()
    st.session_state.over = False
    st.session_state.win = False

def check_end():
    sec = st.session_state.secret
    if all(c in st.session_state.good for c in sec):
        st.session_state.over = True
        st.session_state.win = True
    elif len(st.session_state.bad) >= MAX_WRONG:
        st.session_state.over = True
        st.session_state.win = False

def masked_word(secret, good):
    return " ".join([c.upper() if c in good else "_" for c in secret])

# ---------- Layout ----------
st.markdown('<div class="app-wrap">', unsafe_allow_html=True)
st.markdown('<div class="header"><div class="title">🪢 Hangman</div></div>', unsafe_allow_html=True)

with st.container():
    st.markdown('<div class="card">', unsafe_allow_html=True)

    wrong = len(st.session_state.bad)

    # hangman picture
    st.markdown(f"<div class='hangman'>{HANGMAN_PICS[wrong]}</div>", unsafe_allow_html=True)

    # game status
    st.markdown(
        f"<div class='status'>Hint: {st.session_state.hint} | Lives: {MAX_WRONG-wrong}/{MAX_WRONG} | Wrong: {', '.join(sorted(st.session_state.bad)).upper() or '-'}</div>",
        unsafe_allow_html=True,
    )

    # word display
    st.markdown(f"<div class='word'>{masked_word(st.session_state.secret, st.session_state.good)}</div>", unsafe_allow_html=True)

    # keyboard
    letters = list(string.ascii_uppercase)
    cols = st.columns(7)
    for idx, L in enumerate(letters):
        with cols[idx % 7]:
            disabled = (
                L.lower() in st.session_state.good
                or L.lower() in st.session_state.bad
                or st.session_state.over
            )
            if st.button(L, use_container_width=True, disabled=disabled):
                if L.lower() in st.session_state.secret:
                    st.session_state.good.add(L.lower())
                else:
                    st.session_state.bad.add(L.lower())
                check_end()

    # messages
    if st.session_state.over:
        if st.session_state.win:
            st.markdown("<div class='msg-win'>🎉 You guessed it! Great job.</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='msg-lose'>💀 You lost. Word was {st.session_state.secret.upper()}.</div>", unsafe_allow_html=True)
        if st.button("🔄 Play Again", use_container_width=True):
            reset_game()

    st.markdown('</div>', unsafe_allow_html=True)  # /card

st.markdown('</div>', unsafe_allow_html=True)  # /app-wrap





















# import streamlit as st
# import random
# import string

# # ---------- Page Setup ----------
# st.set_page_config(page_title="Hangman 🪢", page_icon="🪢", layout="centered")

# # ---------- Styling ----------
# st.markdown("""
# <style>
#   :root{
#     --bg:#000000;
#     --card:#111827;
#     --ink:#f1f5f9;
#     --accent:#3b82f6;
#     --accent-2:#22c55e;
#     --warn:#ef4444;
#     --muted:#94a3b8;
#   }

#   body, .stApp { background: var(--bg) !important; }
#   .app-wrap{ max-width: 720px; margin: 8px auto 24px; padding: 0 12px; }

#   .title { color: var(--ink); font-size: clamp(26px,6vw,42px); font-weight: 800; text-align:center; margin-bottom:8px; }
#   .card { background: var(--card); border-radius:16px; padding: 16px; box-shadow: 0 8px 18px rgba(0,0,0,.5); }

#   .status { color: var(--muted); font-weight:600; font-size: clamp(13px,2.5vw,16px); margin-bottom: 12px; text-align:center; }

#   .word { color: var(--ink); font-weight: 800; font-size: clamp(26px,7vw,44px); letter-spacing: .25em; text-align:center; margin: 12px 0; }

#   .hangman { font-size: clamp(28px,8vw,48px); text-align:center; margin: 10px 0; }

#   .msg-win { color: var(--accent-2); font-weight:800; text-align:center; margin-top: 14px; font-size: 18px; }
#   .msg-lose{ color: var(--warn); font-weight:800; text-align:center; margin-top: 14px; font-size: 18px; }
# </style>
# """, unsafe_allow_html=True)

# # ---------- Words ----------
# WORDS = [
#     ("python", "Programming language 🐍"),
#     ("streamlit", "Easy web apps for Python"),
#     ("hangman", "This game’s name"),
#     ("variable", "Holds a value"),
#     ("function", "You call me with ()"),
# ]
# MAX_WRONG = 6

# # ---------- Emoji Hangman Steps ----------
# HANGMAN_STEPS = [
#     "🪢",                                # rope
#     "🪢 🙂",                             # head
#     "🪢 🙂\n🫀",                         # body
#     "🪢 🙂\n🫀\n💪",                     # one arm
#     "🪢 🙂\n🫀\n💪 💪",                  # both arms
#     "🪢 🙂\n🫀\n💪 💪\n🦵",              # one leg
#     "🪢 🙂\n🫀\n💪 💪\n🦵 🦵",           # full body
# ]

# # ---------- State ----------
# if "secret" not in st.session_state:
#     word, hint = random.choice(WORDS)
#     st.session_state.secret = word
#     st.session_state.hint = hint
#     st.session_state.good = set()
#     st.session_state.bad = set()
#     st.session_state.over = False
#     st.session_state.win = False

# def reset_game():
#     word, hint = random.choice(WORDS)
#     st.session_state.secret = word
#     st.session_state.hint = hint
#     st.session_state.good = set()
#     st.session_state.bad = set()
#     st.session_state.over = False
#     st.session_state.win = False

# def check_end():
#     sec = st.session_state.secret
#     if all(c in st.session_state.good for c in sec):
#         st.session_state.over = True
#         st.session_state.win = True
#     elif len(st.session_state.bad) >= MAX_WRONG:
#         st.session_state.over = True
#         st.session_state.win = False

# def masked_word(secret, good):
#     return " ".join([c.upper() if c in good else "_" for c in secret])

# # ---------- Layout ----------
# st.markdown('<div class="app-wrap">', unsafe_allow_html=True)
# st.markdown('<div class="title">🪢 Hangman</div>', unsafe_allow_html=True)

# with st.container():
#     st.markdown('<div class="card">', unsafe_allow_html=True)

#     wrong = len(st.session_state.bad)

#     # hangman emojis
#     st.markdown(f"<div class='hangman'>{HANGMAN_STEPS[wrong]}</div>", unsafe_allow_html=True)

#     # status row
#     st.markdown(
#         f"<div class='status'>❓ Hint: {st.session_state.hint}<br>❤️ Lives: {MAX_WRONG-wrong}/{MAX_WRONG}<br>❌ Wrong: {', '.join(sorted(st.session_state.bad)).upper() or '-'}</div>",
#         unsafe_allow_html=True,
#     )

#     # word
#     st.markdown(f"<div class='word'>{masked_word(st.session_state.secret, st.session_state.good)}</div>", unsafe_allow_html=True)

#     # keyboard
#     letters = list(string.ascii_uppercase)
#     cols = st.columns(7)
#     for idx, L in enumerate(letters):
#         with cols[idx % 7]:
#             disabled = (
#                 L.lower() in st.session_state.good
#                 or L.lower() in st.session_state.bad
#                 or st.session_state.over
#             )
#             if st.button(L, use_container_width=True, disabled=disabled):
#                 if L.lower() in st.session_state.secret:
#                     st.session_state.good.add(L.lower())
#                 else:
#                     st.session_state.bad.add(L.lower())
#                 check_end()

#     # messages
#     if st.session_state.over:
#         if st.session_state.win:
#             st.markdown("<div class='msg-win'>🎉 You guessed it! Great job.</div>", unsafe_allow_html=True)
#         else:
#             st.markdown(f"<div class='msg-lose'>💀 You lost. Word was {st.session_state.secret.upper()}.</div>", unsafe_allow_html=True)
#         if st.button("🔄 Play Again", use_container_width=True):
#             reset_game()

#     st.markdown('</div>', unsafe_allow_html=True)  # /card

# st.markdown('</div>', unsafe_allow_html=True)  # /app-wrap


















# import streamlit as st
# import random
# import string

# # ---------- Page Setup ----------
# st.set_page_config(page_title="Hangman 🪢", page_icon="🪢", layout="centered")

# # ---------- Styling ----------
# st.markdown("""
# <style>
#   :root{
#     --bg:#000000;       /* true black */
#     --card:#111827;     /* dark gray */
#     --ink:#f1f5f9;      /* light text */
#     --accent:#3b82f6;   /* blue */
#     --accent-2:#22c55e; /* green */
#     --warn:#ef4444;     /* red */
#     --muted:#94a3b8;    /* slate-400 */
#     --key:#1f2937;
#     --key-hover:#374151;
#     --disabled:#0b1222;
#   }

#   body, .stApp { background: var(--bg) !important; }

#   .app-wrap{ max-width: 720px; margin: 8px auto 24px; padding: 0 12px; }
#   .header{ text-align:center; margin:12px 0; }
#   .title { color: var(--ink); font-size: clamp(24px,6vw,40px); font-weight: 800; }

#   .card {
#     background: var(--card); border-radius:16px;
#     padding: 16px; box-shadow: 0 8px 16px rgba(0,0,0,.5);
#   }

#   .status { color: var(--muted); font-weight:600; font-size: clamp(13px,2.5vw,16px); margin-bottom: 8px; }

#   .word {
#     color: var(--ink); font-weight: 800;
#     font-size: clamp(24px,7vw,42px); letter-spacing: .25em;
#     text-align:center; margin: 6px 0 10px;
#   }

#   .kb {
#     display:grid; grid-template-columns: repeat(7, 1fr);
#     gap: 8px; margin-top: 14px;
#   }
#   @media (max-width: 520px){ .kb{ grid-template-columns: repeat(6,1fr);} }
#   @media (max-width: 380px){ .kb{ grid-template-columns: repeat(5,1fr);} }

#   .msg-win { color: var(--accent-2); font-weight:800; text-align:center; margin-top: 12px; }
#   .msg-lose{ color: var(--warn); font-weight:800; text-align:center; margin-top: 12px; }
# </style>
# """, unsafe_allow_html=True)

# # ---------- Words ----------
# WORDS = [
#     ("python", "Programming language 🐍"),
#     ("streamlit", "Easy web apps for Python"),
#     ("hangman", "This game’s name"),
#     ("variable", "Holds a value"),
#     ("function", "You call me with ()"),
# ]
# MAX_WRONG = 6

# # ---------- State ----------
# if "secret" not in st.session_state:
#     word, hint = random.choice(WORDS)
#     st.session_state.secret = word
#     st.session_state.hint = hint
#     st.session_state.good = set()
#     st.session_state.bad = set()
#     st.session_state.over = False
#     st.session_state.win = False

# def reset_game():
#     word, hint = random.choice(WORDS)
#     st.session_state.secret = word
#     st.session_state.hint = hint
#     st.session_state.good = set()
#     st.session_state.bad = set()
#     st.session_state.over = False
#     st.session_state.win = False

# def check_end():
#     sec = st.session_state.secret
#     if all(c in st.session_state.good for c in sec):
#         st.session_state.over = True
#         st.session_state.win = True
#     elif len(st.session_state.bad) >= MAX_WRONG:
#         st.session_state.over = True
#         st.session_state.win = False

# def masked_word(secret, good):
#     return " ".join([c.upper() if c in good else "_" for c in secret])

# # ---------- Layout ----------
# st.markdown('<div class="app-wrap">', unsafe_allow_html=True)
# st.markdown('<div class="header"><div class="title">🪢 Hangman</div></div>', unsafe_allow_html=True)

# with st.container():
#     st.markdown('<div class="card">', unsafe_allow_html=True)

#     wrong = len(st.session_state.bad)
#     st.markdown(
#         f"<div class='status'>Hint: {st.session_state.hint} | Lives: {MAX_WRONG-wrong}/{MAX_WRONG} | Wrong: {', '.join(sorted(st.session_state.bad)).upper() or '-'}</div>",
#         unsafe_allow_html=True,
#     )

#     st.markdown(f"<div class='word'>{masked_word(st.session_state.secret, st.session_state.good)}</div>", unsafe_allow_html=True)

#     # keyboard
#     letters = list(string.ascii_uppercase)
#     cols = st.columns(7)
#     for idx, L in enumerate(letters):
#         with cols[idx % 7]:
#             disabled = (
#                 L.lower() in st.session_state.good
#                 or L.lower() in st.session_state.bad
#                 or st.session_state.over
#             )
#             if st.button(L, use_container_width=True, disabled=disabled):
#                 if L.lower() in st.session_state.secret:
#                     st.session_state.good.add(L.lower())
#                 else:
#                     st.session_state.bad.add(L.lower())
#                 check_end()

#     # messages
#     if st.session_state.over:
#         if st.session_state.win:
#             st.markdown("<div class='msg-win'>🎉 You guessed it! Great job.</div>", unsafe_allow_html=True)
#         else:
#             st.markdown(f"<div class='msg-lose'>💀 You lost. Word was {st.session_state.secret.upper()}.</div>", unsafe_allow_html=True)
#         if st.button("🔄 Play Again", use_container_width=True):
#             reset_game()

#     st.markdown('</div>', unsafe_allow_html=True)  # /card

# st.markdown('</div>', unsafe_allow_html=True)  # /app-wrap






























# import streamlit as st
# import random
# import string

# # ---------- Page Setup ----------
# st.set_page_config(page_title="Hangman 🪢", page_icon="🪢", layout="centered")

# # ---------- Styling ----------
# st.markdown("""
# <style>
#   :root{
#     --bg:#0f172a;       /* slate-900 */
#     --card:#111827;     /* gray-900 */
#     --ink:#e5e7eb;      /* gray-200 */
#     --accent:#3b82f6;   /* blue-500 */
#     --accent-2:#22c55e; /* green-500 */
#     --warn:#ef4444;     /* red-500 */
#     --muted:#64748b;    /* slate-500 */
#     --key:#1f2937;      /* gray-800 */
#     --key-hover:#374151;/* gray-700 */
#     --disabled:#0b1222; /* darker */
#   }

#   body, .stApp { background: var(--bg) !important; }

#   .app-wrap{ max-width: 720px; margin: 8px auto 24px; padding: 0 12px; }

#   .header {
#     display:flex; align-items:center; justify-content:center; position:relative;
#     margin: 6px 0 14px;
#   }
#   .title {
#     color: var(--ink); font-size: clamp(24px, 6vw, 40px); font-weight: 800;
#     text-align:center; letter-spacing:.5px;
#   }
#   .restart {
#     position:absolute; right:0; top:50%; transform: translateY(-50%);
#     background: var(--accent); color:white; text-decoration:none;
#     border-radius: 12px; padding: 8px 12px; font-weight:700; font-size: 14px;
#     box-shadow: 0 2px 0 rgba(0,0,0,.35);
#   }
#   .restart:hover{ background:#60a5fa; color:#0b1222; }

#   .card {
#     background: var(--card); border:1px solid #0b1222; border-radius:16px;
#     padding: 16px; box-shadow: 0 10px 18px rgba(0,0,0,.25);
#   }

#   .status {
#     display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap;
#     color: var(--muted); font-weight:600; font-size: clamp(13px, 2.5vw, 16px);
#     margin-bottom: 8px;
#   }

#   .word {
#     color: var(--ink); font-weight: 800;
#     font-size: clamp(24px, 7vw, 42px); letter-spacing: .25em;
#     text-align:center; margin: 6px 0 10px;
#     word-break: break-word;
#   }

#   .hint { color: #cbd5e1; text-align:center; font-size: 14px; margin-top: 6px; }

#   /* Keyboard grid */
#   .kb {
#     display:grid; grid-template-columns: repeat(7, 1fr);
#     gap: 8px; margin-top: 14px;
#   }
#   @media (max-width: 520px){
#     .kb{ grid-template-columns: repeat(6, 1fr); gap:6px; }
#   }
#   @media (max-width: 380px){
#     .kb{ grid-template-columns: repeat(5, 1fr); gap:6px; }
#   }

#   .k, .k-disabled {
#     display:flex; align-items:center; justify-content:center; user-select:none;
#     text-decoration:none; border-radius:12px; font-weight:800;
#     height: clamp(42px, 10vw, 56px);
#     font-size: clamp(14px, 4.2vw, 18px);
#     letter-spacing:.02em;
#     background: var(--key); color: var(--ink);
#     box-shadow: 0 2px 0 rgba(0,0,0,.35);
#   }
#   .k:hover{ background: var(--key-hover); }
#   .k-disabled{ background: var(--disabled); color:#475569; pointer-events:none; }

#   .msg-win { color: var(--accent-2); font-weight:800; font-size: clamp(16px, 4.5vw, 20px); text-align:center; margin-top: 10px; }
#   .msg-lose{ color: var(--warn);      font-weight:800; font-size: clamp(16px, 4.5vw, 20px); text-align:center; margin-top: 10px; }

#   .small { color: var(--muted); text-align:center; font-size: 12px; margin-top: 8px; }
# </style>
# """, unsafe_allow_html=True)

# # ---------- Words (simplified scope: small predefined list) ----------
# WORDS = [
#     ("python", "Programming language 🐍"),
#     ("streamlit", "Easy web apps for Python"),
#     ("hangman", "This game’s name"),
#     ("variable", "Holds a value"),
#     ("function", "You call me with ()"),
# ]

# MAX_WRONG = 6  # classic hangman limit

# # ---------- Session State ----------
# if "secret" not in st.session_state:
#     word, hint = random.choice(WORDS)
#     st.session_state.secret = word
#     st.session_state.hint = hint
#     st.session_state.good = set()
#     st.session_state.bad = set()
#     st.session_state.over = False
#     st.session_state.win = False

# # ---------- Helpers ----------
# def masked_word(secret: str, good: set[str]) -> str:
#     return " ".join([c.upper() if c in good else "_" for c in secret])

# def check_end():
#     secret = st.session_state.secret
#     good = st.session_state.good
#     bad  = st.session_state.bad
#     if all(c in good for c in secret):
#         st.session_state.over = True
#         st.session_state.win = True
#     elif len(bad) >= MAX_WRONG:
#         st.session_state.over = True
#         st.session_state.win = False

# def reset_game():
#     word, hint = random.choice(WORDS)
#     st.session_state.secret = word
#     st.session_state.hint = hint
#     st.session_state.good = set()
#     st.session_state.bad = set()
#     st.session_state.over = False
#     st.session_state.win = False

# # ---------- Handle query params (for keyboard clicks & restart) ----------
# qp = st.query_params
# if "restart" in qp:
#     reset_game()
#     del qp["restart"]
#     st.rerun()

# if "guess" in qp and not st.session_state.over:
#     letter = qp.get("guess", "").lower()
#     if letter and letter in string.ascii_lowercase:
#         if letter in st.session_state.secret:
#             st.session_state.good.add(letter)
#         else:
#             st.session_state.bad.add(letter)
#         check_end()
#     # clear param so refresh doesn't re-guess
#     if "guess" in qp:
#         del qp["guess"]
#     st.rerun()

# # ---------- Hangman SVG (simple, readable, responsive) ----------
# def hangman_svg(wrong: int) -> str:
#     # draw gallows + add body parts per wrong guess (0..6)
#     parts = []
#     # base frame
#     parts.append('<line x1="10" y1="190" x2="190" y2="190" stroke="#475569" stroke-width="8"/>')   # ground
#     parts.append('<line x1="40" y1="190" x2="40"  y2="20"  stroke="#64748b" stroke-width="8"/>')   # pole
#     parts.append('<line x1="40" y1="20"  x2="130" y2="20"  stroke="#64748b" stroke-width="8"/>')   # top
#     parts.append('<line x1="130" y1="20" x2="130" y2="45"  stroke="#64748b" stroke-width="6"/>')   # rope
#     # body parts
#     if wrong >= 1: parts.append('<circle cx="130" cy="65" r="18" fill="none" stroke="#ef4444" stroke-width="5"/>') # head
#     if wrong >= 2: parts.append('<line x1="130" y1="83" x2="130" y2="125" stroke="#ef4444" stroke-width="5"/>')    # body
#     if wrong >= 3: parts.append('<line x1="130" y1="95" x2="110" y2="112" stroke="#ef4444" stroke-width="5"/>')    # left arm
#     if wrong >= 4: parts.append('<line x1="130" y1="95" x2="150" y2="112" stroke="#ef4444" stroke-width="5"/>')    # right arm
#     if wrong >= 5: parts.append('<line x1="130" y1="125" x2="115" y2="155" stroke="#ef4444" stroke-width="5"/>')   # left leg
#     if wrong >= 6: parts.append('<line x1="130" y1="125" x2="145" y2="155" stroke="#ef4444" stroke-width="5"/>')   # right leg
#     return f'''
#     <svg viewBox="0 0 200 200" width="100%" height="auto" style="max-width:280px; display:block; margin:0 auto;">
#       {"".join(parts)}
#     </svg>'''

# # ---------- UI ----------
# st.markdown('<div class="app-wrap">', unsafe_allow_html=True)

# # header (title + restart)
# st.markdown("""
# <div class="header">
#   <div class="title">🪢 Hangman</div>
#   <a class="restart" href="?restart=1" title="Restart">↻ New</a>
# </div>
# """, unsafe_allow_html=True)

# with st.container():
#     st.markdown('<div class="card">', unsafe_allow_html=True)

#     # status row
#     wrong = len(st.session_state.bad)
#     st.markdown(f"""
#       <div class="status">
#         <div>❓ Hint: <span style="color:#cbd5e1">{st.session_state.hint}</span></div>
#         <div>❤️ Lives: <span style="color:{'#22c55e' if MAX_WRONG-wrong>=4 else '#f59e0b' if MAX_WRONG-wrong>=2 else '#ef4444'}">{MAX_WRONG - wrong}</span> / {MAX_WRONG}</div>
#         <div>❌ Wrong: <span style="color:#fca5a5">{', '.join(sorted(st.session_state.bad)).upper() or '-'}</span></div>
#       </div>
#     """, unsafe_allow_html=True)

#     # hangman drawing
#     st.markdown(hangman_svg(wrong), unsafe_allow_html=True)

#     # masked word
#     st.markdown(f'<div class="word">{masked_word(st.session_state.secret, st.session_state.good)}</div>', unsafe_allow_html=True)

#     # keyboard
#     letters = list(string.ascii_uppercase)
#     kb_html = ['<div class="kb">']
#     for L in letters:
#         used = (L.lower() in st.session_state.good) or (L.lower() in st.session_state.bad) or st.session_state.over
#         if used:
#             kb_html.append(f'<div class="k-disabled">{L}</div>')
#         else:
#             kb_html.append(f'<a class="k" href="?guess={L.lower()}" onclick="this.classList.add(\'k-disabled\')">{L}</a>')
#     kb_html.append('</div>')
#     st.markdown("".join(kb_html), unsafe_allow_html=True)

#     # messages
#     if st.session_state.over:
#         if st.session_state.win:
#             st.markdown('<div class="msg-win">🎉 You guessed it! Great job.</div>', unsafe_allow_html=True)
#         else:
#             st.markdown(f'<div class="msg-lose">💀 You lost. The word was <b>{st.session_state.secret.upper()}</b>.</div>', unsafe_allow_html=True)
#         st.markdown('<div class="small">Tap <b>New</b> to play again.</div>', unsafe_allow_html=True)

#     st.markdown('</div>', unsafe_allow_html=True)  # /card

# st.markdown('</div>', unsafe_allow_html=True)  # /app-wrap





















# import streamlit as st
# import random
# import string

# # -------------------- Page & Base Styles --------------------
# st.set_page_config(page_title="Hangman 🪓", page_icon="🪓", layout="centered")

# st.markdown("""
# <style>
#   :root{
#     --bg:#0f172a;          /* slate-900 */
#     --panel:#111827;       /* gray-900 */
#     --text:#e5e7eb;        /* gray-200 */
#     --muted:#9ca3af;       /* gray-400 */
#     --accent:#22c55e;      /* green-500 */
#     --warn:#fbbf24;        /* amber-400 */
#     --danger:#ef4444;      /* red-500 */
#     --key:#1f2937;         /* gray-800 */
#     --key-hover:#374151;   /* gray-700 */
#     --key-disabled:#0b1220;/* darker */
#   }
#   body, .stApp { background: var(--bg); }
#   .wrap { max-width: 860px; margin: 0 auto; padding: 8px 10px 24px; }
#   .header {
#     display:flex; align-items:center; justify-content:center; position:relative;
#     margin: 8px 0 6px;
#   }
#   .title {
#     color: var(--text); font-weight: 800;
#     font-size: clamp(26px, 4.5vw, 40px); text-align:center;
#   }
#   .restart {
#     position:absolute; right:0; top:50%; transform: translateY(-50%);
#     background:#2563eb; color:#fff; text-decoration:none;
#     padding: 6px 12px; border-radius: 12px; font-weight:700; font-size: 14px;
#     box-shadow: 0 2px 0 rgba(0,0,0,.25);
#   }
#   .restart:hover{ background:#60a5fa; color:#111 }
#   .panel {
#     background: var(--panel); border-radius: 16px; padding: 14px 16px; 
#     box-shadow: 0 0 0 1px rgba(255,255,255,.06) inset;
#   }
#   .word {
#     letter-spacing:.2em; font-weight: 900;
#     color: var(--text); text-align:center;
#     font-size: clamp(22px, 6.5vw, 44px);
#     line-height: 1.25; margin: 10px 0 4px;
#   }
#   .hint { color: var(--muted); text-align:center; margin: 6px 0 2px; }
#   .lives {
#     text-align:center; margin: 6px 0 10px; font-weight:700;
#     color: var(--warn);
#   }
#   .status-win { color: var(--accent); text-align:center; font-size: clamp(18px, 3.8vw, 24px); font-weight:800; }
#   .status-lose{ color: var(--danger); text-align:center; font-size: clamp(18px, 3.8vw, 24px); font-weight:800; }
#   /* Responsive on-screen keyboard */
#   .kb {
#     display:grid; gap:8px;
#     grid-template-columns: repeat(auto-fit, minmax(48px, 1fr));
#     margin-top: 10px;
#   }
#   .key, .key-disabled {
#     display:flex; align-items:center; justify-content:center;
#     background: var(--key); color: var(--text); text-decoration:none;
#     border-radius: 12px; padding: 10px 0; font-weight:800;
#     font-size: clamp(14px, 4vw, 18px);
#     user-select:none; box-shadow: 0 2px 0 rgba(0,0,0,.25);
#   }
#   .key:hover{ background: var(--key-hover); }
#   .key-disabled { pointer-events:none; background: var(--key-disabled); color: #475569; }
#   .mono {
#     font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
#     color: var(--muted);
#   }
#   .hang {
#     font-size: clamp(12px, 3.2vw, 16px);
#     white-space: pre; text-align:center; line-height: 1.1; color: var(--muted);
#     margin: 4px 0 2px;
#   }
# </style>
# <div class="wrap">
#   <div class="header">
#     <div class="title">🪓 Hangman</div>
#     <a class="restart" href="?new=1">Restart</a>
#   </div>
# </div>
# """, unsafe_allow_html=True)

# # -------------------- Game Data --------------------
# WORDS = [
#     "PYTHON", "STREAMLIT", "HANGMAN", "CODING", "ALGORITHM"
# ]  # small fixed list (per task)

# MAX_WRONG = 6

# HANGMAN_PICS = [
# r"""
#  +---+
#  |   |
#      |
#      |
#      |
#      |
# =====""",
# r"""
#  +---+
#  |   |
#  O   |
#      |
#      |
#      |
# =====""",
# r"""
#  +---+
#  |   |
#  O   |
#  |   |
#      |
#      |
# =====""",
# r"""
#  +---+
#  |   |
#  O   |
# /|   |
#      |
#      |
# =====""",
# r"""
#  +---+
#  |   |
#  O   |
# /|\  |
#      |
#      |
# =====""",
# r"""
#  +---+
#  |   |
#  O   |
# /|\  |
# /    |
#      |
# =====""",
# r"""
#  +---+
#  |   |
#  O   |
# /|\  |
# / \  |
#      |
# =====""",
# ]

# # -------------------- Session State --------------------
# ss = st.session_state
# if "secret" not in ss:
#     ss.secret = random.choice(WORDS)
# if "guessed" not in ss:
#     ss.guessed = set()
# if "wrong" not in ss:
#     ss.wrong = 0
# if "status" not in ss:
#     ss.status = "playing"  # "playing" | "won" | "lost"

# # query param handler for restart / guess
# qp = st.query_params
# if "new" in qp:
#     ss.secret = random.choice(WORDS)
#     ss.guessed = set()
#     ss.wrong = 0
#     ss.status = "playing"
#     del qp["new"]
#     st.rerun()

# if "g" in qp and ss.status == "playing":
#     try:
#         letter = str(qp["g"]).upper()
#         if len(letter) == 1 and letter in string.ascii_uppercase and letter not in ss.guessed:
#             ss.guessed.add(letter)
#             if letter not in ss.secret:
#                 ss.wrong += 1
#             # update status
#             if ss.wrong >= MAX_WRONG:
#                 ss.status = "lost"
#             elif all(ch in ss.guessed for ch in ss.secret):
#                 ss.status = "won"
#     except Exception:
#         pass
#     # clear param and rerun to avoid double-processing
#     if "g" in qp: del qp["g"]
#     st.rerun()

# # -------------------- Derived UI Values --------------------
# display_word = " ".join([c if (c in ss.guessed or ss.status == "lost") else "_" for c in ss.secret])

# # -------------------- Main Panel --------------------
# st.markdown('<div class="wrap">', unsafe_allow_html=True)
# st.markdown('<div class="panel">', unsafe_allow_html=True)

# # Gallows + Lives
# st.markdown(f'<div class="hang mono">{HANGMAN_PICS[min(ss.wrong, MAX_WRONG)]}</div>', unsafe_allow_html=True)
# st.markdown(f'<div class="lives">Lives left: {MAX_WRONG - ss.wrong}</div>', unsafe_allow_html=True)

# # Word
# st.markdown(f'<div class="word">{display_word}</div>', unsafe_allow_html=True)

# # Status
# if ss.status == "won":
#     st.markdown('<div class="status-win">🎉 You guessed it! Great job.</div>', unsafe_allow_html=True)
# elif ss.status == "lost":
#     st.markdown(f'<div class="status-lose">💀 You lost. The word was <span class="mono">{ss.secret}</span>.</div>', unsafe_allow_html=True)
# else:
#     st.markdown('<div class="hint">Pick a letter:</div>', unsafe_allow_html=True)

# # Keyboard (responsive, A–Z)
# keys_html = []
# for ch in string.ascii_uppercase:
#     if ss.status != "playing" or ch in ss.guessed:
#         keys_html.append(f'<div class="key-disabled">{ch}</div>')
#     else:
#         keys_html.append(f'<a class="key" href="?g={ch}">{ch}</a>')

# st.markdown(f'<div class="kb">{"".join(keys_html)}</div>', unsafe_allow_html=True)

# st.markdown('</div>', unsafe_allow_html=True)   # /panel
# st.markdown('</div>', unsafe_allow_html=True)   # /wrap
