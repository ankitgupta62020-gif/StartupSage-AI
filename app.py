import streamlit as st
import os
import sys
import time
from datetime import datetime
from dotenv import load_dotenv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

# Add workspace directory to python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Load env variables
load_dotenv()

from database.db_manager import DBManager
from agents.orchestrator import AgentOrchestrator
from agents.report_generator import ReportGeneratorAgent
from ui.styles import get_custom_css
from ui.components import (
    render_metric_card, render_swot_grid, 
    render_competitor_table, render_costs_breakdown
)
from utils.logger import setup_logger
from utils.helpers import format_currency

logger = setup_logger("app")

# Page Configuration
st.set_page_config(
    page_title="StartupSage AI — Validate Your Venture",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Database Manager
if "db" not in st.session_state:
    st.session_state.db = DBManager()

db = st.session_state.db

# Initialize Session State Variables
state_defaults = {
    "authenticated": False,
    "username": None,
    "current_analysis": None,
    "current_analysis_id": None,
    "chat_messages": [],
    "theme": "dark",
    "api_key": os.getenv("GEMINI_API_KEY", ""),
    "validation_progress": 0.0,
    "validation_status": ""
}

for key, val in state_defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

# Inject Theme Custom CSS
st.markdown(get_custom_css(st.session_state.theme), unsafe_allow_html=True)

# Callback for Agent Progress Updates
def orchestrator_progress_callback(val: float, status_msg: str):
    st.session_state.validation_progress = val
    st.session_state.validation_status = status_msg

# --- SIDEBAR NAVIGATION ---
with st.sidebar:
    st.markdown('<div class="app-title" style="font-size: 2.2rem; margin-top:-20px;">StartupSage AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="app-subtitle" style="font-size: 0.95rem; margin-bottom: 1rem;">Decentralized Strategic Intelligence</div>', unsafe_allow_html=True)
    
    # Theme Toggle
    theme_col1, theme_col2 = st.columns([2, 1])
    with theme_col1:
        st.write("Active Theme:")
    with theme_col2:
        if st.checkbox("☀️ Light", value=(st.session_state.theme == "light")):
            if st.session_state.theme != "light":
                st.session_state.theme = "light"
                st.rerun()
        else:
            if st.session_state.theme != "dark":
                st.session_state.theme = "dark"
                st.rerun()
                
    st.markdown("---")
    
    # API Key Configuration
    st.subheader("🔑 Gemini API Settings")
    api_key_input = st.text_input(
        "Enter Google Gemini API Key:",
        value=st.session_state.api_key,
        type="password",
        help="Acquire an API key from Google AI Studio. Required to run validation agents."
    )
    if api_key_input != st.session_state.api_key:
        st.session_state.api_key = api_key_input
        
    st.markdown("---")

    # User Authentication UI
    if not st.session_state.authenticated:
        st.subheader("👤 User Authentication")
        auth_mode = st.tabs(["Login", "Sign Up"])
        
        # Login Tab
        with auth_mode[0]:
            login_user = st.text_input("Username:", key="login_user_input")
            login_pass = st.text_input("Password:", type="password", key="login_pass_input")
            if st.button("Sign In", use_container_width=True):
                if db.verify_user(login_user, login_pass):
                    st.session_state.authenticated = True
                    st.session_state.username = login_user.lower()
                    st.success(f"Welcome back, {login_user}!")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Invalid credentials. Please try again.")
                    
        # Sign Up Tab
        with auth_mode[1]:
            reg_user = st.text_input("Choose Username:", key="reg_user_input")
            reg_pass = st.text_input("Choose Password:", type="password", key="reg_pass_input")
            reg_pass_confirm = st.text_input("Confirm Password:", type="password", key="reg_pass_confirm_input")
            if st.button("Create Account", use_container_width=True):
                if not reg_user or not reg_pass:
                    st.warning("Please fill in all fields.")
                elif reg_pass != reg_pass_confirm:
                    st.error("Passwords do not match.")
                else:
                    if db.register_user(reg_user, reg_pass):
                        st.success("Account registered! Please sign in.")
                    else:
                        st.error("Username is already taken.")
    else:
        st.markdown(f"👨‍💻 **Logged in as:** `{st.session_state.username}`")
        if st.button("Sign Out", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.username = None
            st.session_state.current_analysis = None
            st.session_state.current_analysis_id = None
            st.session_state.chat_messages = []
            st.rerun()
            
        st.markdown("---")
        
        # Analysis History
        st.subheader("📂 Previous Analyses")
        analyses = db.get_user_analyses(st.session_state.username)
        if analyses:
            for item in analyses:
                title = item["title"]
                created = datetime.strptime(item["created_at"], "%Y-%m-%d %H:%M:%S").strftime("%b %d, %H:%M")
                btn_label = f"📁 {title} ({created})"
                if st.button(btn_label, key=f"hist_{item['id']}", use_container_width=True):
                    # Load from database
                    full_analysis = db.get_analysis(item["id"])
                    if full_analysis:
                        st.session_state.current_analysis = full_analysis
                        st.session_state.current_analysis_id = item["id"]
                        # Load chat history
                        st.session_state.chat_messages = db.get_chat_history(item["id"])
                        st.rerun()
        else:
            st.info("No saved validations found. Start a new analysis!")

# --- MAIN PAGE DISPLAY ---

# Welcome Screen (Not Authenticated)
if not st.session_state.authenticated:
    col1, col2 = st.columns([3, 2])
    with col1:
        st.markdown('<div class="app-title">StartupSage AI</div>', unsafe_allow_html=True)
        st.markdown('<div class="app-subtitle">Your Autonomous Multi-Agent Startup Validator & Strategic Growth Engine.</div>', unsafe_allow_html=True)
        
        st.markdown("""
        ### Validate Ideas, Estimate Markets & Optimize Strategy in Seconds.
        StartupSage AI coordinates a specialist squad of AI agents that dissects your startup ideas like professional venture consultants.
        
        **How it works:**
        1. **Market Research Agent**: Queries live web data to determine customer interest, trends, and estimates target TAM, SAM, SOM ranges.
        2. **Competitor Evaluation Agent**: Compares you against current alternatives, mapping out strengths, pricing, and structural gaps.
        3. **SWOT Synthesizer Agent**: Aggregates internal and external vectors into a comprehensive SWOT matrix and strategic TOWS action lines.
        4. **Financial Forecaster Agent**: Creates startup budget lists, 3-year cash flow projections, and profiles security risk scoring.
        5. **Product Strategy Agent**: Details minimum viable product (MVP) priorities, unique selling propositions (USPs), and growth hacks.
        6. **Report Generation Agent**: Formulates a formal PDF business brief with charts and data tables ready for immediate sharing.
        
        ---
        ##### 🔒 Login or Sign Up in the Sidebar to get started!
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown("<br/><br/>", unsafe_allow_html=True)
        st.markdown("""
        <div class="sage-card" style="text-align: center; padding: 40px 20px;">
            <div style="font-size: 4rem;">🧠🔮💹</div>
            <h3 style="font-family:'Outfit'; margin-top:20px;">Multi-Agent Validation</h3>
            <p class="card-content">
                Harness specialized agents that search the web, execute arithmetic calculations, model risks, and output executive grade business reports.
            </p>
        </div>
        """, unsafe_allow_html=True)

# Main Dashboard Interface (Authenticated)
else:
    if not st.session_state.current_analysis:
        st.markdown('<div class="app-title">New Idea Validation</div>', unsafe_allow_html=True)
        st.markdown('<div class="app-subtitle">Enter details below to launch the validation pipeline.</div>', unsafe_allow_html=True)
        
        # Check API Key
        if not st.session_state.api_key:
            st.warning("⚠️ A Gemini API Key is required. Please paste it in the sidebar API Settings panel.")
            st.stop()
            
        with st.form("validation_form"):
            idea = st.text_area(
                "💡 Startup Concept / Product Idea:",
                placeholder="Example: An AI-powered scheduling assistant for dental clinics that automates appointment reminders and checks insurance eligibility.",
                help="Explain clearly what your business does, how it solves problems, and what technology it uses."
            )
            
            col1, col2 = st.columns(2)
            with col1:
                industry = st.text_input("📁 Industry Verticals:", placeholder="e.g. Healthcare Tech, SaaS, FinTech, E-commerce")
                market = st.text_input("🌍 Target Market / Country:", placeholder="e.g. United States, Germany, India")
            with col2:
                audience = st.text_input("🎯 Target Audience:", placeholder="e.g. Independent dental practitioners, small clinic owners")
                budget = st.number_input("💰 Launch Budget ($ or local equivalent):", min_value=1000, value=25000, step=1000)
                
            goals = st.text_area(
                "🚀 Core Business Goals:",
                placeholder="Example: Reach 100 paid clinics within 12 months, achieve profitability by year 2, and establish a proprietary integration moat.",
                help="What does success look like for this startup?"
            )
            
            submit_btn = st.form_submit_button("Launch Advisor Agents ⚡")
            
            if submit_btn:
                if not idea or not industry or not market or not audience or not goals:
                    st.error("Please fill in all inputs before launching the agents.")
                else:
                    progress_placeholder = st.empty()
                    status_placeholder = st.empty()
                    
                    # Update status
                    st.session_state.validation_progress = 0.0
                    st.session_state.validation_status = "Spinning up agent network..."
                    
                    # Create progress container
                    with progress_placeholder.container():
                        progress_bar = st.progress(0.0)
                        
                    # Target Callback updates Streamlit UI
                    def progress_cb(val: float, status_msg: str):
                        progress_bar.progress(val)
                        status_placeholder.markdown(f"""
                        <div class="agent-status-box">
                            <div style="font-size: 1.25rem;">🤖</div>
                            <div>
                                <div style="font-weight: 600; color: #4f46e5;">{status_msg}</div>
                                <div style="font-size: 0.8rem; color:#94a3b8;">Processing Agent State Engine</div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                    # Execute orchestrator
                    orchestrator = AgentOrchestrator(st.session_state.api_key)
                    inputs = {
                        "startup_idea": idea,
                        "target_audience": audience,
                        "industry": industry,
                        "market": market,
                        "budget": budget,
                        "business_goals": goals
                    }
                    
                    result_state = orchestrator.run_validation(inputs, progress_callback=progress_cb)
                    
                    if result_state.get("status") == "Success":
                        # Generate PDF Report
                        progress_cb(0.95, "Generating high-quality PDF business reports...")
                        
                        # Generate a mock unique analysis ID to save charts
                        temp_id = int(time.time())
                        report_agent = ReportGeneratorAgent()
                        pdf_path = report_agent.build_pdf(temp_id, result_state)
                        
                        # Save to database
                        analysis_id = db.save_analysis(
                            username=st.session_state.username,
                            title=f"{industry} Validator",
                            idea_details=inputs,
                            market_research=result_state["market_research"],
                            competitor_analysis=result_state["competitor_analysis"],
                            swot_analysis=result_state["swot_analysis"],
                            financial_insights=result_state["financial_insights"],
                            innovation_suggestions=result_state["innovation_suggestions"],
                            pdf_path=pdf_path
                        )
                        
                        if analysis_id:
                            # Load completed report
                            st.session_state.current_analysis = db.get_analysis(analysis_id)
                            st.session_state.current_analysis_id = analysis_id
                            st.session_state.chat_messages = []
                            st.success("Validation completed! Opening report dashboard.")
                            time.sleep(1.5)
                            st.rerun()
                        else:
                            st.error("Failed to save report to database.")
                    else:
                        st.error(f"Validation Pipeline Failed: {result_state.get('status')}")
                        
                    # Clear placeholders
                    progress_placeholder.empty()
                    status_placeholder.empty()
                    
    # Display Existing / Completed Analysis Dashboard
    else:
        analysis = st.session_state.current_analysis
        inputs = analysis["idea_details"]
        market_data = analysis["market_research"]
        competitor_data = analysis["competitor_analysis"]
        swot_data = analysis["swot_analysis"]
        financials = analysis["financial_insights"]
        innovations = analysis["innovation_suggestions"]
        currency = market_data.get("currency_symbol", "$")
        
        # Dashboard Toolbar
        tool_col1, tool_col2 = st.columns([3, 1])
        with tool_col1:
            st.markdown(f'<div class="app-title" style="font-size:2.5rem;">{analysis["title"]}</div>', unsafe_allow_html=True)
            st.markdown(f"<div style='margin-bottom:20px; color:#94a3b8;'>Concept: <i>\"{inputs.get('startup_idea')}\"</i></div>", unsafe_allow_html=True)
        with tool_col2:
            st.markdown("<br/>", unsafe_allow_html=True)
            t_col1, t_col2 = st.columns(2)
            with t_col1:
                # PDF Download button
                pdf_path = analysis.get("pdf_path")
                if pdf_path and os.path.exists(pdf_path):
                    with open(pdf_path, "rb") as f:
                        st.download_button(
                            label="📥 PDF",
                            data=f,
                            file_name=f"startupsage_report_{analysis['id']}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.button("📥 PDF", disabled=True, use_container_width=True)
            with t_col2:
                if st.button("🔄 New", use_container_width=True):
                    st.session_state.current_analysis = None
                    st.session_state.current_analysis_id = None
                    st.session_state.chat_messages = []
                    st.rerun()

        # Tabs Layout
        tabs = st.tabs([
            "📊 Market Analysis", 
            "⚔️ Competitor Matrix", 
            "📝 SWOT Matrix", 
            "📈 Financial Model", 
            "💡 Innovation", 
            "💬 Advisor Chat"
        ])
        
        # 1. MARKET RESEARCH TAB
        with tabs[0]:
            st.subheader("Market Demand & Sizing Analysis")
            st.write(market_data.get("market_demand_summary", ""))
            
            # Metrics Row
            m_col1, m_col2, m_col3 = st.columns(3)
            with m_col1:
                render_metric_card(
                    "Total Addressable Market (TAM)",
                    format_currency(market_data.get("tam", 0), currency),
                    "Full revenue potential if 100% market share is captured.",
                    "🌐"
                )
            with m_col2:
                render_metric_card(
                    "Serviceable Addressable Market (SAM)",
                    format_currency(market_data.get("sam", 0), currency),
                    "Market segment reachable by your specific business model.",
                    "🎯"
                )
            with m_col3:
                render_metric_card(
                    "Serviceable Obtainable Market (SOM)",
                    format_currency(market_data.get("som", 0), currency),
                    "Realistic target revenue capture within 3 years.",
                    "📈"
                )
                
            st.markdown("---")
            
            col_l, col_r = st.columns([1, 1])
            with col_l:
                st.subheader("Market Dynamics")
                st.markdown("##### 🚀 Growth Drivers")
                for item in market_data.get("growth_drivers", []):
                    st.markdown(f"- {item}")
                    
                st.markdown("##### 📈 Strategic Market Trends")
                for item in market_data.get("market_trends", []):
                    st.markdown(f"- {item}")
            with col_r:
                # Render opportunity sizing bar chart from files or generate on fly
                st.subheader("Sizing Visualization")
                fig, ax = plt.subplots(figsize=(6, 3.5))
                # Set transparent or styled backgrounds
                fig.patch.set_facecolor('none')
                ax.set_facecolor('none')
                
                labels = ['SOM', 'SAM', 'TAM']
                vals = [market_data.get("som", 0), market_data.get("sam", 0), market_data.get("tam", 0)]
                bars = ax.barh(labels, vals, color=['#10b981', '#4f46e5', '#1e293b'])
                
                ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, p: f"{currency}{x:,.0f}"))
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                ax.spines['left'].set_color('#94a3b8')
                ax.spines['bottom'].set_color('#94a3b8')
                ax.tick_params(colors='#94a3b8', labelsize=8)
                
                for bar in bars:
                    width = bar.get_width()
                    if width > 0:
                        ax.text(width, bar.get_y() + bar.get_height()/2, f' {currency}{width:,.0f}',
                                va='center', ha='left', fontsize=8, fontweight='bold', color='#94a3b8')
                
                st.pyplot(fig)
                st.caption("TAM vs SAM vs SOM Sizing comparison chart.")
                
            st.markdown("---")
            st.subheader("Sizing Methodology")
            st.write(market_data.get("market_size_explanation", ""))
            
        # 2. COMPETITOR ANALYSIS TAB
        with tabs[1]:
            st.subheader("Competitor Profiling Matrix")
            st.write("Specialist competitor agents extracted this information comparing your concept directly with the current market leaders:")
            
            render_competitor_table(competitor_data.get("competitors", []))
            
            st.markdown("---")
            
            col_l, col_r = st.columns(2)
            with col_l:
                st.subheader("Market Gaps Identified")
                for item in competitor_data.get("gaps_identified", []):
                    st.write(f"⚠️ {item}")
            with col_r:
                st.subheader("Positioning Advice")
                st.write(competitor_data.get("market_positioning_strategy", ""))
                
        # 3. SWOT & TOWS TAB
        with tabs[2]:
            st.subheader("SWOT Matrix & Strategic Actions")
            render_swot_grid(swot_data)
            
            st.markdown("---")
            st.subheader("Actionable SWOT (TOWS Strategy Matrix)")
            
            plan = swot_data.get("strategic_action_plan", {})
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("##### 🚀 Strength-Opportunity (SO) Strategies")
                st.caption("Leveraging internal strengths to maximize external opportunities.")
                for s in plan.get("so_strategies", []):
                    st.info(s)
                    
                st.markdown("##### 🛡️ Strength-Threat (ST) Strategies")
                st.caption("Using internal strengths to neutralize external threats.")
                for s in plan.get("st_strategies", []):
                    st.warning(s)
            with col_b:
                st.markdown("##### 🔧 Weakness-Opportunity (WO) Strategies")
                st.caption("Overcoming internal limitations by capitalizing on opportunities.")
                for s in plan.get("wo_strategies", []):
                    st.success(s)
                    
                st.markdown("##### 🛑 Weakness-Threat (WT) Strategies")
                st.caption("Defensive maneuvers to minimize weaknesses and bypass threats.")
                for s in plan.get("wt_strategies", []):
                    st.error(s)
                    
        # 4. FINANCIAL ESTIMATES TAB
        with tabs[3]:
            st.subheader("Launch Costs & Cash Projections")
            
            col_l, col_r = st.columns([1, 1.2])
            with col_l:
                st.markdown("##### Capital Allocation Plan")
                render_costs_breakdown(financials.get("startup_costs", []), currency)
                
                st.markdown("---")
                st.markdown("##### Break-Even Targets")
                be = financials.get("break_even", {})
                st.write(f"⏳ **Months to Profitability:** `{be.get('months_to_breakeven', 'N/A')} months` after launch.")
                st.write(f"👥 **Customer Volume Required:** `{be.get('target_units_or_customers', 'N/A')} units/clients`")
                st.write(f"🏷️ **Pricing Target:** `{be.get('pricing_assumption', 'N/A')}`")
                st.write(f"🔥 **Estimated Monthly Burn Rate:** `{format_currency(be.get('monthly_burn_rate', 0.0), currency)}/month` during MVP build.")
            with col_r:
                st.markdown("##### 3-Year Income Growth Forecast")
                # Plot projections
                projs = financials.get("projections", [])
                if projs:
                    years = [p.get("year", "") for p in projs]
                    revenues = [p.get("revenue", 0.0) for p in projs]
                    profits = [p.get("net_profit", 0.0) for p in projs]
                    
                    fig, ax = plt.subplots(figsize=(6, 4.2))
                    fig.patch.set_facecolor('none')
                    ax.set_facecolor('none')
                    
                    x = range(len(years))
                    width = 0.3
                    
                    ax.bar([i - width/2 for i in x], revenues, width, label='Projected Revenue', color='#4f46e5')
                    ax.bar([i + width/2 for i in x], profits, width, label='Net Profit Margin', color='#10b981')
                    
                    ax.set_xticks(x)
                    ax.set_xticklabels(years, fontsize=8, color='#94a3b8')
                    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, p: f"{currency}{x:,.0f}"))
                    ax.spines['top'].set_visible(False)
                    ax.spines['right'].set_visible(False)
                    ax.spines['left'].set_color('#94a3b8')
                    ax.spines['bottom'].set_color('#94a3b8')
                    ax.tick_params(colors='#94a3b8', labelsize=8)
                    ax.legend(frameon=False, fontsize=8, loc='upper left', labelcolor='#94a3b8')
                    
                    st.pyplot(fig)
                    
            st.markdown("---")
            st.subheader("Risk Score Assessment")
            
            col_rl, col_rr = st.columns([1.2, 1])
            with col_rl:
                for idx, r in enumerate(financials.get("risks", [])):
                    impact = r.get("impact_score", 3)
                    likelihood = r.get("likelihood_score", 3)
                    total_risk = impact * likelihood
                    
                    color = "red" if total_risk >= 12 else ("orange" if total_risk >= 6 else "green")
                    st.markdown(f"""
                    📄 **{r.get('factor')}** <span style="color:{color}; font-weight:bold;">[Risk Score: {total_risk}/25]</span><br/>
                    <i>Mitigation Plan:</i> {r.get('mitigation')}<br/>
                    """, unsafe_allow_html=True)
                    
            with col_rr:
                # Plot Risk Scatter Grid
                risks = financials.get("risks", [])
                if risks:
                    factors = [r.get("factor", "")[:12] + "..." if len(r.get("factor", "")) > 12 else r.get("factor", "") for r in risks]
                    impacts = [r.get("impact_score", 3) for r in risks]
                    likelihoods = [r.get("likelihood_score", 3) for r in risks]
                    
                    fig, ax = plt.subplots(figsize=(5, 3.5))
                    fig.patch.set_facecolor('none')
                    ax.set_facecolor('none')
                    
                    ax.axhspan(1, 3, 1, 3, color='#e6f4ea', alpha=0.3, zorder=0) # Low (Green)
                    ax.axhspan(3, 5, 3, 5, color='#fce8e6', alpha=0.3, zorder=0) # High (Red)
                    
                    ax.scatter(likelihoods, impacts, s=120, c='#ef4444', edgecolors='#b91c1c', zorder=3)
                    for i, txt in enumerate(factors):
                        ax.annotate(f" {txt}", (likelihoods[i], impacts[i]), fontsize=7, color='#94a3b8', zorder=4)
                        
                    ax.set_xlim(0.5, 5.5)
                    ax.set_ylim(0.5, 5.5)
                    ax.set_xlabel("Likelihood (1-5)", fontsize=8, color='#94a3b8')
                    ax.set_ylabel("Impact (1-5)", fontsize=8, color='#94a3b8')
                    ax.spines['top'].set_visible(False)
                    ax.spines['right'].set_visible(False)
                    ax.spines['left'].set_color('#94a3b8')
                    ax.spines['bottom'].set_color('#94a3b8')
                    ax.tick_params(colors='#94a3b8', labelsize=8)
                    st.pyplot(fig)
                    
        # 5. INNOVATION TAB
        with tabs[4]:
            st.subheader("Differentiating Value Proposition")
            
            col_l, col_r = st.columns(2)
            with col_l:
                st.markdown("""
                <div class="sage-card">
                    <div class="card-title">🎯 Value Proposition</div>
                    <div class="card-content">
                """, unsafe_allow_html=True)
                st.write(innovations.get("value_proposition", ""))
                st.markdown("</div></div>", unsafe_allow_html=True)
            with col_r:
                st.markdown("""
                <div class="sage-card">
                    <div class="card-title">✨ Unique Selling Proposition (USP)</div>
                    <div class="card-content">
                """, unsafe_allow_html=True)
                st.write(innovations.get("unique_selling_proposition", ""))
                st.markdown("</div></div>", unsafe_allow_html=True)
                
            st.markdown("---")
            st.subheader("MVP Feature Priorities")
            
            # Feature Priority Table
            feat_data = []
            for f in innovations.get("mvp_features", []):
                feat_data.append({
                    "MVP Module": f.get("feature", "N/A"),
                    "Purpose & Value": f.get("description", "N/A"),
                    "Priority": f.get("priority", "Medium")
                })
            
            df_feat = pd.DataFrame(feat_data)
            st.dataframe(df_feat, use_container_width=True, hide_index=True)
            
            st.markdown("---")
            col_gl, col_gr = st.columns(2)
            with col_gl:
                st.subheader("Low-Cost Growth Hacks")
                for gh in innovations.get("growth_hacks", []):
                    st.markdown(f"- 🚀 {gh}")
            with col_gr:
                st.subheader("Future Expansion Roadmap")
                for exp in innovations.get("future_expansion_ideas", []):
                    st.markdown(f"- 🔮 {exp}")
                    
        # 6. SAGE INTERACTIVE CHAT TAB
        with tabs[5]:
            st.subheader("💬 Consult with the Startup Sage Advisor")
            st.write("Ask questions about this specific idea, request changes to business strategies, or ask for operational advice based on the validation report.")
            
            # Display chat message history
            for msg in st.session_state.chat_messages:
                with st.chat_message(msg["sender"]):
                    st.write(msg["message"])
                    
            # User chat input
            user_msg = st.chat_input("Ask a follow up question...")
            
            if user_msg:
                # Add to UI and state immediately
                with st.chat_message("user"):
                    st.write(user_msg)
                    
                st.session_state.chat_messages.append({"sender": "user", "message": user_msg})
                # Save to database
                db.save_chat_message(st.session_state.current_analysis_id, "user", user_msg)
                
                # Run Gemini response agent
                with st.spinner("Consulting advisor..."):
                    import google.generativeai as genai
                    genai.configure(api_key=st.session_state.api_key)
                    model = genai.GenerativeModel("gemini-1.5-flash")
                    
                    # Construct message prompt including full context
                    chat_context = f"""
You are "Startup Sage", an elite venture advisor AI. 
A user has validated a startup concept, and you are conducting a follow-up consultation.

STARTUP CONCEPT DETAILS:
{inputs}

VALIDATION RESULTS SUMMARY:
- Market demand summary: {market_data.get('market_demand_summary')}
- Market sizing: TAM={currency}{market_data.get('tam')}, SAM={currency}{market_data.get('sam')}, SOM={currency}{market_data.get('som')}
- Competitive positioning advice: {competitor_data.get('market_positioning_strategy')}
- Value proposition: {innovations.get('value_proposition')}
- MVP feature list: {[f.get('feature') for f in innovations.get('mvp_features', [])]}
- Financial break-even: {financials.get('break_even', {}).get('months_to_breakeven')} months

PREVIOUS CHAT MESSAGES IN THIS SESSION:
{[f"{m['sender']}: {m['message']}" for m in st.session_state.chat_messages[:-1]]}

USER QUESTION:
"{user_msg}"

Provide an insightful, strategic, and professional response answering their question directly. Reference details from the validation report above where applicable. Keep the tone helpful, direct, and constructive.
"""
                    try:
                        response = model.generate_content(chat_context)
                        reply = response.text
                    except Exception as e:
                        logger.error(f"Chat agent query failed: {e}")
                        reply = "I apologize, but I encountered a connection issue consulting my advisor databases. Please check your Gemini API key or try again."
                        
                with st.chat_message("assistant"):
                    st.write(reply)
                    
                st.session_state.chat_messages.append({"sender": "assistant", "message": reply})
                # Save response
                db.save_chat_message(st.session_state.current_analysis_id, "assistant", reply)
                st.rerun()
