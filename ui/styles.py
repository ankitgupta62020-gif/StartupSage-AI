def get_custom_css(theme: str = "dark") -> str:
    """Returns custom CSS to style the Streamlit app.
    
    Includes Google Font (Outfit & Inter), Glassmorphic Cards, 
    Gradient Headers, Sidebar modifications, and Micro-animations.
    """
    # Color Palettes
    if theme == "dark":
        bg_color = "#0b0f19"
        card_bg = "rgba(30, 41, 59, 0.4)"
        card_border = "rgba(255, 255, 255, 0.05)"
        text_primary = "#f8fafc"
        text_secondary = "#94a3b8"
        shadow_color = "rgba(0, 0, 0, 0.3)"
        sidebar_bg = "#0f172a"
        accent_gradient = "linear-gradient(135deg, #4f46e5, #8b5cf6, #ec4899)"
    else:
        bg_color = "#f8fafc"
        card_bg = "rgba(255, 255, 255, 0.7)"
        card_border = "rgba(0, 0, 0, 0.05)"
        text_primary = "#0f172a"
        text_secondary = "#475569"
        shadow_color = "rgba(0, 0, 0, 0.05)"
        sidebar_bg = "#ffffff"
        accent_gradient = "linear-gradient(135deg, #4f46e5, #3b82f6, #06b6d4)"

    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600&display=swap');
    
    /* Main body changes */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
        font-family: 'Inter', sans-serif;
        background-color: {bg_color} !important;
        color: {text_primary} !important;
    }}
    
    /* Sidebar modifications */
    [data-testid="stSidebar"] {{
        background-color: {sidebar_bg} !important;
        border-right: 1px solid {card_border};
    }}
    
    /* Premium Title styling */
    .app-title {{
        font-family: 'Outfit', sans-serif;
        font-weight: 800;
        background: {accent_gradient};
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        margin-bottom: 0.2rem;
        text-align: left;
        letter-spacing: -0.05rem;
    }}
    
    .app-subtitle {{
        font-family: 'Inter', sans-serif;
        color: {text_secondary};
        font-size: 1.1rem;
        margin-bottom: 2rem;
        font-weight: 300;
    }}

    /* Card styling */
    .sage-card {{
        background: {card_bg};
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid {card_border};
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 10px 30px -10px {shadow_color};
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }}
    
    .sage-card:hover {{
        transform: translateY(-4px);
        box-shadow: 0 20px 40px -15px {shadow_color};
        border-color: rgba(79, 70, 229, 0.4);
    }}
    
    .card-title {{
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        font-size: 1.25rem;
        color: {text_primary};
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
    }}
    
    .card-content {{
        color: {text_secondary};
        font-size: 0.95rem;
        line-height: 1.6;
    }}
    
    /* Metrics container */
    .metrics-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 16px;
        margin-top: 15px;
    }}
    
    .metric-item {{
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid {card_border};
        border-radius: 12px;
        padding: 16px;
        text-align: center;
    }}
    
    .metric-label {{
        font-size: 0.8rem;
        text-transform: uppercase;
        color: {text_secondary};
        letter-spacing: 0.05rem;
        margin-bottom: 6px;
    }}
    
    .metric-value {{
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        font-size: 1.5rem;
        color: #4f46e5;
    }}
    
    /* Custom status loader */
    .agent-status-box {{
        padding: 12px 18px;
        border-radius: 10px;
        background: rgba(79, 70, 229, 0.1);
        border: 1px solid rgba(79, 70, 229, 0.2);
        margin: 10px 0;
        display: flex;
        align-items: center;
        gap: 12px;
        animation: pulse 2s infinite ease-in-out;
    }}
    
    @keyframes pulse {{
        0% {{ opacity: 0.6; }}
        50% {{ opacity: 1; }}
        100% {{ opacity: 0.6; }}
    }}
    
    /* Custom input forms */
    div[data-testid="stForm"] {{
        background: {card_bg};
        border: 1px solid {card_border};
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 10px 30px -10px {shadow_color};
    }}
    
    /* Styled buttons */
    .stButton>button {{
        background: {accent_gradient} !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        font-family: 'Outfit', sans-serif !important;
        transition: all 0.2s ease-in-out !important;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.2) !important;
    }}
    
    .stButton>button:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(79, 70, 229, 0.4) !important;
    }}
    
    /* Tab Styling */
    button[data-baseweb="tab"] {{
        font-family: 'Outfit', sans-serif !important;
        font-size: 1.05rem !important;
        font-weight: 500 !important;
        color: {text_secondary} !important;
        padding: 12px 16px !important;
    }}
    
    button[aria-selected="true"] {{
        color: #4f46e5 !important;
        font-weight: 600 !important;
    }}
    
    /* Scrollbar */
    ::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}
    ::-webkit-scrollbar-track {{
        background: {bg_color};
    }}
    ::-webkit-scrollbar-thumb {{
        background: {text_secondary};
        border-radius: 4px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: #4f46e5;
    }}
    </style>
    """

def get_gradient_badge(text: str) -> str:
    """Returns a styled HTML gradient badge."""
    return f"""
    <span style="
        background: linear-gradient(135deg, #4f46e5, #8b5cf6);
        color: white;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05rem;
        display: inline-block;
    ">{text}</span>
    """
