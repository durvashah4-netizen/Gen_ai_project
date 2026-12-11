import json
import os
from typing import Any

import streamlit as st
from PIL import Image

from construction_platform import (
    analyze_image,
    assistant_reply,
    build_concept_prompt,
    estimate_project,
    format_inr,
    get_weather_advisory,
)
from domain import (
    CRACK_DEMO,
    DEFAULT_SITE_CRITERIA,
    SAFETY_DEMO,
    build_feasibility_recommendation,
    calculate_decision_matrix,
    validate_crack_report,
    validate_safety_report,
)


st.set_page_config(
    page_title="Sitewise | Construction Intelligence",
    page_icon="S",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
    :root { --ink:#17251f; --muted:#4b5b51; --line:#c7d0c9; --paper:#f5f4ef;
            --white:#fffefa; --green:#205c45; --green-dark:#173a2c; --orange:#d97832;
            --red:#a9342a; --gold:#8a5c12; }
    html, body, [class*="css"] { font-family:Inter,ui-sans-serif,system-ui,-apple-system,'Segoe UI',sans-serif; color:var(--ink); }
    .stApp { background:var(--paper); }
    [data-testid="stHeader"] { background:rgba(245,244,239,.92); }
    [data-testid="stSidebar"] { background:var(--green-dark); border-right:1px solid #315342; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label { padding:9px 10px; border-radius:8px; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:#234936; }
    [data-testid="stSidebar"] [data-testid="stExpander"] { border-color:#466452; }
    [data-testid="stSidebar"] [data-testid="stTextInput"] input { background:#244334; color:#ffffff; }
    [data-testid="stSidebar"] [data-testid="stTextInput"] input::placeholder { color:#d1ddd5 !important; opacity:1; }
    .brand { font-weight:800; font-size:23px; margin:5px 0 0; letter-spacing:.04em; }
    .brand-mark { display:inline-flex; align-items:center; justify-content:center; width:34px; height:34px;
                  color:white; background:var(--orange); border-radius:9px; margin-right:9px; font-size:16px; }
    .sidebar-note { color:#d5dfd8; font-size:15px; line-height:1.6; }
    .connection { display:flex; align-items:center; gap:8px; border:1px solid #476352; border-radius:9px;
                  padding:10px 12px; margin:12px 0; background:#203f30; font-size:15px; font-weight:600; }
    .connection-dot { width:9px; height:9px; border-radius:50%; background:#e3a04a; display:inline-block; }
    .connection.live .connection-dot { background:#84c99a; }
    .eyebrow { color:var(--green); font-size:14px; text-transform:uppercase; letter-spacing:.1em; font-weight:750; }
    .page-title { font-size:clamp(28px,4vw,38px); font-weight:760; letter-spacing:-.035em; margin:5px 0 5px; line-height:1.15; }
    .page-subtitle { color:var(--muted); font-size:18px; margin-bottom:26px; max-width:850px; line-height:1.6; }
    .section-label { color:#34483b; font-size:15px; text-transform:uppercase; letter-spacing:.08em; font-weight:750; margin:26px 0 12px; }
    .notice { border-left:4px solid var(--orange); background:#fff1e3; padding:14px 16px; border-radius:0 9px 9px 0;
              font-size:16px; font-weight:500; color:#43280f; margin:10px 0 18px; line-height:1.6; }
    .demo-banner { border-left:4px solid var(--orange); background:#fff3e7; padding:12px 15px; border-radius:0 9px 9px 0;
                   font-size:16px; font-weight:600; color:#43280f; margin:12px 0 16px; line-height:1.5; }
    p, li { font-size:1rem; line-height:1.6; }
    [data-testid="stMain"] label, [data-testid="stMain"] legend, [data-testid="stMain"] [data-testid="stWidgetLabel"] { color:#26382e; font-size:16px; font-weight:650; }
    [data-testid="stCaptionContainer"] p, small { color:#435349; font-size:15px !important; line-height:1.5; }
    input, textarea, [role="combobox"] { font-size:16px !important; }
    [data-testid="stMain"] input::placeholder, [data-testid="stMain"] textarea::placeholder { color:#53635a !important; opacity:1 !important; }
    .stButton > button, .stDownloadButton > button, .stLinkButton > a { border-radius:8px; font-size:16px; font-weight:750; min-height:48px; }
    .stButton > button[kind="primary"] { background:var(--green); border-color:var(--green); color:white; }
    .stButton > button[kind="primary"]:hover { background:#174632; border-color:#174632; }
    div[data-testid="stMetric"] { background:var(--white); padding:17px; border:1px solid var(--line); border-radius:12px; min-height:112px; }
    div[data-testid="stMetricLabel"] { color:#405147; font-size:15px; font-weight:650; }
    div[data-testid="stMetricValue"] { color:var(--ink); font-size:1.7rem; font-weight:750; }
    [data-testid="stFileUploader"] { background:var(--white); border:1px dashed #8a9b8e; border-radius:12px; padding:16px; }
    [data-testid="stFileUploader"] section { background:transparent; }
    [data-testid="stImage"] img { border-radius:12px; }
    [data-testid="stChatMessage"] { background:var(--white); border:1px solid var(--line); border-radius:12px; padding:14px; }
    .stProgress > div > div > div > div { background:var(--green); }
    .stProgress > div { border-radius:20px; }
    [data-testid="stDataFrame"] { border-radius:10px; color:var(--ink); font-size:15px; }
    :focus-visible { outline:3px solid #df8b3c !important; outline-offset:2px; }
    h1, h2, h3 { letter-spacing:-.02em !important; }
    @media (max-width: 700px) { .page-title { font-size:28px; } .page-subtitle { font-size:17px; }
      .section-label { font-size:14px; } div[data-testid="stMetric"] { padding:13px; min-height:100px; }
      div[data-testid="stMetricValue"] { font-size:1.45rem; } }
    </style>
    """,
    unsafe_allow_html=True,
)


def page_heading(eyebrow: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="eyebrow">{eyebrow}</div><div class="page-title">{title}</div>'
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def report_download(report: dict[str, Any], label: str, filename: str) -> None:
    st.download_button(
        label,
        data=json.dumps(report, indent=2, ensure_ascii=True),
        file_name=filename,
        mime="application/json",
        use_container_width=True,
    )


def load_image(upload: Any) -> tuple[bytes, str]:
    image_bytes = upload.getvalue()
    with Image.open(upload) as image:
        image.verify()
    mime_type = "image/png" if upload.type == "image/png" else "image/jpeg"
    return image_bytes, mime_type


def render_safety(api_key: str, model: str) -> None:
    page_heading(
        "Field intelligence / 01",
        "Site safety audit",
        "Review visible PPE and site conditions from a photo. Treat findings as a prompt for a qualified on-site inspection.",
    )
    st.markdown(
        '<div class="notice">A photo cannot confirm hidden conditions or reliably identify every worker. '
        'Do not use this advisory as a substitute for a competent person, applicable Indian requirements, or OSHA rules.</div>',
        unsafe_allow_html=True,
    )
    upload_col, guide_col = st.columns([1.4, 1], gap="large")
    with upload_col:
        upload = st.file_uploader("Choose a site photo", type=["jpg", "jpeg", "png"], key="safety_image", help="JPG or PNG. Use a clear, well-lit view; avoid relying on images for hidden conditions.")
        if upload:
            st.image(upload, caption=f"Selected photo · {upload.name}", use_container_width=True)
            if st.button("Run PPE and hazard review", type="primary", key="run_safety", use_container_width=True):
                try:
                    image_bytes, mime_type = load_image(upload)
                    with st.spinner("Reviewing visible site conditions…"):
                        result = analyze_image("safety", image_bytes, mime_type, api_key, model)
                    st.session_state["safety_report"] = validate_safety_report(result)
                    st.session_state["safety_demo"] = not bool(api_key)
                except Exception:
                    st.error("We couldn’t review this image. Check that it is a valid JPG or PNG and try again.")
        else:
            st.info("Your photo preview and analysis action will appear here after you choose an image.")
    with guide_col:
        with st.container(border=True):
            st.markdown("**Photo guidance**")
            st.write("Use a wide, steady photo with the relevant work area in view. PPE visibility varies with distance, lighting, and obstruction.")
            st.caption("This review only describes visible evidence. A qualified person must inspect site conditions.")
    report = st.session_state.get("safety_report")
    if report:
        if st.session_state.get("safety_demo"):
            st.markdown('<div class="demo-banner">Demonstration output only. It was not derived from the uploaded image.</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Overall assessment</div>', unsafe_allow_html=True)
        left, right, score_col = st.columns([1.5, 1, 1])
        left.metric("Overall status", report["overall_status"])
        right.metric("Visual triage score", f"{report['safety_score']} / 100")
        score_col.caption("Indicative visual aid only; not a compliance or safety score.")
        st.markdown('<div class="section-label">PPE observations</div>', unsafe_allow_html=True)
        ppe_cols = st.columns(min(4, max(1, len(report["ppe_detection"]))))
        for index, item in enumerate(report["ppe_detection"]):
            text = f"{item['status']} — {item['notes']}"
            uncertain = any(word in text.lower() for word in ("unclear", "not verifiable", "not visible", "partially", "obscur"))
            with ppe_cols[index % len(ppe_cols)].container(border=True):
                st.markdown(f"**{item['item']}**")
                (st.warning if uncertain else st.success)(item["status"])
                st.caption(item["notes"])
        st.markdown('<div class="section-label">Visible site hazards</div>', unsafe_allow_html=True)
        if report["hazards"]:
            for hazard in report["hazards"]:
                with st.container(border=True):
                    st.markdown(f"**{hazard['hazard']}**")
                    line = f"{hazard['severity']} · {hazard['location']}"
                    (st.error if hazard["severity"] in {"High", "Critical"} else st.warning if hazard["severity"] == "Medium" else st.info)(line)
                    st.write(hazard["corrective_action"])
        else:
            st.info("No hazards were returned. Absence of a reported hazard does not establish a safe site.")
        st.write(report["summary"])
        report_download(report, "Download safety report", "site-safety-report.json")


def render_cracks(api_key: str, model: str) -> None:
    page_heading(
        "Field intelligence / 02",
        "Crack diagnostics",
        "Capture a visible defect and organize observations for a structural engineer's review.",
    )
    st.markdown(
        '<div class="notice">Image-based crack classification and width estimates are approximate. '
        'Do not infer structural safety from this result; arrange an in-person assessment for active, wide, or load-bearing cracks.</div>',
        unsafe_allow_html=True,
    )
    upload_col, guide_col = st.columns([1.4, 1], gap="large")
    with upload_col:
        upload = st.file_uploader("Choose a concrete or wall photo", type=["jpg", "jpeg", "png"], key="crack_image", help="JPG or PNG. A close, focused image can help capture visible surface detail.")
        if upload:
            st.image(upload, caption=f"Selected photo · {upload.name}", use_container_width=True)
            if st.button("Assess visible crack", type="primary", key="run_crack", use_container_width=True):
                try:
                    image_bytes, mime_type = load_image(upload)
                    with st.spinner("Preparing a diagnostic summary…"):
                        result = analyze_image("crack", image_bytes, mime_type, api_key, model)
                    st.session_state["crack_report"] = validate_crack_report(result)
                    st.session_state["crack_demo"] = not bool(api_key)
                except Exception:
                    st.error("We couldn’t review this image. Check that it is a valid JPG or PNG and try again.")
        else:
            st.info("Choose a clear surface photo to see its preview and start an assessment.")
    with guide_col:
        with st.container(border=True):
            st.markdown("**Before you upload**")
            st.write("Keep the crack and nearby surface in focus. Image-based width and cause estimates are approximate and may miss important context.")
            st.caption("Do not use an image result to decide whether a structure is safe.")
    report = st.session_state.get("crack_report")
    if report:
        if st.session_state.get("crack_demo"):
            st.markdown('<div class="demo-banner">Demonstration output only. It was not derived from the uploaded image.</div>', unsafe_allow_html=True)
        one, two, three = st.columns(3)
        one.metric("Defect category", report["defect_type"])
        two.metric("Approximate width", f"{report['estimated_width_mm']:.1f} mm" if report["estimated_width_mm"] is not None else "Unknown")
        three.metric("Urgency", report["urgency"])
        obs, review = st.columns([1.5, 1], gap="large")
        with obs.container(border=True):
            st.markdown("**Visible observations**")
            st.write(report["observations"])
            st.markdown("**Possible causes to review**")
            st.write("\n".join(f"- {cause}" for cause in report["probable_causes"]) or "No possible causes were listed.")
        with review.container(border=True):
            st.markdown("**Engineer review**")
            st.warning("Image output is not a structural conclusion. Arrange professional review before choosing repair work.")
            st.markdown("**Repair options for review**")
            st.write("\n".join(f"- {repair}" for repair in report["recommended_repairs"]) or "No repair options were listed.")
        if report["engineer_review_required"]:
            st.warning("Professional structural review is recommended before selecting a repair.")
        report_download(report, "Download crack report", "crack-diagnostics-report.json")


def render_planning() -> None:
    page_heading(
        "Project intelligence / 03",
        "Planning and valuation",
        "Build a first-pass budget and materials snapshot from area, asset type, and market tier.",
    )
    st.markdown(
        '<div class="notice">Indicative planning benchmarks only, not a contractor quote or formal property valuation. '
        'Local rates, specifications, taxes, land value, and site conditions can materially change results.</div>',
        unsafe_allow_html=True,
    )
    col_a, col_b = st.columns(2)
    with col_a:
        structure = st.selectbox("Structure type", ["Residential", "Commercial", "Industrial"])
        area = st.number_input("Built-up area (sq ft)", min_value=100, max_value=2_000_000, value=1800, step=100)
    with col_b:
        tier = st.selectbox("Location tier", ["Tier 1", "Tier 2", "Tier 3"])
        completion = st.slider("Completion", min_value=0, max_value=100, value=35, format="%d%%")
    estimate = estimate_project(structure, area, tier, completion)
    st.markdown('<div class="section-label">Indicative project snapshot / INR</div>', unsafe_allow_html=True)
    first, second, third = st.columns(3)
    first.metric("Illustrative project budget", format_inr(estimate["total_budget_inr"]))
    second.metric("Illustrative capex to date", format_inr(estimate["capex_incurred_inr"]))
    third.metric("Illustrative market value", format_inr(estimate["market_value_inr"]))
    progress_left, progress_right = st.columns([2, 1])
    with progress_left:
        st.markdown("**Entered completion estimate**")
        st.caption(f"Progress input: {completion}%")
        st.progress(completion / 100)
    with progress_right:
        st.metric("Steel allowance", f"{estimate['steel_kg']:,.0f} kg")
        st.metric("Cement allowance", f"{estimate['cement_bags']:,.0f} bags")
    st.caption("Material quantities use broad built-up-area allowances and exclude design-specific detailing and wastage adjustments.")

    st.markdown('<div class="section-label">Concept visualization</div>', unsafe_allow_html=True)
    prompt = build_concept_prompt(structure, area, tier)
    st.text_area("Image generation prompt", prompt, height=95, disabled=True)
    from urllib.parse import quote

    image_url = f"https://image.pollinations.ai/prompt/{quote(prompt, safe='')}?width=1024&height=768&model=flux&nologo=true"
    st.link_button("Open conceptual render", image_url)
    st.caption("The linked third-party image service receives the prompt. Renderings are conceptual, not construction documents.")


def render_assistant(api_key: str, model: str) -> None:
    page_heading(
        "Field intelligence / 04",
        "Daily site assistant",
        "Pair a weather condition with a practical site protocol, then ask a construction question.",
    )
    weather_col, chat_col = st.columns([1, 1.8], gap="large")
    with weather_col:
        st.markdown('<div class="section-label">Weather guidance</div>', unsafe_allow_html=True)
        weather = st.selectbox("Today's site conditions", ["Normal", "High Wind", "Heavy Rain", "Extreme Heat"])
        advisory = get_weather_advisory(weather)
        with st.container(border=True):
            st.markdown(f"### {advisory['title']}")
            st.write(advisory["summary"])
            st.markdown("**Suggested checks**")
            for item in advisory["actions"]:
                st.write(f"- {item}")
        st.caption("General prompts only. Follow site-specific plans, equipment limits, and official forecasts.")
    with chat_col:
        st.markdown('<div class="section-label">Construction knowledge assistant</div>', unsafe_allow_html=True)
        st.caption("Ask about planning, materials, sequencing, or site practice.")
        if "chat_history" not in st.session_state:
            st.session_state["chat_history"] = []
        if not st.session_state["chat_history"]:
            with st.container(border=True):
                st.markdown("**Start a site conversation**")
                st.write("Ask a practical question and include the work activity or conditions you want to discuss.")
        for message in st.session_state["chat_history"]:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                if message["role"] == "assistant" and not api_key:
                    st.caption("Demo response · connect a Groq key in the sidebar for model-backed assistance.")
        question = st.chat_input("Ask a construction question")
        if question:
            st.session_state["chat_history"].append({"role": "user", "content": question})
            try:
                with st.spinner("Preparing a response…"):
                    answer = assistant_reply(question, weather, st.session_state["chat_history"], api_key, model)
                st.session_state["chat_history"].append({"role": "assistant", "content": answer})
                st.rerun()
            except Exception:
                st.error("The assistant couldn’t respond just now. Check the connection and try again.")


SITE_FIELDS = {
    "Physical conditions": ["Topography / elevation", "Soil", "Water bodies", "Vegetation", "Site boundaries"],
    "Environmental conditions": ["Sun / shade", "Wind", "Rainfall", "Climate", "Environmental risks"],
    "Legal and regulatory": ["Zoning", "Ownership", "Permits", "Planning constraints"],
    "Access and infrastructure": ["Road access", "Parking", "Public transport", "Utilities", "Drainage", "Stormwater"],
    "Context and surroundings": ["Social context", "Cultural / historical context", "Surrounding land use", "Views", "Noise", "Neighboring development"],
}
ECONOMIC_FIELDS = ["Land cost", "Estimated development cost", "Other known costs"]


def render_site_analysis() -> None:
    page_heading("Project intelligence / 05", "Site analysis & feasibility", "Organize site information and compare options with a transparent, weighted early-stage matrix.")
    st.markdown('<div class="notice">Decision support only. Site facts are entered by you and are not retrieved or verified here. Scores and suggestions are preliminary and are not professional advice.</div>', unsafe_allow_html=True)
    count = st.selectbox("Number of options", [2, 3, 4], key="feas_option_count")
    options = [st.text_input(f"Option {i + 1} name", value=f"Site {chr(65 + i)}", key=f"feas_option_{i}").strip() for i in range(count)]
    valid_options = len(set(options)) == len(options) and all(options)
    if not valid_options:
        st.warning("Option names must be non-empty and unique.")
    selected = st.selectbox("Enter site information for", options, key="feas_site_select")
    if "site_analyses" not in st.session_state:
        st.session_state.site_analyses = {}
    previous = st.session_state.site_analyses.get(selected, {})
    st.markdown('<div class="section-label">Site information / user-entered</div>', unsafe_allow_html=True)
    with st.form(f"site_form_{selected}"):
        meta = previous.get("metadata", {})
        m1, m2 = st.columns(2)
        site_name = m1.text_input("Site name", value=meta.get("site_name", selected))
        location = m2.text_input("Location", value=meta.get("location", ""))
        m3, m4 = st.columns(2)
        project_type = m3.selectbox("Intended project type", ["Residential", "Commercial", "Industrial", "Institutional", "Infrastructure", "Mixed use", "Other"], index=["Residential", "Commercial", "Industrial", "Institutional", "Infrastructure", "Mixed use", "Other"].index(meta.get("project_type", "Residential")))
        area = m4.number_input("Site area (sq m)", min_value=0.0, value=float(meta.get("area_sq_m", 0.0)), step=10.0)
        costs = {}
        old_info = previous.get("information", {})
        for label in ECONOMIC_FIELDS:
            old = old_info.get(label, {})
            cost = st.number_input(f"{label} (INR)", min_value=0.0, value=float(old.get("value", 0) or 0), step=100000.0, key=f"site_cost_{selected}_{label}")
            status_col, notes_col = st.columns([1, 3])
            status = status_col.selectbox(f"{label} status", ["Unknown", "Known", "Needs verification"], index=["Unknown", "Known", "Needs verification"].index(old.get("status", "Unknown")), key=f"site_status_{selected}_{label}")
            note = notes_col.text_input(f"Notes — {label}", value=str(old.get("notes", "")), key=f"site_notes_{selected}_{label}")
            costs[label] = {"value": cost, "status": status, "notes": note}
        info = {}
        info.update(costs)
        for group, labels in SITE_FIELDS.items():
            with st.expander(group, expanded=(group == "Physical conditions")):
                for index, label in enumerate(labels):
                    old = old_info.get(label, {})
                    a, b = st.columns([3, 1])
                    value = a.text_input(label, value=str(old.get("value", "")), key=f"site_value_{selected}_{label}")
                    status = b.selectbox("Status", ["Unknown", "Known", "Needs verification"], index=["Unknown", "Known", "Needs verification"].index(old.get("status", "Unknown")), key=f"site_status_{selected}_{label}")
                    note = st.text_input(f"Notes — {label}", value=str(old.get("notes", "")), key=f"site_notes_{selected}_{label}")
                    info[label] = {"value": value, "status": status, "notes": note}
        submitted = st.form_submit_button("Save site information", type="primary")
    if submitted:
        st.session_state.site_analyses[selected] = {"metadata": {"site_name": site_name, "location": location, "project_type": project_type, "area_sq_m": area}, "information": info}
        st.success("Site information saved in this session. Download JSON to keep a copy.")
    site = st.session_state.site_analyses.get(selected, {"metadata": {}, "information": info})
    records = site.get("information", {})
    known = [label for label, entry in records.items() if entry.get("status") == "Known" and str(entry.get("value", "")).strip()]
    constraints = [label for label, entry in records.items() if entry.get("status") == "Known" and str(entry.get("value", "")).strip() and ("risk" in label.lower() or "constraint" in label.lower() or "noise" in label.lower())]
    unknowns = [label for label, entry in records.items() if entry.get("status") in {"Unknown", "Needs verification"}]
    st.markdown('<div class="section-label">Project-manager summary</div>', unsafe_allow_html=True)
    summary_a, summary_b = st.columns(2)
    summary_a.markdown("**Known user-entered information / opportunities**\n\n" + ("\n".join(f"- {label}: {records[label]['value']}" for label in known[:6]) or "- No known information recorded yet."))
    summary_b.markdown("**Known constraints and unknowns**\n\n" + ("\n".join(f"- Constraint: {label}: {records[label]['value']}" for label in constraints[:4]) or "- No constraint explicitly recorded.") + "\n\n" + ("\n".join(f"- Verify: {label}" for label in unknowns[:6]) or "- No unknowns marked."))
    st.caption("Suggested next actions are generated from the statuses you entered; they are not verified site findings.")
    if unknowns:
        st.write("**Suggested next actions:** " + "; ".join(f"verify {label}" for label in unknowns[:4]) + ".")

    st.markdown('<div class="section-label">Weighted decision matrix</div>', unsafe_allow_html=True)
    st.caption("Rating scale: 1 = very low suitability · 2 = low · 3 = moderate · 4 = high · 5 = very high. Weights are non-negative relative importance values.")
    criteria = []
    for i, default in enumerate(DEFAULT_SITE_CRITERIA):
        a, b = st.columns([3, 1])
        name = a.text_input(f"Criterion {i + 1}", value=default, key=f"feas_criterion_{i}")
        weight = b.number_input(f"Weight {i + 1}", min_value=0.0, value=1.0, step=0.5, key=f"feas_weight_{i}")
        criteria.append({"criterion": name.strip(), "weight": weight})
    ratings = {}
    for row_index, item in enumerate(criteria):
        if item["criterion"]:
            ratings[item["criterion"]] = {}
            cols = st.columns([2] + [1] * count)
            cols[0].markdown(f"**{item['criterion']}**")
            for j, option in enumerate(options):
                rating = cols[j + 1].selectbox(option, [None, 1, 2, 3, 4, 5], format_func=lambda v: "Select" if v is None else f"{v} — {['', 'Very low', 'Low', 'Moderate', 'High', 'Very high'][v]}", key=f"feas_rating_{j}_{row_index}")
                ratings[item["criterion"]][option] = rating
    st.caption("Formula: weighted score = weight × rating. Normalized percentage = option total ÷ (5 × sum of weights) × 100. Every rating is required before totals are shown.")
    try:
        if valid_options:
            calculation = calculate_decision_matrix(criteria, ratings, options)
            st.dataframe([{"Criterion": row["criterion"], "Weight": row["weight"], **{f"{o} rating": row["ratings"][o] for o in options}, **{f"{o} weighted score": row["weighted_scores"][o] for o in options}} for row in calculation["rows"]], use_container_width=True, hide_index=True)
            metric_cols = st.columns(count)
            for col, option in zip(metric_cols, options):
                col.metric(option, f"{calculation['totals'][option]:.2f} / {5 * calculation['total_weight']:.2f}", f"{calculation['normalized_percentages'][option]:.1f}%")
            if calculation["leading_option_tie"]:
                st.warning("The highest total is tied. The matrix does not select one option.")
            else:
                st.success(f"Highest-scoring option: {calculation['highest_scoring_option']}")
            st.markdown("**Criteria most influencing the leading option**")
            for item in calculation["most_influential_criteria"]:
                st.write(f"- {item['criterion']}: weight {item['weight']} × rating {item['rating']} = {item['weighted_score']}")
            recommendation = build_feasibility_recommendation(calculation, st.session_state.site_analyses)
            st.markdown('<div class="section-label">Project-manager recommendation</div>', unsafe_allow_html=True)
            st.write(recommendation["statement"])
            st.write(f"**1. Highest-scoring option:** {recommendation['highest_scoring_option'] or 'No single option (tie)'}" + (f" — {recommendation['score']:.2f} points ({recommendation['normalized_percentage']:.1f}%)." if recommendation["score"] is not None else ""))
            st.markdown("**2. Main advantages**")
            st.write("\n".join(f"- {line}" for line in recommendation["advantages"]) or "- No option selected.")
            st.markdown("**3. Main risks or trade-offs**")
            st.write("\n".join(f"- {line}" for line in recommendation["risks_or_tradeoffs"]) or "- No low ratings recorded for the leading option.")
            st.markdown("**4. Unknowns requiring verification**")
            st.write("\n".join(f"- {line}" for line in recommendation["unknowns"]) or "- No unknowns recorded for the leading option.")
            st.markdown("**5. Recommended next steps**")
            st.write("\n".join(f"- {line}" for line in recommendation["next_steps"]))
            export = {"site_analyses": st.session_state.site_analyses, "criteria": criteria, "options": options, "ratings": ratings, "calculation": calculation, "recommendation": recommendation, "limitations": "User-entered early-stage decision support only; facts are not externally verified and this is not professional advice."}
            report_download(export, "Download feasibility JSON", "site-analysis-feasibility.json")
    except ValueError as exc:
        st.info(f"Complete the matrix to see totals and a recommendation. {exc}")


with st.sidebar:
    st.markdown('<div class="brand"><span class="brand-mark">S</span>SITEWISE</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-note">Construction intelligence / field decision support</div>', unsafe_allow_html=True)
    st.markdown("---")
    key_from_env = os.getenv("GROQ_API_KEY", "")
    api_key = st.text_input(
        "Groq API key",
        value=key_from_env,
        type="password",
        help="Kept in this Streamlit session only. Or set GROQ_API_KEY before launch.",
    )
    model = st.text_input(
        "Groq model",
        value=os.getenv("GROQ_MODEL", "meta-llama/llama-4-scout-17b-16e-instruct"),
        key="groq_model",
    )
    mode_class = "connection live" if api_key else "connection"
    mode_text = "Model mode · API key set" if api_key else "Demo mode · no API key"
    st.markdown(f'<div class="{mode_class}"><span class="connection-dot"></span><span>{mode_text}</span></div>', unsafe_allow_html=True)
    st.markdown("---")
    page = st.radio(
        "WORKSPACE",
        ["🦺  Site safety audit", "🔎  Crack diagnostics", "📊  Planning & valuation", "💬  Daily site assistant", "📍  Site analysis & feasibility"],
        label_visibility="visible",
    )
    with st.expander("Architecture overview"):
        st.markdown(
            '<div class="sidebar-note">Streamlit UI → Groq vision-language model → locally validated JSON reports. '
            'Planning estimates run locally. No database or uploaded-file persistence.</div>',
            unsafe_allow_html=True,
        )
    st.markdown('<div class="sidebar-note">Advisory tool only. Verify decisions with qualified professionals.</div>', unsafe_allow_html=True)


if page.endswith("Site safety audit"):
    render_safety(api_key, model)
elif page.endswith("Crack diagnostics"):
    render_cracks(api_key, model)
elif page.endswith("Planning & valuation"):
    render_planning()
elif page.endswith("Daily site assistant"):
    render_assistant(api_key, model)
else:
    render_site_analysis()
