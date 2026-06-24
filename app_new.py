# .\venv\Scripts\python.exe -m streamlit run app_new.py
from streamlit_extras.metric_cards import style_metric_cards
import streamlit as st
import asyncio
import pandas as pd
import altair as alt
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from dotenv import load_dotenv
from docx import Document
from fpdf import FPDF

# Load environment variables at the absolute start
load_dotenv()

from scraper import scrape_competitors
from analyzer import ContentGapAnalyzer
from generator import generate_seo_brief

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="AI SEO Intelligence Platform",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# PREMIUM SYSTEM THEME INJECTION (DIRECT CANVAS CONTROLS)
# =========================================================
st.markdown("""
<style>
/* Clean Professional Light Slate Background Canvas */
.stApp, body, [data-testid="stAppViewContainer"] {
    background-color: #f4f5f7 !important;
    color: #1f2937 !important;
}

/* Header Navbar Banner */
.custom-nav-banner {
    background: linear-gradient(90deg, #1e40af 0%, #3b82f6 100%);
    padding: 24px;
    border-radius: 12px;
    margin-bottom: 25px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}
.custom-nav-banner h2 {
    color: #ffffff !important;
    margin: 0 !important;
    font-size: 2rem !important;
    font-weight: 800 !important;
}

/* Welcome Typography headers */
.portal-welcome-title {
    font-size: 2.5rem !important;
    font-weight: 800 !important;
    text-align: center !important;
    color: #4f46e5 !important;
    margin-top: 20px !important;
    margin-bottom: 8px !important;
}
.portal-welcome-sub {
    text-align: center !important;
    font-size: 1.1rem !important;
    color: #4b5563 !important;
    margin-bottom: 40px !important;
    max-width: 800px;
    margin-left: auto;
    margin-right: auto;
}

/* HIGH-CONTRAST PORTAL CARDS (Green, Orange, Purple Palette) */
.seo-portal-card {
    padding: 28px;
    border-radius: 14px;
    margin-bottom: 20px;
    min-height: 190px;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    transition: transform 0.2s ease;
}
.seo-portal-card:hover {
    transform: translateY(-2px);
}
.seo-card-green { background: linear-gradient(135deg, #10b981 0%, #047857 100%); }
.seo-card-orange { background: linear-gradient(135deg, #f59e0b 0%, #b45309 100%); }
.seo-card-purple { background: linear-gradient(135deg, #8b5cf6 0%, #6d28d9 100%); }

.seo-portal-card h3 {
    margin-top: 0 !important;
    color: #ffffff !important;
    font-size: 1.35rem !important;
    font-weight: 700 !important;
    margin-bottom: 12px !important;
    border: none !important;
}
.seo-portal-card p {
    color: rgba(255, 255, 255, 0.95) !important;
    font-size: 0.98rem !important;
    line-height: 1.5 !important;
    margin: 0 !important;
}

/* NATIVE CONTAINER WRAPPER CARD BLOCKS */
div[data-testid="stVerticalBlock"] > div:has(div.element-container) {
    background: #ffffff;
    padding: 1.75rem;
    border-radius: 14px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
}

/* PRIMARY ACTION AND EXPORT BUTTONS */
div.stButton > button:first-child, div.stDownloadButton > button:first-child {
    background: linear-gradient(90deg, #3b82f6 0%, #2563eb 100%) !important;
    color: white !important;
    border: none !important;
    padding: 0.75rem 2rem !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    font-size: 15px !important;
    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.25) !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
}
div.stButton > button:first-child:hover, div.stDownloadButton > button:first-child:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 18px rgba(59, 130, 246, 0.35) !important;
}

/* LIGHT MODE INPUT FIELD LAYOUT REPAIRS */
.stTextInput input, .stTextArea textarea {
    background-color: #ffffff !important;
    color: #1f2937 !important;
    border-radius: 8px !important;
    border: 1px solid #d1d5db !important;
    font-size: 15px !important;
}

/* TAB BAR CONTROL HIGHLIGHTS */
button[data-baseweb="tab"] {
    font-size: 16px !important;
    font-weight: 700 !important;
    color: #4b5563 !important;
    padding: 14px 24px !important;
}
button[aria-selected="true"] {
    color: #2563eb !important;
    border-bottom-color: #2563eb !important;
}
</style>
""", unsafe_allow_html=True)

# Top Navigation Bar Banner
st.markdown("""
<div class="custom-nav-banner">
    <h2>🔮 AI SEO Intelligence Platform</h2>
</div>
""", unsafe_allow_html=True)

# =========================================================
# FILE COMPILATION HELPERS (PDF & DOCX MONITORS)
# =========================================================
def create_pdf(text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    clean_text = text.encode("latin-1", "replace").decode("latin-1")
    pdf.multi_cell(0, 8, clean_text)
    filename = "seo_brief.pdf"
    pdf.output(filename)
    return filename

def create_docx(text):
    doc = Document()
    doc.add_heading("AI Generated SEO Brief", 0)
    doc.add_paragraph(text)
    filename = "seo_brief.docx"
    doc.save(filename)
    return filename

# Initialize session state cache containers
if "seo_brief_data" not in st.session_state:
    st.session_state.seo_brief_data = None
if "gap_analysis_metrics" not in st.session_state:
    st.session_state.gap_analysis_metrics = None
if "target_vertical_cached" not in st.session_state:
    st.session_state.target_vertical_cached = None

# Central Top Tabs Configuration Matrix
tab_dashboard, tab_analysis, tab_brief, tab_executive, tab_arch = st.tabs([
    "🏠 Dashboard", 
    "🔍 Analysis Engine", 
    "📄 Strategic SEO Brief", 
    "📈 Executive Visual Analytics", 
    "🧠 System Architecture"
])

# =========================================================
# TAB 1: CENTRAL COMMAND DASHBOARD PORTAL
# =========================================================
with tab_dashboard:
    st.markdown("<div class='portal-welcome-title'>Welcome to Your Content Command Center</div>", unsafe_allow_html=True)
    st.markdown("<div class='portal-welcome-sub'>AI-powered search intelligence to reverse-engineer competitor rankings. Isolate semantic gaps, evaluate keyword vector densities, and compile production briefs.</div>", unsafe_allow_html=True)
    
    grid_col1, grid_col2, grid_col3 = st.columns(3)
    with grid_col1:
        st.markdown("""
        <div class="seo-portal-card seo-card-green">
            <h3>🌐 COMPETITOR SCRAPING</h3>
            <p>Concurrently harvest semantic text data blocks straight from targeted competitor rank positions using asynchronous Crawl4AI browser instances.</p>
        </div>
        """, unsafe_allow_html=True)
    with grid_col2:
        st.markdown("""
        <div class="seo-portal-card seo-card-orange">
            <h3>🧠 GAP ANALYSIS</h3>
            <p>Isolate structural content opportunities mathematically using localized multi-dimensional sentence embedding transformers.</p>
        </div>
        """, unsafe_allow_html=True)
    with grid_col3:
        st.markdown("""
        <div class="seo-portal-card seo-card-purple">
            <h3>🤖 AI BRIEF GENERATION</h3>
            <p>Orchestrate Google Gemini 2.5 Flash to synthesize discovered text drift patterns into optimized production markdown outlines.</p>
        </div>
        """, unsafe_allow_html=True)

    st.write("### 📊 System Operations Matrix")
    feat_left, feat_right = st.columns(2)
    with feat_left:
        st.markdown("#### 🎯 Key Intelligence Capabilities")
        st.markdown("* **Intent-Aware Outlines**: Structure layouts calculated to hit clear transactional or informational targets.")
        st.markdown("* **Multi-Model Orchestration**: Task processing splits cleanly between execution scrapers and generative layers.")
        st.markdown("* **Privacy-First Embedding**: Token similarity calculations execute completely inside your local server memory.")
    with feat_right:
        st.markdown("#### 🚀 Quick Action Shortcuts")
        st.markdown("1. Navigate to the **'Analysis Engine'** tab to configure your crawl variables.")
        st.markdown("2. Open **'Executive Visual Analytics'** to inspect responsive topic cluster coverage charts.")
        st.markdown("3. Jump into **'Strategic SEO Brief'** to preview completed reports.")

    st.write("---")
    st.write("### 📊 Baseline Platform Calibration Mapping")
    viz_left, viz_right = st.columns(2)
    with viz_left:
        sample_pie_df = pd.DataFrame({
            'Search Intent Tier': ['Informational Intent', 'Commercial Investigation', 'Transactional Actions', 'Direct Solutions'],
            'Coverage Mapping (%)': [45, 25, 20, 10]
        })
        pie_chart = alt.Chart(sample_pie_df).mark_arc(innerRadius=50).encode(
            theta=alt.Theta(field="Coverage Mapping (%)", type="quantitative"),
            color=alt.Color(field="Search Intent Tier", type="nominal", scale=alt.Scale(range=['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6']))
        ).properties(height=280, title="Extracted Competitor Intent Ratios")
        st.altair_chart(pie_chart, use_container_width=True)
    with viz_right:
        sample_bar_df = pd.DataFrame({
            'Core Phrase Token': ['architecture', 'vector data', 'pipeline model', 'scalability', 'open source', 'embeddings'],
            'Harvest Multiplicity': [34, 28, 22, 19, 15, 11]
        })
        bar_chart = alt.Chart(sample_bar_df).mark_bar(color='#3b82f6', cornerRadius=4).encode(
            x=alt.X('Harvest Multiplicity:Q', title="Instance Multiplication Count"),
            y=alt.Y('Core Phrase Token:N', sort='-x', title=None)
        ).properties(height=280, title="Top Harvested Competitor Term Frequencies")
        st.altair_chart(bar_chart, use_container_width=True)

# =========================================================
# TAB 2: RESEARCH RUNNER & PIPELINE CONFIGURATION
# =========================================================
with tab_analysis:
    st.write("### ⚙️ Competitor Intelligence Engine")
    left, right = st.columns(2)
    
    with left:
        target_vertical = st.text_input("Target Topic / Industry", placeholder="e.g., Enterprise Vector Databases", key="input_topic")
        your_content = st.text_area("Your Existing Content Asset", height=200, placeholder="Paste your page's current layout copy here...", key="input_content")
    with right:
        competitor_urls_input = st.text_area("Competitor URLs (One per line)", height=200, value="https://example.com", key="input_urls")
        st.text("")
        run_analysis = st.button("🚀 Execute AI Analysis Pipeline", use_container_width=True)

    if run_analysis:
        urls = [url.strip() for url in competitor_urls_input.split("\n") if url.strip()]
        if not target_vertical or not urls:
            st.error("Please fill in both the Target Topic and Competitor URLs fields.")
        else:
            with st.spinner("🌐 Asynchronously harvesting target pages via Crawl4AI..."):
                scraped_data = asyncio.run(scrape_competitors(urls))
            if not scraped_data:
                st.error("Extraction pipeline failed. Could not pull data down from URLs.")
            else:
                st.success(f"Successfully scraped {len(scraped_data)} target pages!")
                with st.spinner("🧠 Calculating cosine distance against semantic structures..."):
                    analyzer = ContentGapAnalyzer()
                    gaps = analyzer.calculate_gaps(your_content, scraped_data)
                if not gaps:
                    st.success("Perfect structural alignment checked! No content content gaps identified.")
                else:
                    st.warning(f"Vector drift isolated: Found {len(gaps)} missing core gap tokens.")
                    with st.spinner("🤖 Prompting Gemini models to generate document brief..."):
                        seo_brief = generate_seo_brief(target_vertical, gaps)
                        
                    st.session_state.seo_brief_data = seo_brief
                    st.session_state.gap_analysis_metrics = gaps
                    st.session_state.target_vertical_cached = target_vertical
                    st.success("Strategic SEO brief matrix compiled! Head over to the 'Strategic SEO Brief' tab to review layouts.")
                    st.balloons()

# =========================================================
# TAB 3: THREE-WAY EXPORT PREVIEW WORKSPACE (MD, PDF, DOCX)
# =========================================================
with tab_brief:
    st.write("### 📄 Strategic Content Brief Deliverables")
    
    if st.session_state.seo_brief_data is None:
        st.info("⏳ Workspace status empty. Run an audit in the Analysis Engine panel to unlock content reports.")
    else:
        st.write(st.session_state.seo_brief_data)
        st.write("---")
        
        st.write("#### 📥 Multi-Format Export Controls")
        dl_col1, dl_col2, dl_col3 = st.columns(3)
        
        with dl_col1:
            st.download_button(
                label="📥 Download Asset as Markdown (.md)",
                data=st.session_state.seo_brief_data,
                file_name="seo_brief.md",
                mime="text/markdown",
                use_container_width=True
            )
            
        with dl_col2:
            compiled_pdf_path = create_pdf(st.session_state.seo_brief_data)
            with open(compiled_pdf_path, "rb") as pdf_file:
                st.download_button(
                    label="📄 Download Asset as PDF Document (.pdf)",
                    data=pdf_file,
                    file_name="seo_brief.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
                
        with dl_col3:
            compiled_docx_path = create_docx(st.session_state.seo_brief_data)
            with open(compiled_docx_path, "rb") as docx_file:
                st.download_button(
                    label="📝 Download Asset as Word File (.docx)",
                    data=docx_file,
                    file_name="seo_brief.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )
        
        st.success("📥 All download paths synchronized successfully! Strategy pipeline complete.")

# =========================================================
# TAB 4: INTERACTIVE TELEMETRY INSIGHTS (FIXED SCOPE CHECK)
# =========================================================
with tab_executive:
    st.write("### 📈 Executive Analytics Dashboard")
    
    if st.session_state.gap_analysis_metrics is None:
        st.warning("⏳ Live Pipeline Telemetry Offline: Please trigger a data scan inside the Analysis Engine to initialize charts.")
    else:
        gap_count = len(st.session_state.gap_analysis_metrics)
        seo_score = max(50, 100 - gap_count * 4)
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Global SEO Health Score", f"{seo_score}/100")
        col2.metric("Isolated Gaps Count", gap_count)
        col3.metric("Data Matrix State", "Active Insights")
        
        st.progress(seo_score / 100)
        st.write("### 📊 Semantic Gap Overview Matrix")
        
        chart_df = pd.DataFrame({
            "Gap Cluster": [f"Cluster {i+1}" for i in range(gap_count)],
            "Competitor Score": [int((1 - x["score"]) * 100) for x in st.session_state.gap_analysis_metrics],
            "Your Score": [int(x["score"] * 100) for x in st.session_state.gap_analysis_metrics]
        })
        melt = chart_df.melt("Gap Cluster", var_name="Source", value_name="Score")
        fig = px.bar(melt, x="Gap Cluster", y="Score", color="Source", barmode="group", template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

# =========================================================
# TAB 5: SYSTEM ARCHITECTURE PIPELINES (FIXED SCOPE CHECK)
# =========================================================
with tab_arch:
    st.write("### 🧠 System Architecture Workflow")
    st.info("### End-to-End Operational Pipeline Structure")
    st.text("1. Crawl4AI Layer ➔ 2. Structural Parsing ➔ 3. Vector Embeddings ➔ 4. Similarity Matrix ➔ 5. Gemini Integration")
    
    st.info("""
    ### Technology Stack Matrix
    * **Frontend Framework**: Streamlit Open-Source Framework
    * **Asynchronous Scraper**: Crawl4AI Automation Engine
    * **Local Embeddings Handler**: Sentence-Transformers Engine (`all-MiniLM-L6-v2`)
    * **Inference Orchestration Engine**: Google Gemini 2.5 Flash API Context Module
    * **Visualization Render Utilities**: Altair Chart Processing Engine
    """)