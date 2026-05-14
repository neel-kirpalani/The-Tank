import streamlit as st
import time
from agents import call_shark
from prompts import (
    KEVIN_PROMPT, BARBARA_PROMPT, MARK_PROMPT,
    KEVIN_VERDICT_PROMPT, BARBARA_VERDICT_PROMPT, MARK_VERDICT_PROMPT,
    PREP_CHECKLIST_PROMPT
)
from utils import format_history, format_currency, calculate_valuation, parse_decision

# ==========================================
# GLOBAL CSS INJECTION
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;600;700&display=swap');

/* Main font and background */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #ffffff;
}

.stApp {
    background-color: #0a0a0a;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background-color: #111111;
    border-right: 1px solid #f0c040;
}

[data-testid="stSidebar"] label {
    color: #f0c040 !important;
    text-transform: uppercase;
    letter-spacing: 1px;
    font-size: 12px !important;
}

[data-testid="stSidebar"] input, [data-testid="stSidebar"] textarea, [data-testid="stSidebar"] select {
    background-color: #1a1a1a !important;
    color: #ffffff !important;
    border: 1px solid #333333;
}
[data-testid="stSidebar"] input:focus, [data-testid="stSidebar"] textarea:focus, [data-testid="stSidebar"] select:focus {
    border-color: #f0c040 !important;
    box-shadow: none !important;
}

/* Hide default menu and footer */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Custom Headings */
.main-header {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 48px;
    color: #f0c040;
    text-align: center;
    letter-spacing: 4px;
    text-shadow: 0 0 20px rgba(240,192,64,0.5);
    margin-bottom: 0px;
}

.sub-header {
    font-size: 14px;
    color: #888888;
    text-align: center;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 32px;
}

/* Progress bar override */
.stProgress > div > div > div > div {
    background-color: #f0c040 !important;
}

/* Buttons */
.stButton > button {
    background-color: #f0c040 !important;
    color: #000000 !important;
    font-weight: 700 !important;
    border-radius: 4px !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
    padding: 12px 32px !important;
    border: none !important;
    transition: 0.2s !important;
}
.stButton > button:hover {
    background-color: #ffffff !important;
    color: #000000 !important;
}

/* Round indicator badge */
.round-badge {
    background-color: #1a1a1a;
    border: 1px solid #f0c040;
    color: #f0c040;
    padding: 6px 16px;
    border-radius: 20px;
    font-size: 13px;
    display: inline-block;
    margin-bottom: 16px;
    font-weight: bold;
}

/* Chat Thread Container */
.chat-container {
    max-height: 500px;
    overflow-y: auto;
    padding: 16px;
    background: transparent;
}

/* Chat Bubbles */
.chat-row-left {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    margin-bottom: 20px;
}
.chat-row-right {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 20px;
}

.avatar {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    flex-shrink: 0;
}

.bubble-left {
    background-color: #1a1a1a;
    border-radius: 0px 16px 16px 16px;
    padding: 14px 18px;
    max-width: 75%;
    box-shadow: 0 2px 8px rgba(0,0,0,0.4);
}
.bubble-right {
    background-color: #1e3a1e;
    border: 1px solid rgba(76, 175, 80, 0.4);
    border-radius: 16px 0px 16px 16px;
    padding: 14px 18px;
    max-width: 75%;
}

.shark-label {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 6px;
}
.founder-label {
    font-size: 11px;
    color: #4caf50;
    text-align: right;
    text-transform: uppercase;
    margin-bottom: 6px;
}

.message-text {
    font-size: 15px;
    line-height: 1.6;
    color: #e0e0e0;
}

/* Main content container */
.main-container {
    max-width: 900px;
    margin: 0 auto;
    padding: 20px;
}

/* Verdict Cards */
.verdict-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
    margin-bottom: 24px;
}

.verdict-card {
    background-color: #111111;
    border-radius: 12px;
    padding: 20px;
}

.verdict-deal { border: 2px solid #4caf50; }
.verdict-nodeal { border: 2px solid #f44336; }

.verdict-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 24px;
    margin-top: 10px;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# SESSION STATE INITIALIZATION
# ==========================================
if "game_started" not in st.session_state:
    st.session_state.game_started = False
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_round" not in st.session_state:
    st.session_state.current_round = 1
if "waiting_for_user" not in st.session_state:
    st.session_state.waiting_for_user = False
if "show_verdict" not in st.session_state:
    st.session_state.show_verdict = False
if "verdicts" not in st.session_state:
    st.session_state.verdicts = {}
if "checklist" not in st.session_state:
    st.session_state.checklist = ""
if "pitch_data" not in st.session_state:
    st.session_state.pitch_data = {}

# Shark configs
SHARK_COLORS = {
    "kevin": "#4fc3f7",
    "barbara": "#ff8a65",
    "mark": "#ce93d8"
}
SHARK_EMOJIS = {
    "kevin": "💰",
    "barbara": "🌟",
    "mark": "🚀"
}
SHARK_NAMES = {
    "kevin": "Kevin O'Leary",
    "barbara": "Barbara Corcoran",
    "mark": "Mark Cuban"
}

def get_shark_prompt(shark, pitch):
    if shark == "kevin":
        return KEVIN_PROMPT.format(**pitch)
    elif shark == "barbara":
        return BARBARA_PROMPT.format(**pitch)
    else:
        return MARK_PROMPT.format(**pitch)

def get_shark_for_round(r):
    # Round 1: Kevin
    # Round 2: Barbara
    # Round 3: Mark
    # Round 4: Kevin
    # Round 5: Barbara
    # Round 6: Mark
    seq = ["kevin", "barbara", "mark", "kevin", "barbara", "mark"]
    return seq[r - 1]

def trigger_shark_turn():
    if st.session_state.current_round <= 6:
        shark = get_shark_for_round(st.session_state.current_round)
        history = format_history(st.session_state.messages)
        
        pitch_context = st.session_state.pitch_data.copy()
        pitch_context["history"] = history
        
        prompt = get_shark_prompt(shark, pitch_context)
        with st.spinner(f"{SHARK_NAMES[shark]} is thinking..."):
            response = call_shark(prompt)
            
        st.session_state.messages.append({"role": shark, "content": response})
        st.session_state.waiting_for_user = True

def generate_verdicts():
    history = format_history(st.session_state.messages)
    pitch_context = st.session_state.pitch_data.copy()
    pitch_context["history"] = history
    
    with st.spinner("The Sharks are deciding..."):
        v_kevin = call_shark(KEVIN_VERDICT_PROMPT.format(**pitch_context), user_trigger="Deliver your verdict.")
        st.session_state.verdicts["kevin"] = v_kevin
        
        v_barbara = call_shark(BARBARA_VERDICT_PROMPT.format(**pitch_context), user_trigger="Deliver your verdict.")
        st.session_state.verdicts["barbara"] = v_barbara
        
        v_mark = call_shark(MARK_VERDICT_PROMPT.format(**pitch_context), user_trigger="Deliver your verdict.")
        st.session_state.verdicts["mark"] = v_mark
        
        checklist_input = pitch_context.copy()
        checklist_input["kevin_verdict"] = v_kevin
        checklist_input["barbara_verdict"] = v_barbara
        checklist_input["mark_verdict"] = v_mark
        
        checklist = call_shark(PREP_CHECKLIST_PROMPT.format(**checklist_input), user_trigger="Generate checklist.")
        st.session_state.checklist = checklist

# ==========================================
# SIDEBAR UI
# ==========================================
if not st.session_state.game_started:
    with st.sidebar:
        st.markdown("<h1 style='color:#f0c040; font-family:\"Bebas Neue\", sans-serif; font-size:36px; text-align:center;'>🦈 THE TANK</h1>", unsafe_allow_html=True)
        
        idea = st.text_area("YOUR STARTUP PITCH", placeholder="Describe your startup idea in 3-4 sentences. What does it do, who is it for, and what problem does it solve?", height=120, key="idea_input")
        name = st.text_input("STARTUP NAME", placeholder="e.g. SnapFit, BuilderAI, CampusEats", key="startup_name")
        industry = st.selectbox("INDUSTRY", options=["SaaS / Software", "Consumer App", "E-commerce", "EdTech", "Fintech", "Biotech / Health", "Hardware", "Food & Beverage", "Other"], key="industry")
        stage = st.radio("CURRENT STAGE", options=["💡 Just an idea", "🔧 MVP built", "🚀 Already launched"], key="stage")
        
        funding = st.number_input("FUNDING ASK ($)", min_value=10000, max_value=10000000, value=250000, step=10000, format="%d", key="funding_ask")
        st.markdown(f"<p style='color:#f0c040; font-size:11px; margin-top:-10px; margin-bottom:15px'>Asking: {format_currency(funding)}</p>", unsafe_allow_html=True)
        
        equity = st.number_input("EQUITY OFFERED (%)", min_value=1, max_value=49, value=10, step=1, key="equity_offered")
        valuation = calculate_valuation(funding, equity)
        st.markdown(f"<p style='color:#f0c040; font-size:11px; margin-top:-10px; margin-bottom:20px'>Implied Valuation: {format_currency(valuation)}</p>", unsafe_allow_html=True)
        
        if st.button("🦈 ENTER THE TANK", use_container_width=True):
            if not idea.strip() or not name.strip():
                st.error("Please fill in your pitch and startup name before entering the Tank.")
            else:
                st.session_state.pitch_data = {
                    "startup_name": name,
                    "idea": idea,
                    "industry": industry,
                    "stage": stage,
                    "funding_ask": funding,
                    "equity_offered": equity,
                    "valuation": valuation
                }
                st.session_state.game_started = True
                st.rerun()

# ==========================================
# MAIN PANEL
# ==========================================
st.markdown("<div class='main-container'>", unsafe_allow_html=True)

st.markdown("<div class='main-header'>🦈 SHARK TANK SIMULATOR</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-header'>POWERED BY AI  •  PITCH. DEFEND. SURVIVE.</div>", unsafe_allow_html=True)
st.markdown("<hr style='border: 1px solid #f0c040; opacity: 0.3; margin-top:-15px; margin-bottom:30px;'>", unsafe_allow_html=True)

if st.session_state.game_started:
    # Pitch Summary Card
    p = st.session_state.pitch_data
    summary_html = f"""
    <div style='background-color:#111111; border: 1px solid #f0c040; border-radius: 12px; padding: 20px; margin-bottom: 30px;'>
        <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:15px;'>
            <div style='font-family:\"Bebas Neue\", sans-serif; font-size:22px; color:#f0c040;'>{p['startup_name']}</div>
            <div style='border: 1px solid #f0c040; color:#f0c040; padding:4px 10px; border-radius:12px; font-size:12px; font-weight:bold;'>{p['industry']}</div>
        </div>
        <div style='display:flex; gap:10px; margin-bottom:15px;'>
            <div style='background:#1a1a1a; border:1px solid #333; border-radius:20px; padding:6px 14px; font-size:13px; color:#ccc;'>💰 Asking {format_currency(p['funding_ask'])}</div>
            <div style='background:#1a1a1a; border:1px solid #333; border-radius:20px; padding:6px 14px; font-size:13px; color:#ccc;'>📊 {p['equity_offered']}% Equity</div>
            <div style='background:#1a1a1a; border:1px solid #333; border-radius:20px; padding:6px 14px; font-size:13px; color:#ccc;'>📈 Valuation: {format_currency(p['valuation'])}</div>
        </div>
        <div style='font-size:14px; color:#aaaaaa; font-style:italic;'>{p['idea']}</div>
    </div>
    """
    st.markdown(summary_html, unsafe_allow_html=True)
    
    # Shark Turn Logic (if not waiting for user and game is active)
    if not st.session_state.waiting_for_user and not st.session_state.show_verdict and st.session_state.current_round <= 6:
        trigger_shark_turn()
        st.rerun()

    # Round Indicator
    if st.session_state.current_round <= 6 and not st.session_state.show_verdict:
        shark_key = get_shark_for_round(st.session_state.current_round)
        shark_name = SHARK_NAMES[shark_key]
        
        st.markdown(f"<div class='round-badge'>ROUND {st.session_state.current_round} OF 6 — {shark_name.upper()} IS SPEAKING</div>", unsafe_allow_html=True)
        st.progress(st.session_state.current_round / 6.0)
        
        intro_texts = {
            "kevin": "💰 Kevin O'Leary is studying your numbers...",
            "barbara": "🌟 Barbara Corcoran wants to know your story...",
            "mark": "🚀 Mark Cuban is thinking about scale..."
        }
        st.markdown(f"<p style='color:#aaaaaa; font-size:13px; margin-top:8px;'>{intro_texts[shark_key]}</p>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

    # Chat Thread
    chat_html = "<div class='chat-container'>"
    for msg in st.session_state.messages:
        content = msg['content'].replace('\n', '<br>')
        if msg['role'] == 'founder':
            chat_html += f"<div class='chat-row-right'><div class='bubble-right'><div class='founder-label'>You — Founder</div><div class='message-text'>{content}</div></div></div>"
        else:
            shark = msg['role']
            color = SHARK_COLORS[shark]
            color_rgba = color.replace('#', '')
            r, g, b = tuple(int(color_rgba[i:i+2], 16) for i in (0, 2, 4))
            emoji = SHARK_EMOJIS[shark]
            name = SHARK_NAMES[shark]
            
            chat_html += f"<div class='chat-row-left'><div class='avatar' style='border-color: {color};'>{emoji}</div><div class='bubble-left' style='border-color: rgba({r},{g},{b},0.4);'><div class='shark-label' style='color: {color};'>{name}</div><div class='message-text'>{content}</div></div></div>"
    chat_html += "</div>"
    st.markdown(chat_html, unsafe_allow_html=True)

    # User Input
    if st.session_state.waiting_for_user and st.session_state.current_round <= 6 and not st.session_state.show_verdict:
        st.markdown("<hr style='border: 1px solid #333;'>", unsafe_allow_html=True)
        user_ans = st.text_area("YOUR ANSWER", placeholder="Type your response to the shark...", height=100, key=f"user_ans_{st.session_state.current_round}")
        
        if st.button("📢 SEND ANSWER", use_container_width=False):
            if user_ans.strip():
                st.session_state.messages.append({"role": "founder", "content": user_ans})
                st.session_state.waiting_for_user = False
                
                if st.session_state.current_round < 6:
                    st.session_state.current_round += 1
                else:
                    st.session_state.show_verdict = True
                st.rerun()
            else:
                st.error("Please enter an answer.")

    # Verdict Card UI
    if st.session_state.show_verdict:
        st.markdown("<br><br><hr style='border: 1px solid #f0c040; opacity: 0.5;'><br>", unsafe_allow_html=True)
        
        # Use a container to ensure verdict UI stays together at the bottom
        with st.container():
            # Generate verdicts if they haven't been generated yet
            if not st.session_state.verdicts:
                st.markdown("<div style='font-family:\"Bebas Neue\", sans-serif; font-size:36px; color:#f0c040; text-align:center; margin-bottom:24px;'>THE SHARKS ARE DECIDED...</div>", unsafe_allow_html=True)
                with st.status("📊 Calculating Shark Verdicts...", expanded=True) as status:
                    st.write("Kevin is checking margins...")
                    generate_verdicts()
                    status.update(label="✅ Verdicts Ready!", state="complete", expanded=False)
                st.rerun()

            st.markdown("<div style='font-family:\"Bebas Neue\", sans-serif; font-size:36px; color:#f0c040; text-align:center; margin-bottom:24px;'>THE SHARKS HAVE DECIDED</div>", unsafe_allow_html=True)
            
            deals_count = 0
        cards_html = "<div class='verdict-grid'>"
        
        for shark in ["kevin", "barbara", "mark"]:
            v_text = st.session_state.verdicts.get(shark, "")
            decision = parse_decision(v_text)
            is_deal = (decision == "DEAL")
            if is_deal:
                deals_count += 1
                
            color = SHARK_COLORS[shark]
            emoji = SHARK_EMOJIS[shark]
            name = SHARK_NAMES[shark]
            
            border_class = "verdict-deal" if is_deal else "verdict-nodeal"
            status_text = "DEAL ✅" if is_deal else "NO DEAL ❌"
            status_color = "#4caf50" if is_deal else "#f44336"
            
            # Extract score
            score = ""
            for line in v_text.split('\n'):
                if "SCORE:" in line.upper():
                    score = line.split(":")[-1].strip()
                    break
                    
            # Parse sections for display
            lines = [l for l in v_text.split('\n') if l.strip()]
            reason_idx = -1
            for i, l in enumerate(lines):
                if l.upper().startswith("REASON:"):
                    reason_idx = i
                    break
            
            reason = ""
            if reason_idx >= 0:
                reason = lines[reason_idx].replace("REASON:", "", 1).strip()
                
            bullet_html = "<ul style='padding-left: 20px; font-size: 14px; margin-top: 10px;'>"
            in_bullets = False
            for line in lines[reason_idx+1:]:
                if "SCORE:" in line.upper():
                    continue
                if line.strip().startswith("-"):
                    bullet_html += f"<li>{line.strip()[1:].strip()}</li>"
                    in_bullets = True
                elif not in_bullets and not line.strip().startswith("-"):
                    bullet_html += f"<div style='margin-top:10px; font-weight:bold; font-size:12px; color:#aaa;'>{line}</div>"
            bullet_html += "</ul>"
            
            cards_html += f"<div class='verdict-card {border_class}'><div style='color: {color}; font-weight:bold; font-size:14px; text-transform:uppercase;'>{emoji} {name}</div><div class='verdict-title' style='color:{status_color};'>{status_text}</div><div style='color:#f0c040; font-size:14px; font-weight:bold; margin-bottom:12px;'>Score: {score}</div><div style='font-style:italic; font-size:14px; color:#cccccc; line-height:1.4;'>\"{reason}\"</div>{bullet_html}</div>"
        
        cards_html += "</div>"
        st.markdown(cards_html, unsafe_allow_html=True)
        
        # Summary banner
        if deals_count == 0:
            sum_text, sum_color, msg = "0/3 SHARKS IN", "#f44336", "NO DEAL ❌ Back to the drawing board."
        elif deals_count == 1:
            sum_text, sum_color, msg = "1/3 SHARKS IN", "#ff9800", "TOUGH CROWD 😬"
        elif deals_count == 2:
            sum_text, sum_color, msg = "2/3 SHARKS IN", "#f0c040", "CONDITIONAL DEAL 🤝"
        else:
            sum_text, sum_color, msg = "3/3 SHARKS IN", "#4caf50", "UNANIMOUS DEAL 🎉"
            
        st.markdown(f"<div style='text-align:center; padding: 20px; background-color:#111111; border-radius:12px; margin-bottom:30px; border: 1px solid {sum_color};'><div style='font-size:18px; color:#ccc; margin-bottom:5px;'>{sum_text}</div><div style='font-family:\"Bebas Neue\", sans-serif; font-size:32px; color:{sum_color};'>{msg}</div></div>", unsafe_allow_html=True)
        
        # Prep Checklist Card
        checklist_lines = st.session_state.checklist.split('\n')
        checklist_html = ""
        for line in checklist_lines:
            if line.strip():
                item = line.replace("☐", "").strip()
                if item.startswith("-"): item = item[1:].strip()
                checklist_html += f"<div style='margin-bottom:8px; display:flex; gap:10px;'><span style='color:#f0c040;'>☐</span> <span>{item}</span></div>"
                
        st.markdown(f"<div style='background-color:#0d1a0d; border: 1px solid #4caf50; border-radius: 12px; padding: 20px; margin-bottom: 30px;'><div style='font-family:\"Bebas Neue\", sans-serif; font-size:24px; color:#4caf50; margin-bottom:15px;'>📋 BEFORE YOU PITCH REAL INVESTORS</div><div style='font-size:15px; line-height:1.5;'>{checklist_html}</div></div>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 PITCH AGAIN", use_container_width=True):
                st.session_state.clear()
                st.rerun()
        with col2:
            # Just a placeholder for the second column or removed
            pass

st.markdown("</div>", unsafe_allow_html=True) # End main-container
