import streamlit as st
import requests
import json
import os
import re
from dotenv import load_dotenv

# ------------------ Load Environment Variables ------------------
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

# ------------------ Page Config ------------------
st.set_page_config(
    page_title="AI Project Estimator & Negotiation",
    layout="centered"
)

st.title("🧠 AI Project Estimation & Negotiation System")
st.caption("Powered by Groq (LLaMA 3.3 70B)")
st.markdown("---")

# ------------------ API Key Check ------------------
if not GROQ_API_KEY:
    st.error(
        "⚠️ GROQ_API_KEY not found. Create a `.env` file in the project root with:\n\n"
        "GROQ_API_KEY=your_api_key_here\n\n"
        "Get a free key at https://console.groq.com/keys"
    )
    st.stop()

# ------------------ Helper: Call Groq API ------------------
def call_groq(prompt: str, temperature: float = 0.4) -> str:
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": 4096
    }
    response = requests.post(GROQ_URL, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def extract_json(text: str) -> dict:
    """Strip code fences / stray text and parse the first valid JSON object."""
    cleaned = re.sub(r"```json|```", "", text).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("No JSON object found in model response.")
    return json.loads(cleaned[start:end + 1])


# ------------------ Project Type Detection ------------------
# Keyword banks used to classify the project description.
AI_ML_KEYWORDS = [
    "ai", "a.i.", "artificial intelligence", "ml", "machine learning",
    "deep learning", "neural network", "neural net", "cnn", "rnn", "lstm",
    "transformer", "llm", "large language model", "generative ai", "genai",
    "nlp", "natural language processing", "computer vision", "cv model",
    "image recognition", "object detection", "image classification",
    "speech recognition", "speech to text", "text to speech",
    "recommendation system", "recommender system", "chatbot", "predictive model",
    "prediction model", "forecasting model", "classification model",
    "regression model", "clustering", "reinforcement learning",
    "data science", "data pipeline", "dataset", "training data", "model training",
    "fine-tuning", "fine tuning", "model deployment", "mlops",
    "tensorflow", "pytorch", "scikit-learn", "sklearn", "keras", "huggingface",
    "hugging face", "gpt", "bert", "opencv", "yolo", "rag", "vector database",
    "embeddings", "anomaly detection", "sentiment analysis", "generative model",
    "gan", "diffusion model", "ai agent", "agentic", "rag pipeline"
]

WEBSITE_KEYWORDS = [
    "website", "web app", "web application", "e-commerce", "ecommerce",
    "online store", "shopping cart", "booking system", "reservation system",
    "management system", "cms", "content management", "portal", "dashboard",
    "landing page", "blog", "admin panel", "web portal", "crm", "erp",
    "billing system", "inventory system", "hr system", "hrms", "lms",
    "learning management", "hotel management", "hospital management",
    "restaurant management", "school management", "college management",
    "web based", "web-based", "responsive website", "html", "css",
    "react website", "wordpress", "shopify", "saas platform", "saas"
]


def _count_keyword_hits(text: str, keywords: list) -> int:
    """Count whole-word/phrase matches only (avoids 'ai' matching inside 'training', 'email', etc.)."""
    hits = 0
    for kw in keywords:
        pattern = r"\b" + re.escape(kw) + r"\b"
        if re.search(pattern, text):
            hits += 1
    return hits


def classify_project_type(description: str) -> str:
    """Return 'AI/ML', 'Website', or 'General Software' based on keyword matches."""
    text = description.lower()

    ai_score = _count_keyword_hits(text, AI_ML_KEYWORDS)
    web_score = _count_keyword_hits(text, WEBSITE_KEYWORDS)

    if ai_score == 0 and web_score == 0:
        return "General Software"
    if ai_score >= web_score and ai_score > 0:
        # AI/ML takes priority on ties (e.g. "AI powered website chatbot"
        # is fundamentally an AI/ML build, not a plain website)
        return "AI/ML"
    return "Website"


# Phase templates per project type — these define the module flow shown to the LLM.
PHASE_FLOWS = {
    "Website": [
        "Requirement Analysis",
        "UI/UX Design",
        "Frontend Development",
        "Backend Development",
        "Integration",
        "Testing & Deployment",
    ],
    "AI/ML": [
        "Requirement Analysis & Feasibility Study",
        "Data Collection & Data Engineering",
        "Data Preprocessing & Exploratory Analysis",
        "Model Selection & Architecture Design",
        "Model Development & Training",
        "Model Evaluation & Tuning",
        "Deployment, MLOps & Integration",
        "Testing & Monitoring",
    ],
    "General Software": [
        "Requirement Analysis",
        "System Design",
        "Development",
        "Integration",
        "Testing & Deployment",
    ],
}

ROLE_HINT = {
    "Website": "You are a Senior Software Architect and Project Manager working for an IT services company.",
    "AI/ML": "You are a Senior AI/ML Engineer and Technical Project Manager working for an AI solutions company.",
    "General Software": "You are a Senior Software Architect and Project Manager working for an IT services company.",
}


# ------------------ Session Storage ------------------
if "plan_data" not in st.session_state:
    st.session_state.plan_data = None
if "negotiation_note" not in st.session_state:
    st.session_state.negotiation_note = ""
if "change_summary" not in st.session_state:
    st.session_state.change_summary = None
if "project_type" not in st.session_state:
    st.session_state.project_type = None

# ------------------ Project Input ------------------
project_description = st.text_area(
    "📌 Describe your project",
    placeholder="Example: I want to build a restaurant management system with billing, inventory, table booking, and staff management"
)

# ------------------ Generate Initial Estimation ------------------
if st.button("🚀 Generate Initial Estimation"):

    if not project_description.strip():
        st.warning("Please describe your project.")
    else:
        with st.spinner("Detecting project type and generating professional estimation..."):

            project_type = classify_project_type(project_description)
            st.session_state.project_type = project_type

            phases_list = PHASE_FLOWS[project_type]
            phases_list_str = ", ".join(phases_list)
            role_hint = ROLE_HINT[project_type]

            prompt = f"""
{role_hint}

The client wants to build the following system:
"{project_description}"

This has been identified as a **{project_type}** project.

Create a DETAILED, REALISTIC, COMPANY-LEVEL execution plan broken into these phases,
which are specifically appropriate for a {project_type} project:
{phases_list_str}

Respond with ONLY valid JSON (no markdown, no code fences, no explanation) in EXACTLY this schema:

{{
  "phases": [
    {{
      "name": "{phases_list[0]}",
      "what_will_be_done": ["point 1", "point 2"],
      "modules": ["module 1", "module 2"],
      "technology": ["tool 1", "tool 2"],
      "team": ["role 1", "role 2"],
      "time_days": 5,
      "cost_inr": 40000
    }}
  ],
  "total_time_days": 45,
  "total_cost_inr": 650000
}}

Rules:
- Include all {len(phases_list)} phases listed above, in the exact order given: {phases_list_str}.
- Be specific and realistic for a {project_type} project — assume production-ready quality for a real business client.
- If this is an AI/ML project, make sure "modules" reflect ML-specific work (e.g. dataset sourcing, labeling, feature engineering, model architecture, training experiments, evaluation metrics, model versioning, API/inference serving, monitoring/drift detection) and "technology" reflects real ML tools (e.g. Python, Pandas, TensorFlow/PyTorch, scikit-learn, MLflow, Docker, cloud GPU/TPU, vector databases, FastAPI for serving, etc.) as appropriate to the project.
- If this is a Website project, keep modules/technology focused on standard web stacks (frontend, backend, database, hosting, APIs) as appropriate to the project.
- cost_inr and time_days must be integers.
- total_time_days and total_cost_inr must equal the sum of all phases.
- Output ONLY the JSON object. Nothing else.
"""
            try:
                raw = call_groq(prompt)
                st.session_state.plan_data = extract_json(raw)
                st.session_state.negotiation_note = ""
                st.session_state.change_summary = None

            except requests.exceptions.ConnectionError:
                st.error("⚠️ Could not connect to Groq. Check your internet connection.")
            except requests.exceptions.Timeout:
                st.error("⚠️ Request timed out. Please try again.")
            except requests.exceptions.HTTPError as e:
                st.error(f"⚠️ Groq API error: {e.response.status_code} — {e.response.text}")
            except (ValueError, json.JSONDecodeError):
                st.error("⚠️ Model returned an unexpected format. Please try generating again.")
            except Exception as e:
                st.error(f"⚠️ Unexpected error: {e}")

# ------------------ Display Plan ------------------
plan = st.session_state.plan_data

if plan:
    if st.session_state.project_type:
        st.info(f"🔍 Detected project type: **{st.session_state.project_type}**")

    st.markdown(f"**Total Project Cost:** ₹{plan['total_cost_inr']:,} (approximately)")
    st.markdown(f"**Total Time:** {plan['total_time_days']} days (approximately)")
    st.success("Estimation available — you can now negotiate without losing the results.")

    st.markdown("### 📄 Project Plan")
    for phase in plan["phases"]:
        with st.expander(f"{phase['name']} — ₹{phase['cost_inr']:,} · {phase['time_days']} days"):
            st.markdown("**What will be done:**")
            for item in phase["what_will_be_done"]:
                st.markdown(f"- {item}")
            st.markdown("**Modules:**")
            for item in phase["modules"]:
                st.markdown(f"- {item}")
            st.markdown("**Technology:**")
            for item in phase["technology"]:
                st.markdown(f"- {item}")
            st.markdown("**Team:**")
            for item in phase["team"]:
                st.markdown(f"- {item}")

    st.markdown("---")

    # ------------------ Negotiation Section ------------------
    st.markdown("## 🤝 Negotiation (adjust selected phase)")

    phase_names = [p["name"] for p in plan["phases"]]
    selected_phase_name = st.selectbox("Select phase to negotiate", phase_names)

    cost_change_pct = st.slider("Cost Change (%)", -100, 100, 0)
    time_change_pct = st.slider("Time Change (%)", -100, 100, 0)
    team_size_change = st.number_input(
        "Team size change (positive adds members)", value=0, step=1
    )
    complexity_change = st.number_input(
        "Complexity change (positive increases complexity)", value=0, step=1
    )

    if st.button("Apply Negotiation"):

        selected_phase = next(p for p in plan["phases"] if p["name"] == selected_phase_name)

        old_cost = selected_phase["cost_inr"]
        old_time = selected_phase["time_days"]

        new_cost = round(old_cost * (1 + cost_change_pct / 100))
        new_time = max(1, round(old_time * (1 + time_change_pct / 100)))

        # Team size change: roughly ±8% cost impact per member, ±5% time impact
        if team_size_change != 0:
            new_cost = round(new_cost * (1 + 0.08 * team_size_change))
            new_time = max(1, round(new_time * (1 - 0.05 * team_size_change)))

        # Complexity change: roughly ±12% cost impact, ±10% time impact per level
        if complexity_change != 0:
            new_cost = round(new_cost * (1 + 0.12 * complexity_change))
            new_time = max(1, round(new_time * (1 + 0.10 * complexity_change)))

        selected_phase["cost_inr"] = new_cost
        selected_phase["time_days"] = new_time

        # Recalculate totals from all phases
        plan["total_cost_inr"] = sum(p["cost_inr"] for p in plan["phases"])
        plan["total_time_days"] = sum(p["time_days"] for p in plan["phases"])
        st.session_state.plan_data = plan

        # Store computed change summary (deterministic — not LLM generated)
        st.session_state.change_summary = {
            "phase": selected_phase_name,
            "old_cost": old_cost,
            "new_cost": new_cost,
            "old_time": old_time,
            "new_time": new_time,
            "total_cost": plan["total_cost_inr"],
            "total_time": plan["total_time_days"],
        }

        # Ask Groq ONLY for the risk bullet points — no confirmation text needed
        with st.spinner("Analyzing trade-offs..."):
            negotiation_prompt = f"""
You are a Senior IT Consultant. A client adjusted the "{selected_phase_name}" phase of a
{st.session_state.project_type or "software"} project plan:
- Cost change: {cost_change_pct}%  (₹{old_cost:,} → ₹{new_cost:,})
- Time change: {time_change_pct}%  (was {old_time} days → now {new_time} days)
- Team size change: {team_size_change}
- Complexity change: {complexity_change}

List 3-5 concise bullet points explaining the practical trade-offs and risks of this specific change,
so the client is aware before committing. Be direct and professional.
Output ONLY the bullet points, each starting with "- ". No headings, no intro sentence.
"""
            try:
                st.session_state.negotiation_note = call_groq(negotiation_prompt, temperature=0.3)
            except Exception:
                st.session_state.negotiation_note = ""

        st.rerun()

    if st.session_state.get("change_summary"):
        cs = st.session_state.change_summary

        cost_delta = cs["new_cost"] - cs["old_cost"]
        time_delta = cs["new_time"] - cs["old_time"]
        cost_delta_str = f"+₹{cost_delta:,}" if cost_delta >= 0 else f"-₹{abs(cost_delta):,}"
        time_delta_str = f"+{time_delta} days" if time_delta >= 0 else f"{time_delta} days"

        st.success(
            f"✅ **{cs['phase']}** updated — "
            f"Cost: ₹{cs['old_cost']:,} → ₹{cs['new_cost']:,} ({cost_delta_str}) | "
            f"Time: {cs['old_time']} → {cs['new_time']} days ({time_delta_str})\n\n"
            f"**New Project Total:** ₹{cs['total_cost']:,} · {cs['total_time']} days"
        )

    if st.session_state.negotiation_note:
        st.markdown("### ⚠️ Trade-offs & Risks (for your reference)")
        st.markdown(st.session_state.negotiation_note)