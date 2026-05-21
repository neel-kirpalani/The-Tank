# 🦈 Shark Tank Simulator AI

An immersive, AI-powered simulation that puts you in the hot seat of the famous TV show **Shark Tank**. Prepare your pitch, stand under the spotlight, defend your valuation, and face interrogation from the ultimate panel of self-made billionaire investors: **Kevin O'Leary**, **Barbara Corcoran**, and **Mark Cuban**.

Powered by **Cohere's state-of-the-art Command R+ model**, each Shark has been meticulously modeled to capture their real-life personality, investment criteria, speaking style, and negotiating tactics.

---

## ✨ Features

* **🎥 Cinematic "Spotlight" Interface**: A unique, high-stakes TV-show environment that moves away from traditional chat bubbles to keep the focus entirely on the active Shark's challenge.
* **📝 Centralized Launchpad Dashboard**: A beautifully aligned configuration screen to prepare your pitch, startup stage, industry, and funding ask with automatic implied valuation calculations.
* **🧠 Custom AI Shark Personalities**:
  * **💰 Kevin O'Leary (Mr. Wonderful)**: Obsessed with margins, cash flow, scaling, and royalty deals. Shows absolutely no mercy.
  * **🌟 Barbara Corcoran**: Driven by your personal story, grit, gut feelings, and branding potential.
  * **🚀 Mark Cuban**: Focused on intellectual property, core technology uniqueness, and massive scalability.
* **📜 Interactive Transcript Timeline**: An elegant, collapsible historical transcript that acts as a real-time record of your pitch.
* **📊 Dual-phase Evaluation**: Once you survive 6 rounds of intense questioning, the Sharks retreat, deliberate, and return with detailed verdicts (individual scoring, reasons, terms, or a brutal "I'm out").
* **📋 Investor Prep Checklist**: Receives dynamic feedback from the Sharks to generate a personalized checklist to prepare you before pitching to real investors.

---

## 🛠️ Tech Stack

* **Language**: Python 3.11+
* **Framework**: Streamlit (with custom HTML/CSS injections)
* **AI Model**: Cohere API ClientV2 (`command-r-plus-08-2024`)
* **Styling**: Vanilla CSS with glassmorphic tokens, deep radial studio dark-mode gradients, and hardware-accelerated animations.

---

## 🚀 Manual Installation & Run Guide

Follow these steps to set up and run the simulator on your local machine:

### Prerequisites
Make sure you have **Python 3.11+** installed on your system.

### 1. Clone the Repository
```bash
git clone https://github.com/neel-kirpalani/The-Tank.git
cd The-Tank
```

### 2. Set Up a Virtual Environment (Recommended)
Creating an isolated environment ensures there are no package conflicts:
```bash
# Create the environment
python -m venv .venv

# Activate on macOS/Linux:
source .venv/bin/activate

# Activate on Windows (CMD):
.venv\Scripts\activate.bat

# Activate on Windows (PowerShell):
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
Install all required libraries specified in the `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 4. Configure Your API Secrets
The app utilizes Streamlit's built-in secrets manager to securely hold your Cohere API key. 

1. Create a directory named `.streamlit` at the root of the project.
2. Inside `.streamlit`, create a file named `secrets.toml`.
3. Add your Cohere API key to the file like this:
```toml
COHERE_API_KEY = "your-actual-cohere-api-key-here"
```
> ⚠️ **Security Note**: The local `.streamlit/secrets.toml` file is already listed in the `.gitignore` to prevent you from accidentally committing your private API key to public repositories.

### 5. Run the Application
Start the Streamlit development server manually:
```bash
streamlit run app.py
```
After running this command, your browser should automatically open the app at `http://localhost:8501`.

---

## 📂 Project Architecture

```directory
sharktank-sim/
├── .streamlit/
│   └── secrets.toml          # Secure local API key storage (git-ignored)
├── agents.py                 # Cohere ClientV2 integrations and chat streaming logic
├── app.py                    # Streamlit UI, cinematic CSS, and game state loops
├── prompts.py                # System instructions and evaluation criteria for Sharks
├── requirements.txt          # Python packages (streamlit, cohere)
├── utils.py                  # Currency formatters and investment calculators
└── README.md                 # Project documentation
```

---

## 🧠 What I Learned (The Tech Behind the Magic)

I built this project to dive deep into Generative AI and web development. If you're looking at this code to learn, here are the core concepts I used that make this app work:

### 1. Large Language Models (LLMs) & the Cohere API
Instead of writing a giant tree of "if-then" statements for every possible user answer, this app uses a **Large Language Model (LLM)**. Specifically, it uses Cohere's `command-r-plus-08-2024`. By sending the user's pitch and the Shark's persona via an API call, the LLM reads the context and generates a brand new, intelligent response on the fly. 

### 2. Prompt Engineering & Context Injection
The secret to making the Sharks sound real isn't magic—it's **Prompt Engineering**. In `prompts.py`, I wrote detailed instructions telling the AI *who* it is acting as (e.g., "You are Kevin O'Leary. You care about royalties."). I also use **Context Injection**—taking variables from the user's input (like their funding ask or equity) and dynamically inserting them into the prompt before sending it to the AI. This is how the Sharks know exactly what numbers you pitched!

### 3. State Management in Streamlit
Streamlit usually re-runs the entire python script from top to bottom every time a user clicks a button. To keep the app from forgetting the conversation, I used `st.session_state`. This is a dictionary that survives these re-runs. I use it to remember:
* `game_started`: Are we on the launchpad or in the spotlight?
* `current_round`: Whose turn is it to speak?
* `messages`: The entire transcript of the conversation so far, which gets sent to the AI every turn so it remembers what was just said.

### 4. Custom UI & HTML/CSS Injection
Streamlit is great for building fast apps, but it looks very... standard. To create the cinematic "Spotlight" effect, I used `st.markdown(..., unsafe_allow_html=True)`. This allowed me to inject my own custom CSS (like glassmorphism, animations, and radial gradients) to completely override the default Streamlit look. *Fun fact: One of my biggest bugs was splitting an HTML `<div>` tag across multiple markdown calls, which caused the UI to break. Always keep your HTML blocks together!*

### 5. Swapping APIs (How to use OpenAI, OpenRouter, or Anthropic instead)
I chose Cohere for this project, but the code is modular! If you want to replicate this project using a different LLM provider (like OpenRouter for Llama 3, or OpenAI for GPT-4), all you have to do is change **one file**: `agents.py`.
* First, `pip install` the SDK for your new provider (e.g. `pip install openai`).
* Inside `agents.py`, replace the Cohere client initialization with your new client.
* Update the `call_shark()` function to use your new provider's chat completions method. Since most modern LLM APIs (like OpenRouter) use the exact same input format (`[{"role": "user", "content": "..."}]`), your prompt engineering and UI code won't need to change at all!

---

## 🤝 Contributing & Hosting

* **Deploying to Cloud**: You can easily host this app on [Streamlit Community Cloud](https://share.streamlit.io/). Just import your GitHub repository and remember to add your `COHERE_API_KEY` to the **Secrets** section in the app settings dashboard!
* **Adjusting Rounds**: The simulator is configured for a standard 6-round pitch structure. You can customize the turn sequence and Shark count in `app.py`.
