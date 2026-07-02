import streamlit as st
import time
from agent import plan_trip

st.set_page_config(
    page_title="Travel Itinerary Planner",
    page_icon="✈️",
    layout="wide"
)

# ─── Force light theme with black text ───
st.markdown("""
<style>
    .stApp {
        background-color: #FFFFFF;
    }
    .main {
        background-color: #FFFFFF;
    }
    [data-testid="stSidebar"] {
        background-color: #F8FAFC;
    }

    /* All text black by default */
    p, div, span, label, .stMarkdown {
        color: #111111 !important;
    }

    /* Labels above inputs */
    [data-testid="stTextInput"] label,
    [data-testid="stNumberInput"] label,
    [data-testid="stSelectbox"] label {
        color: #111111 !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
    }

    /* Input field text */
    input {
        color: #111111 !important;
        background-color: #F9FAFB !important;
    }

    /* Headers */
    h1 {
        color: #1E40AF !important;
        font-weight: 700;
    }
    h2, h3 {
        color: #1E3A8A !important;
    }

    /* Caption text */
    [data-testid="stCaptionContainer"] p {
        color: #374151 !important;
    }

    /* Metric labels and values */
    [data-testid="stMetricLabel"] {
        color: #111111 !important;
    }
    [data-testid="stMetricValue"] {
        color: #1E40AF !important;
    }
    [data-testid="stMetric"] {
        background-color: #EFF6FF;
        padding: 16px;
        border-radius: 12px;
        border: 1px solid #DBEAFE;
    }

    /* Button */
    .stButton > button {
        background-color: #2563EB;
        color: white !important;
        font-weight: 600;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        border: none;
    }
    .stButton > button:hover {
        background-color: #1D4ED8;
    }

    /* Expander text */
    .stExpander {
        background-color: #F9FAFB;
        border-radius: 12px;
        border: 1px solid #E5E7EB;
    }
    .stExpander p {
        color: #111111 !important;
    }

    /* Info box text */
    [data-testid="stAlert"] p {
        color: #111111 !important;
    }

    /* Divider */
    hr {
        border-color: #E5E7EB;
    }
</style>
""", unsafe_allow_html=True)

# ─── Header ───
col1, col2 = st.columns([4, 1])
with col1:
    st.title("✈️ AI Travel Itinerary Planner")
    st.markdown(
        "<p style='color:#1F2937; font-size:1.1rem; font-weight:400;'>"
        "Watch 4 specialized AI agents research your trip in parallel — then combine their findings into a complete itinerary."
        "</p>",
        unsafe_allow_html=True
    )
with col2:
    st.markdown(
        "<div style='text-align:right; padding-top:1rem;'>"
        "<span style='background:#DBEAFE; color:#1E40AF; padding:6px 14px; "
        "border-radius:20px; font-weight:600; font-size:0.9rem;'>"
        "Multi-Agent Demo</span></div>",
        unsafe_allow_html=True
    )

st.divider()

# ─── Input form ───
with st.container():
    st.subheader("🌍 Plan Your Trip")

    col1, col2 = st.columns(2)
    with col1:
        origin = st.text_input("Departing From", value="San Diego, CA")
        destination = st.text_input("Destination", value="Tokyo, Japan")

    with col2:
        dates = st.text_input("Travel Dates", value="July 15-22, 2026")
        travelers = st.text_input("Number of Travelers", value="2 adults")

    trip_length = st.text_input("Trip Length", value="7 days")

    plan_btn = st.button("🚀 Plan My Trip with AI Agents", type="primary", use_container_width=True)

# ─── Run orchestrator ───
if plan_btn and destination:
    progress_container = st.empty()

    with progress_container.container():
        st.info("🤖 Orchestrator dispatching 4 specialist agents in parallel...")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown("**✈️ Flight Agent**")
            st.caption("Searching airlines and deals...")
        with col2:
            st.markdown("**🏨 Hotel Agent**")
            st.caption("Finding best stays...")
        with col3:
            st.markdown("**🍽️ Food Agent**")
            st.caption("Discovering restaurants...")
        with col4:
            st.markdown("**🗺️ Activities Agent**")
            st.caption("Curating experiences...")

    start_time = time.time()
    subagent_results, itinerary = plan_trip(
        origin, destination, dates, travelers, trip_length
    )
    duration = time.time() - start_time

    progress_container.empty()

    # ─── Metrics ───
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("⚡ Agents Used", "4")
    col2.metric("🔄 Execution", "Parallel")
    col3.metric("⏱️ Total Time", f"{duration:.1f}s")
    col4.metric("📊 Sequential Est.", f"~{duration*4:.0f}s")

    st.divider()

    # ─── Synthesized itinerary ───
    st.subheader("✨ Your Custom Itinerary")
    with st.container(border=True):
        st.markdown(itinerary)

    st.divider()

    # ─── Subagent details ───
    st.subheader("🔍 Behind the Scenes — What Each Agent Found")
    st.caption("Click any agent below to see exactly what they researched in parallel.")

    cols = st.columns(2)
    for i, result in enumerate(subagent_results):
        with cols[i % 2]:
            with st.expander(f"{result['icon']} {result['category']} Agent", expanded=False):
                st.markdown(result["content"])

    st.divider()

    # ─── Architecture explainer ───
    with st.container(border=True):
        st.markdown("### 🏗️ How This Works")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("**1. Orchestrator**")
            st.caption("Receives your request and dispatches four specialist agents simultaneously.")
        with col2:
            st.markdown("**2. Parallel Subagents**")
            st.caption("Flights, hotels, food, and activities all researched at the same time using asyncio.")
        with col3:
            st.markdown("**3. Synthesizer**")
            st.caption("Combines all findings into a unified, day-by-day itinerary.")

else:
    st.info("👆 Enter your trip details above and click Plan My Trip to watch the agents work.")

    with st.container(border=True):
        st.markdown("### 🎯 Try One of These")
        sample_col1, sample_col2, sample_col3 = st.columns(3)

        with sample_col1:
            st.markdown("**🗼 Tokyo, Japan**")
            st.caption("Culture, food, and technology in one of the world's most fascinating cities.")

        with sample_col2:
            st.markdown("**🏖️ Lisbon, Portugal**")
            st.caption("European charm, ocean views, and some of the best food on the continent.")

        with sample_col3:
            st.markdown("**🏔️ Reykjavik, Iceland**")
            st.caption("Northern lights, geothermal hot springs, and dramatic volcanic landscapes.")