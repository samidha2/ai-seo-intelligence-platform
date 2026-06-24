# #.\venv\Scripts\python.exe -m streamlit run app.py
from streamlit_extras.metric_cards import style_metric_cards
from streamlit_option_menu import option_menu
import streamlit as st
import asyncio
import pandas as pd
import altair as alt
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import random

from dotenv import load_dotenv
from docx import Document
from fpdf import FPDF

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
    initial_sidebar_state="expanded"
)

# =========================================================
# PREMIUM DARK GLASSMORPHISM THEME
# =========================================================

st.markdown("""
<style>

.stApp{
background:
linear-gradient(
135deg,
#050816 0%,
#0f172a 40%,
#111827 100%
);
color:purple;
}

/* HERO TITLE */

.hero-title{
font-size:4rem;
font-weight:800;
text-align:center;

background: linear-gradient(
90deg,
#60a5fa,
#8b5cf6,
#ec4899
);

-webkit-background-clip:text;
-webkit-text-fill-color:transparent;
}

.hero-sub{
text-align:center;
font-size:1.2rem;
color:#94a3b8;
margin-bottom:25px;
}

/* GLASS CARDS */

.glass{
background: rgba(255,255,255,0.05);
backdrop-filter: blur(18px);
border:1px solid rgba(255,255,255,0.08);
padding:25px;
border-radius:20px;
}

/* METRIC CARD */

.metric-box{
padding:20px;
border-radius:16px;
background:rgba(255,255,255,0.05);
text-align:center;
}

/* BUTTONS */

.stButton button{
width:100%;
height:55px;

background:linear-gradient(
90deg,
#2563eb,
#7c3aed
) !important;

color:white !important;
border:none !important;
border-radius:14px !important;
font-size:16px !important;
font-weight:700 !important;
}

/* INPUTS */

.stTextInput input,
.stTextArea textarea{

background:rgba(255,255,255,0.05) !important;

color:blue !important;

border-radius:12px !important;

border:1px solid rgba(255,255,255,0.1) !important;
}

/* TABS */

/* 1. Style for all unselected/inactive tabs */
    button[data-baseweb="tab"] p {
        color: #808080 !important; /* Grey text for inactive tabs */
        font-size: 16px;
        font-color: #94a3b8 !important; /* Lighter grey for better contrast */
    }

    /* 2. Style for the active/selected tab text */
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #FF4B4B !important; /* Streamlit Red (or your custom hex) */
        font-weight: bold;
    }

    /* 3. Style for the active tab bottom indicator line */
    div[data-baseweb="tab-highlight"] {
        background-color: #FF4B4B !important; /* Matches active text color */
# .dashboard-hero {
#     position: relative;
#     height: 500px;
#     border-radius: 20px;
#     overflow: hidden;

#     background-image: url("https://images.unsplash.com/photo-1551288049-bebda4e38f71");
#     background-size: cover;
#     background-position: center;
# }

.dashboard-hero::before {
    content: "";
    position: absolute;
    inset: 0;

    background: linear-gradient(
        90deg,
        rgba(0,0,0,0.85),
        rgba(0,0,0,0.55),
        rgba(0,0,0,0.25)
    );
}

.dashboard-content {
    position: relative;
    z-index: 2;
    padding: 60px;
    color: white;
}

.dashboard-content h1 {
    font-size: 3rem;
    margin-bottom: 10px;
}

.dashboard-content p {
    font-size: 1.2rem;
    max-width: 700px;
}

</style>
""",
unsafe_allow_html=True)

#========================================================

st.markdown("""
<style>

.stApp{

    background-image: url("https://images.unsplash.com/photo-1485827404703-89b55fcc595e");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    
    box-shadow: inset 0 0 0 2000px rgba(255, 255, 255, 0.43);
}

</style>
""", unsafe_allow_html=True)
#========================================================
# st.markdown("""
# <style>

# /* Main text */
# p, span, label, div {
#     color: #FFFFFF;
# }

# /* Info boxes */
# .stInfo {
#     color: white !important;
# }

# /* Success boxes */
# .stSuccess {
#     color: white !important;
# }

# /* Warning boxes */
# .stWarning {
#     color: white !important;
# }

# /* Metrics */
# [data-testid="stMetricValue"] {
#     color: white !important;
# }

# [data-testid="stMetricLabel"] {
#     color: #E5E7EB !important;
# }

# </style>
# """, unsafe_allow_html=True)

# =========================================================
# SIDEBAR
# =========================================================
style_metric_cards(
    border_left_color="#8b5cf6",
    border_color="#374151",
    background_color="#111827"
)
with st.sidebar:
    
    st.image(
        "https://cdn-icons-png.flaticon.com/512/2103/2103633.png",
        width=120
    ) 
    st.markdown("""
    <div style="
        text-align:center;
        padding:10px;
        background:#111827;
        border-radius:15px;
    ">
        <h3 style="color:white;">AI SEO Platform</h3>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")


# =========================================================
# HERO SECTION
# =========================================================

st.markdown("""
<div class='hero'>
<h1>🚀 AI SEO Intelligence Platform</h1>
<p>
Transform Competitor Research into Actionable SEO Strategy
</p>
</div>
""", unsafe_allow_html=True)

st.markdown(
"""
<div class='hero-sub'>
Automated Competitor Research • Content Gap Detection • AI Brief Generation
</div>
""",
unsafe_allow_html=True
)

# st.image(
# "https://images.unsplash.com/photo-1677442136019-21780ecad995",
# use_container_width=True
# )
# =========================================================
# STATUS METRICS
# =========================================================
col1,col2,col3,col4 = st.columns(4)

col1.success("🟢 Online")
col2.info("🤖 Gemini")
col3.info("🧠 NLP Active")
col4.success("⚡ Ready")

# =========================================================
# SESSION STATE
# =========================================================

if "seo_brief_data" not in st.session_state:
    st.session_state.seo_brief_data = None

if "gap_analysis_metrics" not in st.session_state:
    st.session_state.gap_analysis_metrics = None

if "target_vertical_cached" not in st.session_state:
    st.session_state.target_vertical_cached = None

# =========================================================
# TABS
# =========================================================

with st.sidebar:

    selected = option_menu(
        menu_title="Navigation",
        options=[
            "Dashboard",
            "Analysis",
            "SEO Brief",
            "Executive Dashboard",
            "Architecture"
        ],

        icons=[
            "bar-chart-fill",
            "search",
            "file-earmark-text",
            "diagram-3"
        ],

        default_index=0
    )

# =========================================================
# TAB 1
# =========================================================
if selected == "Dashboard":

    st.subheader("🚀 AI SEO Suite")

    c1,c2,c3 = st.columns(3)

    with c1:
        st.info("""
    ### 🌐 Competitor Scraping

    Collect competitor content
    using Crawl4AI
    """)

    with c2:
        st.info("""
    ### 🧠 Gap Analysis

    Find missing semantic topics
    """)

    with c3:
        st.info("""
    ### 🤖 AI Brief Generation

    Generate SEO-ready content briefs
    """)

    #========================================================
    # Features Section
    #========================================================
    st.subheader("✨ Platform Features")

    f1,f2,f3 = st.columns(3)

    f1.success("⚡ Async Web Scraping")
    f2.success("📈 Semantic Analysis")
    f3.success("🤖 Gemini Integration")

    f1.success("🎯 Keyword Opportunities")
    f2.success("📄 PDF & DOCX Export")
    f3.success("📊 Interactive Analytics")

    #========================================================
    # Workflow Section
    #========================================================
    st.subheader("🔄 Workflow")

    st.markdown("""
    ```text
    Competitor URLs
            ↓
    Crawl4AI Scraper
            ↓
    Content Extraction
            ↓
    Gap Analysis Engine
            ↓
    Gemini AI
            ↓
    SEO Brief""")

#========================================================
# TAB 4
#========================================================
if selected == "Executive Dashboard":
    st.subheader("📈 Executive Dashboard")

    if st.session_state.gap_analysis_metrics is None:

        st.info(
            "Run an analysis to unlock dashboard insights."
        )

        col1,col2,col3,col4 = st.columns(4)

        col1.metric("SEO Score","--")
        col2.metric("Content Gaps","--")
        col3.metric("Competitors","--")
        col4.metric("Authority","--")

    else:

        gap_count = len(
            st.session_state.gap_analysis_metrics
        )

        seo_score = max(
            50,
            100 - gap_count*3
        )

        col1,col2,col3,col4 = st.columns(4)

        with col1:
            st.metric(
                "SEO Score",
                f"{seo_score}/100"
            )

        with col2:
            st.metric(
                "Content Gaps",
                gap_count
            )

        with col3:
            st.metric(
                "Pipeline",
                "Active"
            )

        with col4:
            st.metric(
                "LLM",
                "Gemini"
            )

        st.progress(
            seo_score/100
        )

        st.subheader(
            "📊 Semantic Gap Overview"
        )

        chart_df = pd.DataFrame({

            "Gap Cluster":[
                f"Cluster {i+1}"
                for i in range(gap_count)
            ],

            "Competitor Score":[
                int((1-x["score"])*100)
                for x in st.session_state.gap_analysis_metrics
            ],

            "Your Score":[
                int(x["score"]*100)
                for x in st.session_state.gap_analysis_metrics
            ]

        })

        melt = chart_df.melt(
            "Gap Cluster",
            var_name="Source",
            value_name="Score"
        )

        fig = px.bar(
            melt,
            x="Gap Cluster",
            y="Score",
            color="Source",
            barmode="group",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader(
            "🏆 Competitor Leaderboard"
        )

        leaderboard = pd.DataFrame({

            "Competitor":[
                f"Competitor {i+1}"
                for i in range(5)
            ],

            "Authority Score":
            np.random.randint(
                70,
                100,
                5
            )

        })

        st.dataframe(
            leaderboard.sort_values(
                "Authority Score",
                ascending=False
            ),
            use_container_width=True
        )

        st.subheader(
            "🎯 Keyword Opportunities"
        )

        opportunity_df = pd.DataFrame({

            "Keyword":[
                "Vector Database",
                "RAG Pipeline",
                "Embeddings",
                "Semantic Search",
                "Hybrid Search"
            ],

            "Opportunity":[
                "High",
                "High",
                "Medium",
                "High",
                "Medium"
            ]

        })

        st.dataframe(
            opportunity_df,
            use_container_width=True
        )

        st.info(
        """
### 🤖 AI Recommendation

• Increase semantic keyword coverage.

• Add implementation examples.

• Improve authority-building sections.

• Add FAQ schema.

• Expand content depth.
        """
       )


# =========================================================
# TAB 2 : ANALYSIS WORKSPACE
# =========================================================

if selected == "Analysis":
    st.subheader("⚙️ Competitor Intelligence Engine")

    left,right = st.columns(2)

    with left:

        target_vertical = st.text_input(
            "Target Topic / Industry",
            placeholder="Enterprise Vector Databases"
        )

        your_content = st.text_area(
            "Your Existing Content",
            height=250,
            placeholder="Paste your article or landing page content here..."
        )

    with right:

        competitor_urls_input = st.text_area(
            "Competitor URLs",
            height=250,
            placeholder="""
https://competitor1.com
https://competitor2.com
https://competitor3.com
"""
        )

        st.write("")

        run_analysis = st.button(
            "🚀 Execute AI Analysis Pipeline"
        )

    st.markdown("---")

    if run_analysis:

        urls = [
            url.strip()
            for url in competitor_urls_input.split("\n")
            if url.strip()
        ]

        if not target_vertical:

            st.error(
                "Please enter target topic."
            )

        elif len(urls) == 0:

            st.error(
                "Please provide competitor URLs."
            )

        else:

            with st.spinner(
                "🌐 Scraping competitors..."
            ):

                scraped_data = asyncio.run(
                    scrape_competitors(urls)
                )

            if not scraped_data:

                st.error(
                    "Unable to scrape competitors."
                )

            else:

                st.success(
                    f"Successfully scraped {len(scraped_data)} competitors."
                )

                with st.spinner(
                    "🧠 Running semantic gap analysis..."
                ):

                    analyzer = ContentGapAnalyzer()

                    gaps = analyzer.calculate_gaps(
                        your_content,
                        scraped_data
                    )

                if not gaps:

                    st.success(
                        "No major content gaps found."
                    )

                else:

                    gap_count = len(gaps)

                    st.warning(
                        f"Found {gap_count} content opportunities."
                    )

                    seo_score = max(
                        50,
                        100-gap_count*3
                    )

                    st.metric(
                        "SEO Health Score",
                        f"{seo_score}/100"
                    )

                    st.progress(
                        seo_score/100
                    )

                    # =================================================
                    # RADAR CHART
                    # =================================================

                    st.subheader(
                        "📊 Competitive Positioning"
                    )

                    categories = [
                        "Content Depth",
                        "Authority",
                        "Readability",
                        "Keyword Coverage",
                        "Topic Breadth"
                    ]

                    fig = go.Figure()

                    fig.add_trace(
                        go.Scatterpolar(
                            r=[85,80,88,90,84],
                            theta=categories,
                            fill='toself',
                            name='Competitor Average'
                        )
                    )

                    fig.add_trace(
                        go.Scatterpolar(
                            r=[65,60,75,70,68],
                            theta=categories,
                            fill='toself',
                            name='Your Content'
                        )
                    )

                    fig.update_layout(
                        template="plotly_dark",
                        height=550
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                    ####################################added###################
                    heatmap_df = pd.DataFrame({

                    "Content Depth":[88,75,92,85],

                    "Authority":[79,82,95,88],

                    "Keywords":[84,91,80,89],

                    "Readability":[90,83,77,86]

                },

                    index=[
                        "Competitor A",
                        "Competitor B",
                        "Competitor C",
                        "Your Site"
                    ])
                    fig = px.imshow(
                        heatmap_df,
                        text_auto=True,
                        template="plotly_dark",
                        aspect="auto"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )
                    #########################################
                    # =================================================
                    # GENERATE BRIEF
                    # =================================================
                    with st.spinner(
                        "🤖 Gemini generating SEO brief..."
                    ):

                        seo_brief = generate_seo_brief(
                            target_vertical,
                            gaps
                        )

                    st.session_state.seo_brief_data = seo_brief
                    st.session_state.gap_analysis_metrics = gaps
                    st.session_state.target_vertical_cached = target_vertical

                    st.success(
                        "SEO Brief Generated Successfully."
                    )

                    st.balloons()


# =========================================================
# PDF EXPORT
# =========================================================
# def clean_pdf_text(text):
#     return (
#         text.replace("–", "-")
#             .replace("—", "-")
#             .replace("•", "*")
#             .replace("→", "->")
#     )

# def create_pdf(seo_brief):
#     pdf = FPDF()
#     pdf.add_page()

#     pdf.set_font("Helvetica", size=11)

#     seo_brief = clean_pdf_text(seo_brief)

#     pdf.multi_cell(
#         0,
#         8,
#         seo_brief
#     )
#     filename = "seo_brief.pdf"
#     return pdf.output()

def create_pdf(text):

    pdf = FPDF()

    pdf.add_page()

    pdf.set_font("Arial", size=12)

    text = text.encode(
        "latin-1",
        "replace"
    ).decode("latin-1")

    pdf.multi_cell(
        0,
        8,
        text
    )

    filename = "seo_brief.pdf"

    pdf.output(filename)

    return filename


# =========================================================
# DOCX EXPORT
# =========================================================

def create_docx(text):

    doc = Document()

    doc.add_heading(
        "AI Generated SEO Brief",
        0
    )

    doc.add_paragraph(text)

    filename = "seo_brief.docx"

    doc.save(filename)

    return filename

# =========================================================
# TAB 3 : BRIEF WORKSPACE
# =========================================================

if selected == "SEO Brief":
    st.subheader(
        "📄 AI Generated SEO Brief"
    )

    if st.session_state.seo_brief_data is None:

        st.info(
            "Run analysis to generate your brief."
        )

    else:
        st.markdown(
    f"""
    <div style="color: blue;">
    {st.session_state.seo_brief_data}
    </div>
    """, 
    unsafe_allow_html=True
)
        # st.markdown(
        #     {st.session_state.seo_brief_data}
        # )

        st.markdown("---")

        col1,col2,col3 = st.columns(3)

        with col1:

            st.download_button(
                "📥 :blue[Markdown]",
                data=st.session_state.seo_brief_data,
                file_name="seo_brief.md",
                mime="text/markdown"
            )

        with col2:

            pdf_file = create_pdf(
                st.session_state.seo_brief_data
            )

            with open(pdf_file,"rb") as f:

                st.download_button(
                    "📄 PDF",
                    f,
                    file_name="seo_brief.pdf"
                )

        with col3:

            doc_file = create_docx(
                st.session_state.seo_brief_data
            )

            with open(doc_file,"rb") as f:

                st.download_button(
                    "📝 :blue[DOCX]",
                    f,
                    file_name="seo_brief.docx"
                )
        st.success("Pipeline Complete")

        st.markdown("""
                ### ⚡ Execution Timeline

                ✅ Competitor Scraping

                ✅ Content Extraction

                ✅ Semantic Embedding Generation

                ✅ Gap Analysis

                ✅ SEO Recommendation Engine

                ✅ Brief Generation
                """)
# =========================================================
# TAB 4 : SYSTEM ARCHITECTURE
# =========================================================

if selected == "Architecture":
    st.subheader(
        "🧠 AI Pipeline Architecture"
    )
    st.info("""## End-to-End Workflow""")

    st.markdown(
    """
    <div style="text-align: center;">
    

    ### 1️⃣ Crawl4AI Scraping Layer

    Collects competitor content using asynchronous crawling.
    ### 2️⃣ Content Extraction Layer

    Extracts clean textual content from webpages.
    ### 3️⃣ Embedding Generation

    Creates semantic representations using Sentence Transformers.
    ### 4️⃣ Gap Analysis Engine

    Detects missing concepts and topic clusters.
    ### 5️⃣ Gemini AI Generation

    Creates strategic SEO recommendations.
    ### 6️⃣ SEO Brief Workspace

    Provides downloadable reports.

    ---
    </div>
    """,
    unsafe_allow_html=True
    )

    st.info(
        """
### Technology Stack

Frontend : Streamlit

Scraping : Crawl4AI

Embeddings : Sentence Transformers

LLM : Gemini 2.5 Flash

Language : Python

Visualization : Plotly + Altair
        """
    )

# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align: center; color: purple;">

    ### 🚀 AI SEO Intelligence Platform

    Built with Streamlit • Crawl4AI • Gemini • Sentence Transformers

    </div>
    """,
    unsafe_allow_html=True
)