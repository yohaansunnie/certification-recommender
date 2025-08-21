# CertifyMe — AI-flavored Certification Recommender (Streamlit)
# -------------------------------------------------------------
# What it does
# - Asks a short series of questions (role, experience, stack, past certs, learning curve, goals)
# - Ranks certifications from a curated knowledge base
# - Proposes the top 3 recommendations with personalized reasoning
# - Professional UI with light/dark toggle and subtle styling
# - Exports a mini roadmap via Download button
#
# Run
#   pip install streamlit pandas
#   streamlit run app.py

import textwrap
from typing import List, Dict, Any
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="CertifyMe — Certification Recommender",
    page_icon="🎓",
    layout="centered",
)

# ----------------------
# Theming & Styling
# ----------------------
LIGHT_BG = "linear-gradient(135deg,#f7fafc 0%,#edf2f7 100%)"
DARK_BG = "linear-gradient(135deg,#0f172a 0%,#111827 100%)"

CUSTOM_CSS = f"""
<style>
  .app-bg {{
    background: {LIGHT_BG};
    min-height: 100vh;
    padding-bottom: 4rem;
  }}
  .dark .app-bg {{
    background: {DARK_BG};
  }}
  .card {{
    background: rgba(255,255,255,0.75);
    backdrop-filter: blur(8px);
    border-radius: 18px;
    padding: 20px 18px;
    border: 1px solid rgba(0,0,0,0.06);
  }}
  .dark .card {{
    background: rgba(17,24,39,0.65);
    border-color: rgba(255,255,255,0.08);
  }}
  .muted {{ color: #6b7280; font-size: 0.9rem; }}
  .dark .muted {{ color: #9ca3af; }}
  .kpi {{
    display: inline-block; padding: 8px 12px; border-radius: 9999px;
    border: 1px dashed rgba(0,0,0,.15); font-size: 0.85rem;
  }}
  .dark .kpi {{ border-color: rgba(255,255,255,.2); }}
  h1, h2, h3, h4 {{ margin-top: .2rem; margin-bottom: .6rem; }}
</style>
"""

if "theme" not in st.session_state:
    st.session_state.theme = "Light"

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Toggle: Light / Dark
with st.container():
    cols = st.columns([1,1,1])
    with cols[2]:
        st.session_state.theme = st.radio(
            "Theme", ["Light", "Dark"], horizontal=True, label_visibility="collapsed"
        )

# Root wrapper for background
wrapper_cls = "app-bg" + (" dark" if st.session_state.theme == "Dark" else "")
st.markdown(f"<div class='{wrapper_cls}'>", unsafe_allow_html=True)

# ----------------------
# Certification Knowledge Base (starter, extend as needed)
# ----------------------
# Fields: name, provider, role, stack, level (Associate/Professional/Specialty/Core), difficulty, est_prep_weeks, keywords
CERTS: List[Dict[str, Any]] = [
    # AWS
    {"name": "AWS Certified Cloud Practitioner", "provider": "AWS", "role": "Cloud", "stack": "AWS", "level": "Foundational", "difficulty": "Easy", "est_prep_weeks": 2, "keywords": ["fundamentals"]},
    {"name": "AWS Solutions Architect – Associate", "provider": "AWS", "role": "Cloud Architect", "stack": "AWS", "level": "Associate", "difficulty": "Medium", "est_prep_weeks": 6, "keywords": ["architecture"]},
    {"name": "AWS SysOps Administrator – Associate", "provider": "AWS", "role": "Cloud", "stack": "AWS", "level": "Associate", "difficulty": "Medium", "est_prep_weeks": 6, "keywords": ["operations"]},
    {"name": "AWS Developer – Associate", "provider": "AWS", "role": "Cloud", "stack": "AWS", "level": "Associate", "difficulty": "Medium", "est_prep_weeks": 6, "keywords": ["dev"]},
    {"name": "AWS Certified Data Analytics – Specialty", "provider": "AWS", "role": "Data Engineer", "stack": "AWS", "level": "Specialty", "difficulty": "Hard", "est_prep_weeks": 10, "keywords": ["data","analytics"]},
    {"name": "AWS Certified Machine Learning – Specialty", "provider": "AWS", "role": "ML", "stack": "AWS", "level": "Specialty", "difficulty": "Hard", "est_prep_weeks": 10, "keywords": ["ml"]},

    # Azure
    {"name": "Microsoft Azure Fundamentals (AZ-900)", "provider": "Azure", "role": "Cloud", "stack": "Azure", "level": "Fundamentals", "difficulty": "Easy", "est_prep_weeks": 2, "keywords": ["fundamentals"]},
    {"name": "Microsoft Azure Data Fundamentals (DP-900)", "provider": "Azure", "role": "Data", "stack": "Azure", "level": "Fundamentals", "difficulty": "Easy", "est_prep_weeks": 2, "keywords": ["data","fundamentals"]},
    {"name": "Microsoft Azure Data Engineer (DP-203)", "provider": "Azure", "role": "Data Engineer", "stack": "Azure", "level": "Associate", "difficulty": "Medium", "est_prep_weeks": 8, "keywords": ["data","engineering"]},
    {"name": "Microsoft Azure Solutions Architect (AZ-305)", "provider": "Azure", "role": "Cloud Architect", "stack": "Azure", "level": "Expert", "difficulty": "Hard", "est_prep_weeks": 10, "keywords": ["architecture"]},
    {"name": "Microsoft Azure AI Engineer (AI-102)", "provider": "Azure", "role": "ML", "stack": "Azure", "level": "Associate", "difficulty": "Medium", "est_prep_weeks": 8, "keywords": ["ai","ml"]},

    # GCP
    {"name": "Associate Cloud Engineer (ACE)", "provider": "GCP", "role": "Cloud", "stack": "GCP", "level": "Associate", "difficulty": "Medium", "est_prep_weeks": 6, "keywords": ["cloud"]},
    {"name": "Professional Data Engineer", "provider": "GCP", "role": "Data Engineer", "stack": "GCP", "level": "Professional", "difficulty": "Hard", "est_prep_weeks": 10, "keywords": ["data","engineering"]},

    # Databricks
    {"name": "Databricks Certified Data Engineer Associate", "provider": "Databricks", "role": "Data Engineer", "stack": "Databricks", "level": "Associate", "difficulty": "Easy", "est_prep_weeks": 3, "keywords": ["spark","delta","etl"]},
    {"name": "Databricks Certified Data Engineer Professional", "provider": "Databricks", "role": "Data Engineer", "stack": "Databricks", "level": "Professional", "difficulty": "Hard", "est_prep_weeks": 8, "keywords": ["spark","delta","streaming"]},

    # Snowflake
    {"name": "SnowPro Core", "provider": "Snowflake", "role": "Data Engineer", "stack": "Snowflake", "level": "Core", "difficulty": "Medium", "est_prep_weeks": 5, "keywords": ["snowflake","sql","warehousing"]},
    {"name": "SnowPro Advanced: Data Engineer", "provider": "Snowflake", "role": "Data Engineer", "stack": "Snowflake", "level": "Advanced", "difficulty": "Hard", "est_prep_weeks": 8, "keywords": ["snowflake","engineering"]},

    # Kafka / Streaming (vendor)
    {"name": "Confluent Certified Developer for Apache Kafka", "provider": "Confluent", "role": "Data Engineer", "stack": "Kafka", "level": "Professional", "difficulty": "Hard", "est_prep_weeks": 8, "keywords": ["kafka","streaming"]},
]

DIFFICULTY_ORDER = {"Easy": 1, "Medium": 2, "Hard": 3}

# ----------------------
# Scoring logic
# ----------------------

def preference_curve_to_difficulty(pref: str) -> List[str]:
    if pref == "Quick win (easy)":
        return ["Easy", "Medium", "Hard"]
    if pref == "Solid foundation (medium)":
        return ["Medium", "Easy", "Hard"]
    return ["Hard", "Medium", "Easy"]  # Deep dive


def compute_score(ans: Dict[str, Any], cert: Dict[str, Any]) -> float:
    score = 0.0

    # Role alignment
    wanted_role = ans.get("role_focus")
    if wanted_role:
        if wanted_role == "Data Engineer" and cert["role"] in ["Data Engineer", "Data"]:
            score += 3
        elif wanted_role == "ML Engineer" and cert["role"] in ["ML", "Data Engineer"]:
            score += 2.5
        elif wanted_role == "Cloud Architect" and "Architect" in cert["role"]:
            score += 3
        elif wanted_role == "Cloud Engineer" and cert["role"] in ["Cloud", "Cloud Architect"]:
            score += 2.5

    # Stack alignment
    stack = ans.get("stack")
    if stack == "Hybrid":
        # small bonus for any major cloud or core data platforms
        if cert["provider"] in ["AWS", "Azure", "GCP", "Databricks", "Snowflake"]:
            score += 1.5
    else:
        if cert["stack"] == stack:
            score += 3

    # Past cert penalty (avoid duplicates)
    if cert["name"] in ans.get("past_certs", []):
        score -= 10

    # Progression boost: if they have an Associate, nudge to Professional/Specialty in same stack
    past = ans.get("past_certs", [])
    if any(x for x in past if "Associate" in x and cert["level"] in ["Professional", "Specialty", "Expert", "Advanced"] and cert["stack"] == stack):
        score += 2.5

    # Experience alignment
    exp = ans.get("experience")
    if exp == "Beginner" and cert["difficulty"] == "Easy":
        score += 2
    elif exp == "Intermediate" and cert["difficulty"] in ["Medium", "Easy"]:
        score += 2
    elif exp == "Advanced" and cert["difficulty"] in ["Hard", "Medium"]:
        score += 2

    # Learning curve preference alignment
    pref_curve = preference_curve_to_difficulty(ans.get("learning_curve", "Solid foundation (medium)"))
    # higher score for preferred difficulty appearing earlier in list
    rank = 3 - pref_curve.index(cert["difficulty"])  # 3,2,1
    score += rank

    # Goal nudge
    goal = ans.get("goal")
    if goal == "Internal project needs":
        # prioritize same-stack, medium difficulty, faster wins
        if cert["stack"] == stack:
            score += 1.5
        if cert["difficulty"] == "Medium":
            score += 1
    elif goal == "Job switch":
        # prefer recognized professional/specialty tiers
        if cert["level"] in ["Professional", "Specialty", "Expert", "Advanced"]:
            score += 1.8
    elif goal == "Career growth":
        # steady progression
        if cert["level"] in ["Associate", "Professional"]:
            score += 1.2

    return score


# ----------------------
# UI — Inputs
# ----------------------
with st.container():
    st.markdown("""
    <div class='card'>
      <h1>🎓 CertifyMe</h1>
      <div class='muted'>Let’s map your next certification in data engineering & cloud.</div>
    </div>
    """, unsafe_allow_html=True)

with st.container():
    with st.form("qform", clear_on_submit=False):
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        name = st.text_input("Your name", key="name")
        role_focus = st.selectbox(
            "Primary role focus",
            ["Data Engineer", "ML Engineer", "Cloud Engineer", "Cloud Architect", "Other"],
            index=0,
        )
        experience = st.selectbox("Hands-on experience", ["Beginner", "Intermediate", "Advanced"], index=1)
        stack = st.selectbox("Current main stack", ["Azure", "AWS", "GCP", "Databricks", "Snowflake", "Hybrid"], index=0)
        past_certs = st.multiselect(
            "Past certifications (if any)",
            sorted([c["name"] for c in CERTS])
        )
        learning_curve = st.selectbox(
            "Preferred learning curve",
            ["Quick win (easy)", "Solid foundation (medium)", "Deep dive (hard)"],
            index=1,
        )
        goal = st.selectbox(
            "Your goal",
            ["Career growth", "Job switch", "Internal project needs", "Curiosity"],
            index=0,
        )
        interests = st.multiselect(
            "Tech interests (optional)",
            ["Streaming", "Batch ETL", "SQL Warehousing", "Cloud Architecture", "MLOps", "GenAI"],
        )

        submitted = st.form_submit_button("Get my recommendations 🚀")
        st.markdown("</div>", unsafe_allow_html=True)

# ----------------------
# Recommendations
# ----------------------
if 'recs' not in st.session_state:
    st.session_state.recs = []

if submitted:
    answers = {
        "name": name,
        "role_focus": role_focus,
        "experience": experience,
        "stack": stack,
        "past_certs": past_certs,
        "learning_curve": learning_curve,
        "goal": goal,
        "interests": interests,
    }

    # score and rank
    scored = []
    for c in CERTS:
        s = compute_score(answers, c)
        # Add soft preference for interests
        if interests:
            if "Streaming" in interests and ("kafka" in c["keywords"] or "stream" in " ".join(c["keywords"])):
                s += 1.2
            if "SQL Warehousing" in interests and ("sql" in c["keywords"] or "warehousing" in c["keywords"]):
                s += 1.0
            if "Batch ETL" in interests and ("etl" in c["keywords"] or "data" in c["keywords"]):
                s += 0.8
            if "Cloud Architecture" in interests and ("architecture" in c["keywords"]):
                s += 1.0
            if "MLOps" in interests and ("ml" in c["keywords"] or "ai" in c["keywords"]):
                s += 0.8
        scored.append((s, c))

    scored.sort(key=lambda x: x[0], reverse=True)

    # filter out any past certifications
    ranked = [c for s, c in scored if c["name"] not in past_certs]

    st.session_state.recs = ranked[:3]

if st.session_state.recs:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    greeting = f"Hey {st.session_state.get('name')}, " if st.session_state.get('name') else ""
    st.subheader(greeting + "here are your top 3 picks:")

    # Pretty list of cards
    for i, c in enumerate(st.session_state.recs, start=1):
        icon = {
            "AWS": "🟧",
            "Azure": "🟦",
            "GCP": "🟨",
            "Databricks": "🟥",
            "Snowflake": "🟦❄️",
            "Confluent": "🟪",
        }.get(c["provider"], "🎓")
        blurb = f"**Provider**: {c['provider']}  |  **Level**: {c['level']}  |  **Difficulty**: {c['difficulty']}  |  **Prep**: ~{c['est_prep_weeks']} weeks"
        st.markdown(f"**{i}. {icon} {c['name']}**\n\n{blurb}")
        # Personalized why-this
        reasons = []
        if st.session_state.get("stack") == c["stack"]:
            reasons.append("matches your current stack")
        if st.session_state.get("role_focus") and st.session_state.get("role_focus") in c["role"]:
            reasons.append("aligns with your role focus")
        if DIFFICULTY_ORDER[c["difficulty"]] <= DIFFICULTY_ORDER[preference_curve_to_difficulty(st.session_state.get('learning_curve','Solid foundation (medium)'))[0]]:
            reasons.append("fits your preferred learning curve")
        if st.session_state.get("goal") == "Job switch" and c["level"] in ["Professional", "Specialty", "Expert", "Advanced"]:
            reasons.append("strong market signal for switching roles")
        if not reasons:
            reasons.append("good breadth for data engineering growth")
        st.caption("Why this: " + ", ".join(reasons) + ".")
        st.markdown("---")

    st.markdown("</div>", unsafe_allow_html=True)

    # Comparison table
    df = pd.DataFrame(st.session_state.recs)[["name","provider","level","difficulty","est_prep_weeks","stack"]]
    st.dataframe(df, use_container_width=True)

    # Roadmap export
    plan_lines = [
        "# Certification Roadmap",
        f"Candidate: {st.session_state.get('name','(anonymous)')}",
        "",
    ]
    for i, c in enumerate(st.session_state.recs, start=1):
        line = f"{i}. {c['name']} ({c['provider']}) — {c['level']} | Difficulty: {c['difficulty']} | Prep: ~{c['est_prep_weeks']} weeks"
        plan_lines.append(line)
        # mini study pointers
        tips = [
            "Review official exam guide & domains",
            "Hands-on labs in the target cloud",
            "Practice tests + flashcards",
            "Build a mini-project aligned to domains",
        ]
        plan_lines += ["   - " + t for t in tips]
        plan_lines.append("")
    plan_text = "\n".join(plan_lines)

    st.download_button(
        label="📥 Download my roadmap (.txt)",
        data=plan_text,
        file_name="cert_roadmap.txt",
        mime="text/plain",
        use_container_width=True,
    )

# Close wrapper
st.markdown("</div>", unsafe_allow_html=True)
