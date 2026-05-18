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
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@300;400;600;700;800&display=swap');

/* Main font and background */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #ffffff;
}

.stApp {
    background: radial-gradient(circle at top right, #1a1a1a, #0a0a0a);
}

/* Hide default Streamlit header and footer */
[data-testid="stHeader"], footer {
    display: none !important;
}


/* Glassmorphism utility */
.glass {
    background: rgba(255, 255, 255, 0.03);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 16px;
}

/* Glassmorphic Streamlit Widget Styling */
.stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"], .stNumberInput input {
    background-color: rgba(255, 255, 255, 0.03) !important;
    color: #ffffff !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 12px !important;
    padding: 12px !important;
    font-size: 14px !important;
    transition: all 0.3s ease !important;
}

.stTextInput input:focus, .stTextArea textarea:focus, .stSelectbox [data-baseweb="select"]:focus, .stNumberInput input:focus {
    border-color: rgba(240, 192, 64, 0.6) !important;
    box-shadow: 0 0 15px rgba(240, 192, 64, 0.15) !important;
    background-color: rgba(255, 255, 255, 0.06) !important;
}

/* Widget labels styling */
label[data-testid="stWidgetLabel"] p {
    color: #f0c040 !important;
    text-transform: uppercase !important;
    letter-spacing: 2px !important;
    font-weight: 700 !important;
    font-size: 11px !important;
    margin-bottom: 8px !important;
}

/* Radio button styles */
div[data-testid="stRadio"] label {
    color: #ffffff !important;
    font-size: 14px !important;
}


/* Custom Headings */
.main-header {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 64px;
    background: linear-gradient(to bottom, #ffffff, #f0c040);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    letter-spacing: 6px;
    margin-bottom: 0px;
    filter: drop-shadow(0 0 15px rgba(240,192,64,0.3));
}

.sub-header {
    font-size: 13px;
    color: #888888;
    text-align: center;
    letter-spacing: 4px;
    text-transform: uppercase;
    margin-bottom: 40px;
    font-weight: 300;
}

/* Animations */
@keyframes slideUp {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes pulseGold {
    0% { box-shadow: 0 0 0 0 rgba(240, 192, 64, 0.4); }
    70% { box-shadow: 0 0 0 20px rgba(240, 192, 64, 0); }
    100% { box-shadow: 0 0 0 0 rgba(240, 192, 64, 0); }
}

.spotlight-avatar {
    animation: pulseGold 2s infinite;
}

/* Progress bar override */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #f0c040, #ffeb3b) !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(45deg, #f0c040, #e6b030) !important;
    color: #000000 !important;
    font-weight: 800 !important;
    border-radius: 8px !important;
    text-transform: uppercase !important;
    letter-spacing: 2px !important;
    padding: 14px 40px !important;
    border: none !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 4px 15px rgba(240, 192, 64, 0.2) !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(240, 192, 64, 0.4) !important;
    background: #ffffff !important;
}

/* Transcript Styling */
.transcript-container {
    padding: 0px 20px;
    margin-top: 40px;
}

.transcript-entry {
    border-left: 2px solid rgba(255, 255, 255, 0.1);
    padding-left: 20px;
    margin-bottom: 24px;
    animation: fadeIn 0.8s ease-out;
}

.transcript-label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 2px;
    font-weight: 800;
    margin-bottom: 4px;
}

.transcript-text {
    font-size: 14px;
    line-height: 1.5;
    color: #bbbbbb;
    font-weight: 300;
}

/* The Spotlight (Active Question) */
.spotlight-card {
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.05), rgba(255, 255, 255, 0.01));
    border: 1px solid rgba(240, 192, 64, 0.3);
    border-radius: 24px;
    padding: 40px;
    text-align: center;
    position: relative;
    box-shadow: 0 30px 60px rgba(0,0,0,0.5);
    animation: slideUp 0.6s cubic-bezier(0.4, 0, 0.2, 1);
    margin-bottom: 40px;
}

.spotlight-shark-name {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 20px;
    letter-spacing: 3px;
    margin-top: 15px;
    margin-bottom: 10px;
}

.spotlight-question {
    font-size: 22px;
    line-height: 1.5;
    color: #ffffff;
    font-weight: 600;
    font-style: italic;
}

.spotlight-avatar {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    border: 3px solid #f0c040;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 40px;
    background: #000;
    box-shadow: 0 0 30px rgba(240,192,64,0.3);
}

/* Verdict Cards */
.verdict-card {
    background: rgba(255, 255, 255, 0.03);
    backdrop-filter: blur(20px);
    border: 2px solid transparent;
    border-radius: 16px;
    padding: 24px;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.verdict-card:hover {
    transform: translateY(-8px);
    background: rgba(255, 255, 255, 0.06);
    border-color: rgba(255, 255, 255, 0.2);
}

.verdict-deal { border-color: #4caf50; box-shadow: 0 10px 40px rgba(76, 175, 80, 0.15); }
.verdict-nodeal { border-color: #f44336; box-shadow: 0 10px 40px rgba(244, 67, 54, 0.15); }

.verdict-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 32px;
    margin-top: 10px;
    margin-bottom: 12px;
    letter-spacing: 2px;
}

/* Main content container */
.main-container {
    max-width: 900px;
    margin: 0 auto;
    padding: 20px;
}

/* Verdict Cards Layout */
.verdict-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    margin-bottom: 30px;
}

@media (max-width: 768px) {
    .verdict-grid {
        grid-template-columns: 1fr;
    }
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
# MAIN PANEL
# ==========================================
st.markdown("<div class='main-container'>", unsafe_allow_html=True)

st.markdown("<div class='main-header'>🦈 SHARK TANK SIMULATOR</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-header'>POWERED BY AI  •  PITCH. DEFEND. SURVIVE.</div>", unsafe_allow_html=True)
st.markdown("<hr style='border: 1px solid #f0c040; opacity: 0.3; margin-top:-15px; margin-bottom:30px;'>", unsafe_allow_html=True)

if st.session_state.game_started:
    # Pitch Summary Card
    p = st.session_state.pitch_data
    summary_html = f"<div style='background: rgba(255,255,255,0.03); backdrop-filter: blur(15px); border: 1px solid rgba(240,192,64,0.3); border-radius: 16px; padding: 24px; margin-bottom: 40px; box-shadow: 0 15px 35px rgba(0,0,0,0.2); animation: fadeIn 1s ease-out;'><div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;'><div style='font-family:\"Bebas Neue\", sans-serif; font-size:28px; color:#f0c040; letter-spacing:2px;'>{p['startup_name']}</div><div style='background:rgba(240,192,64,0.1); border: 1px solid #f0c040; color:#f0c040; padding:4px 14px; border-radius:20px; font-size:11px; font-weight:800; text-transform:uppercase;'>{p['industry']}</div></div><div style='display:flex; flex-wrap:wrap; gap:12px; margin-bottom:20px;'><div style='background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.1); border-radius:12px; padding:8px 16px; font-size:13px; color:#ffffff;'><span style='color:#f0c040; margin-right:6px;'>💰</span> Asking {format_currency(p['funding_ask'])}</div><div style='background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.1); border-radius:12px; padding:8px 16px; font-size:13px; color:#ffffff;'><span style='color:#f0c040; margin-right:6px;'>📊</span> {p['equity_offered']}% Equity</div><div style='background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.1); border-radius:12px; padding:8px 16px; font-size:13px; color:#ffffff;'><span style='color:#f0c040; margin-right:6px;'>📈</span> Valuation: {format_currency(p['valuation'])}</div></div><div style='font-size:15px; color:#cccccc; line-height:1.6; font-style:italic; border-left:3px solid #f0c040; padding-left:15px;'>\"{p['idea']}\"</div></div>"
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

    # Split messages into History and Active
    history_messages = st.session_state.messages[:-1] if st.session_state.messages else []
    active_message = st.session_state.messages[-1] if st.session_state.messages else None
    
    # Active Spotlight Section
    if active_message and active_message['role'] != 'founder' and not st.session_state.show_verdict:
        shark = active_message['role']
        color = SHARK_COLORS[shark]
        emoji = SHARK_EMOJIS[shark]
        name = SHARK_NAMES[shark]
        content = active_message['content']
        
        st.markdown(f"<div class='spotlight-card'><div class='spotlight-avatar' style='border-color: {color}; box-shadow: 0 0 30px {color}44;'>{emoji}</div><div class='spotlight-shark-name' style='color: {color};'>{name}</div><div class='spotlight-question'>\"{content}\"</div></div>", unsafe_allow_html=True)
    elif active_message and active_message['role'] == 'founder' and not st.session_state.show_verdict:
        # If founder just answered, show a "Waiting for next shark" spotlight
        st.markdown(f"<div class='spotlight-card' style='border-color: rgba(255,255,255,0.1);'><div style='font-size: 30px; margin-bottom: 10px;'>⌛</div><div style='font-family: \"Bebas Neue\", sans-serif; font-size: 20px; color: #888;'>SHARKS ARE DISCUSSING...</div></div>", unsafe_allow_html=True)

    # History Transcript (Collapsible)
    if history_messages:
        with st.expander("📜 VIEW CONVERSATION TRANSCRIPT", expanded=False):
            transcript_html = "<div class='transcript-container'>"
            for msg in st.session_state.messages:
                role = msg['role']
                content = msg['content'].replace('\n', '<br>')
                if role == 'founder':
                    label = "YOU — FOUNDER"
                    color = "#4caf50"
                else:
                    label = SHARK_NAMES[role].upper()
                    color = SHARK_COLORS[role]
                
                transcript_html += f"<div class='transcript-entry' style='border-color: {color}44;'><div class='transcript-label' style='color: {color};'>{label}</div><div class='transcript-text'>{content}</div></div>"
            transcript_html += "</div>"
            st.markdown(transcript_html, unsafe_allow_html=True)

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
                checklist_html += f"<div style='margin-bottom:14px; display:flex; gap:12px; align-items:flex-start;'><span style='color:#f0c040; font-size:18px;'>◈</span> <span style='color:#ffffff; font-size:15px; font-weight:300; line-height:1.4;'>{item}</span></div>"
                
        st.markdown(f"<div style='background: linear-gradient(135deg, rgba(13, 26, 13, 0.8), rgba(0, 0, 0, 0.9)); border: 1px solid rgba(76, 175, 80, 0.3); border-radius: 16px; padding: 32px; margin-bottom: 40px; box-shadow: 0 20px 50px rgba(0,0,0,0.5); animation: fadeIn 1.2s ease-out;'><div style='font-family:\"Bebas Neue\", sans-serif; font-size:32px; color:#4caf50; letter-spacing:2px; margin-bottom:24px; border-bottom: 1px solid rgba(76, 175, 80, 0.2); padding-bottom:12px;'>📋 THE INVESTOR PREP CHECKLIST</div><div>{checklist_html}</div></div>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 PITCH AGAIN", use_container_width=True):
                st.session_state.clear()
                st.rerun()
        with col2:
            # Just a placeholder for the second column or removed
            pass

else:
    # Centralized launchpad!
    st.markdown("<div style='font-family:\"Bebas Neue\", sans-serif; font-size:36px; color:#f0c040; text-align:center; letter-spacing:2px; margin-top:20px; margin-bottom:30px;'>🚀 PREPARE YOUR PITCH</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("STARTUP NAME", placeholder="e.g. SnapFit, BuilderAI, CampusEats", key="startup_name")
    with col2:
        industry = st.selectbox("INDUSTRY", options=["SaaS / Software", "Consumer App", "E-commerce", "EdTech", "Fintech", "Biotech / Health", "Hardware", "Food & Beverage", "Other"], key="industry")
    
    idea = st.text_area("YOUR STARTUP PITCH", placeholder="Describe your startup idea in 3-4 sentences. What does it do, who is it for, and what problem does it solve?", height=120, key="idea_input")
    
    col3, col4 = st.columns(2)
    with col3:
        stage = st.radio("CURRENT STAGE", options=["💡 Just an idea", "🔧 MVP built", "🚀 Already launched"], key="stage")
    with col4:
        funding = st.number_input("FUNDING ASK ($)", min_value=10000, max_value=10000000, value=250000, step=10000, format="%d", key="funding_ask")
        st.markdown(f"<p style='color:#f0c040; font-size:12px; margin-top:-10px; margin-bottom:15px'>Asking: {format_currency(funding)}</p>", unsafe_allow_html=True)
        
        equity = st.number_input("EQUITY OFFERED (%)", min_value=1, max_value=49, value=10, step=1, key="equity_offered")
        valuation = calculate_valuation(funding, equity)
        st.markdown(f"<p style='color:#f0c040; font-size:12px; margin-top:-10px; margin-bottom:20px'>Implied Valuation: {format_currency(valuation)}</p>", unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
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

st.markdown("</div>", unsafe_allow_html=True) # End main-container
