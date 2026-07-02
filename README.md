# 🧠 AI Project Estimation & Negotiation System

A Streamlit application that turns a plain-English project description into a
detailed, phase-by-phase execution plan — complete with cost (₹), timeline,
modules, technology stack, and team roles — and then lets the client
**negotiate** cost/time/team/complexity on any phase and instantly see the
recalculated totals along with an AI-generated risk/trade-off summary.

Powered by **Groq's LLaMA 3.3 70B** model for fast, low-latency inference.

---

## ✨ Features

- **Natural-language project intake** — describe your project in a sentence
  or two, no forms to fill out.
- **Automatic project type detection** — a keyword-based classifier reads
  the description and detects whether it's a:
  - 🌐 **Website / Web App** project
  - 🤖 **AI/ML** project
  - 🛠️ **General Software** project (fallback)

  Each type gets its own **phase flow**, so an AI/ML project is broken into
  the right stages (data collection, model training, evaluation, MLOps,
  etc.) instead of being forced into a generic web-dev template.
- **Structured, realistic estimation** — the LLM returns a strict JSON plan
  (phases → what will be done, modules, technology, team, time, cost),
  which is rendered as clean, expandable sections.
- **Interactive negotiation** — adjust any single phase's cost %, time %,
  team size, or complexity, and the app deterministically recalculates that
  phase's cost/time and the project totals (no LLM math involved, so the
  numbers are always consistent).
- **AI-generated trade-off analysis** — after a negotiation change, Groq
  produces 3–5 bullet points explaining the practical risks of that
  specific change, so the client can make an informed decision.
- **Session persistence** — the plan, negotiation history, and trade-off
  notes are kept in `st.session_state`, so switching sliders or expanding
  sections doesn't wipe out your results.

---

## 🗂️ Project Type → Phase Flow

| Project Type | Phases |
|---|---|
| **Website** | Requirement Analysis → UI/UX Design → Frontend Development → Backend Development → Integration → Testing & Deployment |
| **AI/ML** | Requirement Analysis & Feasibility Study → Data Collection & Data Engineering → Data Preprocessing & Exploratory Analysis → Model Selection & Architecture Design → Model Development & Training → Model Evaluation & Tuning → Deployment, MLOps & Integration → Testing & Monitoring |
| **General Software** | Requirement Analysis → System Design → Development → Integration → Testing & Deployment |

The classifier scores the project description against two curated keyword
banks (AI/ML terms like `machine learning`, `rag`, `chatbot`, `tensorflow`,
`model training`; and website terms like `e-commerce`, `cms`, `dashboard`,
`booking system`) using **whole-word regex matching** (so `ai` won't
accidentally match inside words like *training* or *email*). Whichever bank
scores higher determines the phase flow used in the LLM prompt; a project
that matches neither bank falls back to the general flow.

---

## 🏗️ Tech Stack

| Layer | Technology |
|---|---|
| UI | [Streamlit](https://streamlit.io/) |
| LLM Inference | [Groq API](https://console.groq.com/) — `llama-3.3-70b-versatile` |
| HTTP Client | `requests` |
| Config | `python-dotenv` |
| Language | Python 3.9+ |

---

## 📁 Project Structure

```
.
├── app.py              # Main Streamlit application
├── requirements.txt     # Python dependencies
├── .env.example          # Template for environment variables
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your API key

Get a free Groq API key from [console.groq.com/keys](https://console.groq.com/keys),
then copy the example env file and fill it in:

```bash
cp .env.example .env
```

Edit `.env`:

```
GROQ_API_KEY=your_api_key_here
```

### 5. Run the app

```bash
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`.

---

## 🖱️ Usage

1. Enter a description of your project (e.g. *"I want to build an AI-based
   RAG-powered chatbot for my website"* or *"restaurant management system
   with billing, inventory, and table booking"*).
2. Click **🚀 Generate Initial Estimation**.
3. Review the detected project type and the generated phase-by-phase plan
   (cost, time, modules, technology, team).
4. Use the **🤝 Negotiation** section to select a phase and adjust:
   - Cost change (%)
   - Time change (%)
   - Team size change
   - Complexity change
5. Click **Apply Negotiation** to see updated numbers and an AI-generated
   trade-off/risk summary for that specific change.

---

## ⚙️ How the Negotiation Math Works

Negotiation adjustments are **deterministic**, not LLM-generated, so the
numbers are always internally consistent:

```
new_cost = old_cost × (1 + cost_change_pct / 100)
new_time = old_time × (1 + time_change_pct / 100)

# then, if provided:
new_cost *= (1 + 0.08 × team_size_change)       # ±8% cost per team member
new_time *= (1 - 0.05 × team_size_change)       # ±5% time per team member

new_cost *= (1 + 0.12 × complexity_change)      # ±12% cost per complexity level
new_time *= (1 + 0.10 × complexity_change)      # ±10% time per complexity level
```

Only the *explanation* of the trade-offs (the risk bullet points) is
generated by the LLM — the cost/time math itself never touches the model.

---

## 🔑 Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | ✅ Yes | Your Groq API key, used to call the LLaMA 3.3 70B model |

---

## 🧩 Possible Future Improvements

- Manual override dropdown to correct the auto-detected project type
- Support for additional project categories (mobile apps, IoT, blockchain)
- Export the final plan as a PDF/Word proposal document
- Multi-phase negotiation (adjust several phases at once)
- Persist plans to a database for multi-session/multi-client tracking

---

