import uuid
import streamlit as st
from fpdf import FPDF

# Import the compiled LangGraph directly (no separate FastAPI server needed on Streamlit Cloud)
from graph import startup_graph

st.set_page_config(
    page_title="AI Startup Strategy Advisor",
    page_icon="🚀",
    layout="wide",
)

# --- Session State Initialization ---
if "thread_id" not in st.session_state:
    st.session_state.thread_id = None
if "status" not in st.session_state:
    st.session_state.status = None
if "strategy_data" not in st.session_state:
    st.session_state.strategy_data = None
if "history" not in st.session_state:
    st.session_state.history = []


def sanitize_text(text: str) -> str:
    """Sanitize Unicode characters so FPDF built-in fonts render cleanly without errors."""
    replacements = {
        "\u2013": "-",
        "\u2014": "--",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "*",
        "\u2026": "...",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode("latin-1", "replace").decode("latin-1")


def generate_pdf_report(data: dict) -> bytes:
    """Bonus Feature: Export the full 6-agent startup strategy report as a clean PDF."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, "AI Startup Strategy & Investor Report", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(4)

    def add_section(title: str, content_lines: list[str]):
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_fill_color(235, 240, 250)
        pdf.cell(0, 9, sanitize_text(title), new_x="LMARGIN", new_y="NEXT", fill=True)
        pdf.ln(2)
        pdf.set_font("Helvetica", "", 10)
        for line in content_lines:
            pdf.multi_cell(0, 6, sanitize_text(line))
            pdf.ln(1)
        pdf.ln(3)

    add_section("Startup Concept", [data.get("startup_idea", "")])

    val = data.get("validation") or {}
    if val:
        add_section(
            "1. Idea Validation & Feasibility",
            [
                f"Problem Statement: {val.get('problem_statement', '')}",
                f"Feasibility Score: {val.get('feasibility_score', 'N/A')}/10 - {val.get('feasibility_reasoning', '')}",
                f"Target Audience: {', '.join(val.get('target_audience', []))}",
                "Suggested Improvements:\n- " + "\n- ".join(val.get("suggested_improvements", [])),
            ],
        )

    mkt = data.get("market_research") or {}
    if mkt:
        add_section(
            "2. Market Research & Sizing",
            [
                f"TAM: {mkt.get('tam', '')}",
                f"SAM: {mkt.get('sam', '')}",
                f"SOM: {mkt.get('som', '')}",
                "Key Trends:\n- " + "\n- ".join(mkt.get("market_trends", [])),
                "Customer Needs:\n- " + "\n- ".join(mkt.get("customer_needs", [])),
                "Opportunities:\n- " + "\n- ".join(mkt.get("opportunities", [])),
            ],
        )

    comp = data.get("competitor_analysis") or {}
    if comp:
        comp_lines = [f"Summary: {comp.get('feature_comparison_summary', '')}"]
        for c in comp.get("competitors", []):
            comp_lines.append(
                f"* {c.get('name')} ({c.get('competitor_type')}): Strengths: {', '.join(c.get('strengths', []))} | Weaknesses: {', '.join(c.get('weaknesses', []))}"
            )
        comp_lines.append("Differentiation Strategies:\n- " + "\n- ".join(comp.get("differentiation_strategies", [])))
        add_section("3. Competitor Analysis", comp_lines)

    bm = data.get("business_model") or {}
    if bm:
        add_section(
            "4. Business Model & Monetization",
            [
                f"Recommended Model: {bm.get('recommended_model', '')}",
                f"Pricing Strategy: {bm.get('pricing_strategy', '')}",
                "Revenue Streams:\n- " + "\n- ".join(bm.get("revenue_streams", [])),
                "Acquisition Channels:\n- " + "\n- ".join(bm.get("acquisition_channels", [])),
            ],
        )

    fin = data.get("financial_plan") or {}
    if fin:
        add_section(
            "5. Financial Planning & Projections",
            [
                f"Estimated Startup Costs: {fin.get('estimated_startup_costs', '')}",
                f"Monthly Operating Expenses: {fin.get('monthly_operating_expenses', '')}",
                f"Revenue Forecast (Years 1-3): {fin.get('revenue_forecast_year_1_to_3', '')}",
                f"Break-Even Analysis: {fin.get('break_even_analysis', '')}",
            ],
        )

    pitch = data.get("investor_pitch") or {}
    if pitch:
        pitch_lines = [
            f"Executive Summary: {pitch.get('executive_summary', '')}",
            f"Value Proposition: {pitch.get('value_proposition', '')}",
            f"Business Strategy: {pitch.get('business_strategy', '')}",
            f"Go-To-Market Plan: {pitch.get('go_to_market_plan', '')}",
            f"Funding Recommendation: {pitch.get('funding_recommendation', '')}",
            "\n--- Pitch Deck Outline ---",
        ]
        for slide in pitch.get("pitch_deck_slides", []):
            bullets = " | ".join(slide.get("bullet_points", []))
            pitch_lines.append(f"Slide {slide.get('slide_number')}: {slide.get('title')} -> {bullets}")
        add_section("6. Investor Pitch & Go-To-Market", pitch_lines)

    return bytes(pdf.output())


# --- Sidebar: Session Memory & History ---
with st.sidebar:
    st.header("Session & History")
    if st.session_state.thread_id:
        st.caption(f"Active Thread ID:\n`{st.session_state.thread_id}`")
    else:
        st.caption("No active session yet.")

    if st.button("Start New Strategy", use_container_width=True):
        st.session_state.thread_id = None
        st.session_state.status = None
        st.session_state.strategy_data = None
        st.rerun()

    st.divider()
    st.subheader("Past Sessions")
    if not st.session_state.history:
        st.info("Generated strategies in this session will appear here.")
    else:
        for idx, item in enumerate(reversed(st.session_state.history)):
            if st.button(f"Idea #{len(st.session_state.history)-idx}: {item['title'][:28]}...", key=f"hist_{item['thread_id']}"):
                config = {"configurable": {"thread_id": item["thread_id"]}}
                snapshot = startup_graph.get_state(config)
                if snapshot.values:
                    st.session_state.thread_id = item["thread_id"]
                    st.session_state.status = "awaiting_approval" if snapshot.next else "completed"
                    st.session_state.strategy_data = snapshot.values
                    st.rerun()

# --- Main Header & Input ---
st.title("AI Startup Strategy Advisor")
st.markdown("Transform a raw startup idea into a validated business model, financial forecast, and investor-ready pitch deck using **6 specialized AI agents**.")

with st.form("startup_idea_form"):
    idea_input = st.text_area(
        "Describe your startup idea, target users, and the problem you want to solve:",
        placeholder="e.g., An AI-powered B2B SaaS platform that automates compliance audits and carbon footprint reporting for mid-sized textile exporters...",
        height=120,
    )
    submitted = st.form_submit_button("Launch Multi-Agent Analysis", type="primary")

if submitted:
    if len(idea_input.strip()) < 10:
        st.warning("Please provide at least a short sentence describing your startup idea.")
    else:
        with st.spinner("Agents 1 to 5 are analyzing your startup (Validation -> Market -> Competitors -> Business Model -> Financials)..."):
            try:
                thread_id = str(uuid.uuid4())
                config = {"configurable": {"thread_id": thread_id}}
                initial_state = {
                    "startup_idea": idea_input.strip(),
                    "validation": None,
                    "market_research": None,
                    "competitor_analysis": None,
                    "business_model": None,
                    "financial_plan": None,
                    "investor_pitch": None,
                    "human_approved": False,
                    "errors": [],
                }
                result = startup_graph.invoke(initial_state, config=config)
                snapshot = startup_graph.get_state(config)

                st.session_state.thread_id = thread_id
                st.session_state.status = "awaiting_approval" if snapshot.next else "completed"
                st.session_state.strategy_data = result
                st.session_state.history.append(
                    {"thread_id": thread_id, "title": idea_input.strip()}
                )
            except Exception as e:
                st.error(f"Pipeline execution error: {str(e)}")

# --- Render Agent Outputs & Human-in-the-Loop Gate ---
data = st.session_state.strategy_data

if data:
    if data.get("errors"):
        for err in data["errors"]:
            st.error(err)

    # Human-in-the-Loop Approval Banner
    if st.session_state.status == "awaiting_approval":
        st.warning("Human-in-the-Loop Checkpoint: Review Agents 1–5 below before approving Agent 6 to generate the final Investor Pitch Deck.")
        with st.expander("Review & Approve Investor Pitch Generation", expanded=True):
            founder_notes = st.text_input(
                "Optional Founder Notes / Adjustments (e.g., 'Target seed raise of $500k' or 'Focus initial GTM on South Asia'):"
            )
            if st.button("Approve & Generate Final Investor Pitch", type="primary"):
                with st.spinner("Agent 6 (Investor Pitch Agent) is synthesizing your executive summary and pitch deck..."):
                    try:
                        config = {"configurable": {"thread_id": st.session_state.thread_id}}
                        snapshot = startup_graph.get_state(config)

                        state_updates = {"human_approved": True}
                        if founder_notes.strip():
                            current_idea = snapshot.values.get("startup_idea", "")
                            state_updates["startup_idea"] = f"{current_idea}\n\nFounder Additional Notes: {founder_notes.strip()}"

                        startup_graph.update_state(config, state_updates)
                        final_result = startup_graph.invoke(None, config=config)

                        st.session_state.status = "completed"
                        st.session_state.strategy_data = final_result
                        st.rerun()
                    except Exception as e:
                        st.error(f"Approval error: {str(e)}")

    elif st.session_state.status == "completed":
        st.success("Full 6-Agent Startup Strategy Complete!")
        pdf_bytes = generate_pdf_report(data)
        st.download_button(
            label="Download Complete Strategy Report (PDF)",
            data=pdf_bytes,
            file_name="Startup_Strategy_Report.pdf",
            mime="application/pdf",
            type="primary",
        )

    # --- Organized Tabs for All 6 Agents ---
    tabs = st.tabs([
        "1. Idea Validation",
        "2. Market Research",
        "3. Competitors",
        "4. Business Model",
        "5. Financial Plan",
        "6. Investor Pitch",
    ])

    with tabs[0]:
        val = data.get("validation")
        if val:
            col1, col2 = st.columns([1, 3])
            col1.metric("Feasibility Score", f"{val['feasibility_score']} / 10")
            col2.info(f"**Problem Statement:** {val['problem_statement']}")
            st.markdown(f"**Feasibility Reasoning:** {val['feasibility_reasoning']}")
            st.subheader("Target Audience")
            for aud in val["target_audience"]:
                st.markdown(f"- {aud}")
            st.subheader("Suggested Improvements")
            for imp in val["suggested_improvements"]:
                st.markdown(f"- {imp}")

    with tabs[1]:
        mkt = data.get("market_research")
        if mkt:
            c1, c2, c3 = st.columns(3)
            c1.metric("TAM (Total Addressable)", mkt["tam"].split()[0] if mkt["tam"] else "N/A")
            c2.metric("SAM (Serviceable Available)", mkt["sam"].split()[0] if mkt["sam"] else "N/A")
            c3.metric("SOM (Serviceable Obtainable)", mkt["som"].split()[0] if mkt["som"] else "N/A")
            with st.expander("Full Market Sizing Breakdown", expanded=True):
                st.write(f"**TAM:** {mkt['tam']}")
                st.write(f"**SAM:** {mkt['sam']}")
                st.write(f"**SOM:** {mkt['som']}")
            col_a, col_b = st.columns(2)
            with col_a:
                st.subheader("Market Trends")
                for t in mkt["market_trends"]:
                    st.markdown(f"- {t}")
                st.subheader("Customer Needs")
                for n in mkt["customer_needs"]:
                    st.markdown(f"- {n}")
            with col_b:
                st.subheader("Key Opportunities")
                for o in mkt["opportunities"]:
                    st.markdown(f"- {o}")

    with tabs[2]:
        comp = data.get("competitor_analysis")
        if comp:
            st.info(f"**Landscape Summary:** {comp['feature_comparison_summary']}")
            for c in comp["competitors"]:
                with st.expander(f"{c['name']} ({c['competitor_type']} Competitor)", expanded=True):
                    st.write("**Key Features:**", ", ".join(c["key_features"]))
                    col1, col2 = st.columns(2)
                    col1.success("**Strengths:**\n" + "\n".join([f"- {s}" for s in c["strengths"]]))
                    col2.error("**Weaknesses:**\n" + "\n".join([f"- {w}" for w in c["weaknesses"]]))
            st.subheader("Recommended Differentiation Strategies")
            for d in comp["differentiation_strategies"]:
                st.markdown(f"- {d}")

    with tabs[3]:
        bm = data.get("business_model")
        if bm:
            st.subheader(f"Recommended Model: {bm['recommended_model']}")
            st.write(f"**Pricing Strategy:** {bm['pricing_strategy']}")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Revenue Streams")
                for r in bm["revenue_streams"]:
                    st.markdown(f"- {r}")
            with col2:
                st.markdown("#### Customer Acquisition Channels")
                for ch in bm["acquisition_channels"]:
                    st.markdown(f"- {ch}")

    with tabs[4]:
        fin = data.get("financial_plan")
        if fin:
            st.markdown("#### Estimated Startup Costs")
            st.write(fin["estimated_startup_costs"])
            st.markdown("#### Monthly Operating Expenses (Burn Rate)")
            st.write(fin["monthly_operating_expenses"])
            st.markdown("#### 3-Year Revenue Forecast")
            st.write(fin["revenue_forecast_year_1_to_3"])
            st.success(f"**Break-Even Analysis:** {fin['break_even_analysis']}")

    with tabs[5]:
        pitch = data.get("investor_pitch")
        if not pitch:
            st.info("Awaiting Human Approval above to unlock Agent 6 (Investor Pitch & Deck).")
        else:
            st.subheader("Executive Summary")
            st.write(pitch["executive_summary"])
            st.subheader("Value Proposition")
            st.info(pitch["value_proposition"])
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Business Strategy")
                st.write(pitch["business_strategy"])
            with col2:
                st.subheader("Go-To-Market Plan")
                st.write(pitch["go_to_market_plan"])
            st.success(f"**Funding Recommendation:** {pitch['funding_recommendation']}")

            st.divider()
            st.subheader("Investor Pitch Deck Outline")
            for slide in pitch["pitch_deck_slides"]:
                with st.container(border=True):
                    st.markdown(f"**Slide {slide['slide_number']}: {slide['title']}**")
                    for bp in slide["bullet_points"]:
                        st.markdown(f"- {bp}")