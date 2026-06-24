import streamlit as st
import pandas as pd
from typing import Dict, Any, List
from ui.styles import get_gradient_badge
from utils.helpers import format_currency

def render_metric_card(title: str, value: str, description: str, icon: str = "⚡"):
    """Renders a styled card with a title, main metric value, and description."""
    st.markdown(f"""
    <div class="sage-card">
        <div class="card-title">
            <span>{icon}</span> {title}
        </div>
        <div style="font-family: 'Outfit', sans-serif; font-size: 2.2rem; font-weight: 700; color: #4f46e5; margin: 10px 0;">
            {value}
        </div>
        <div class="card-content" style="font-size: 0.85rem;">
            {description}
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_swot_grid(swot: Dict[str, List[str]]):
    """Renders SWOT analysis categories in a responsive 2x2 grid layout."""
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="sage-card" style="border-left: 5px solid #10b981; background: rgba(16, 185, 129, 0.05);">
            <div class="card-title" style="color: #10b981;">💪 Strengths (Internal)</div>
            <div class="card-content">
        """, unsafe_allow_html=True)
        for s in swot.get("strengths", []):
            st.write(f"• {s}")
        st.markdown("</div></div>", unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="sage-card" style="border-left: 5px solid #ef4444; background: rgba(239, 68, 68, 0.05);">
            <div class="card-title" style="color: #ef4444;">⚠️ Weaknesses (Internal)</div>
            <div class="card-content">
        """, unsafe_allow_html=True)
        for w in swot.get("weaknesses", []):
            st.write(f"• {w}")
        st.markdown("</div></div>", unsafe_allow_html=True)

    col3, col4 = st.columns(2)
    with col3:
        st.markdown("""
        <div class="sage-card" style="border-left: 5px solid #3b82f6; background: rgba(59, 130, 246, 0.05);">
            <div class="card-title" style="color: #3b82f6;">🚀 Opportunities (External)</div>
            <div class="card-content">
        """, unsafe_allow_html=True)
        for o in swot.get("opportunities", []):
            st.write(f"• {o}")
        st.markdown("</div></div>", unsafe_allow_html=True)

    with col4:
        st.markdown("""
        <div class="sage-card" style="border-left: 5px solid #f59e0b; background: rgba(245, 158, 11, 0.05);">
            <div class="card-title" style="color: #f59e0b;">🔥 Threats (External)</div>
            <div class="card-content">
        """, unsafe_allow_html=True)
        for t in swot.get("threats", []):
            st.write(f"• {t}")
        st.markdown("</div></div>", unsafe_allow_html=True)

def render_competitor_table(competitors: List[Dict[str, Any]]):
    """Renders competitor comparison tables with native Streamlit DataFrames."""
    if not competitors:
        st.info("No competitor profiles available.")
        return

    data = []
    for c in competitors:
        data.append({
            "Competitor": c.get("name", "N/A"),
            "Core Offerings": c.get("features", "N/A"),
            "Strengths": c.get("strengths", "N/A"),
            "Weaknesses": c.get("weaknesses", "N/A"),
            "Pricing Model": c.get("pricing", "N/A"),
            "Positioning": c.get("market_position", "Challenger")
        })
        
    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True, hide_index=True)

def render_costs_breakdown(costs: List[Dict[str, Any]], currency_symbol: str = "$"):
    """Displays startup allocation categories as a clean DataFrame breakdown with a total sum."""
    if not costs:
        st.info("No cost allocations available.")
        return

    data = []
    total = 0.0
    for item in costs:
        amount = item.get("amount", 0.0)
        total += amount
        data.append({
            "Cost Category": item.get("category", "N/A"),
            "Allocated Budget": f"{currency_symbol}{amount:,.2f}".replace(".00", "")
        })
        
    data.append({
        "Cost Category": "TOTAL STARTUP COST",
        "Allocated Budget": f"{currency_symbol}{total:,.2f}".replace(".00", "")
    })
    
    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True, hide_index=True)
