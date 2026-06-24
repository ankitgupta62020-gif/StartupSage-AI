import os
import sys

# Add current path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("--- StartupSage AI Verification Script ---")

try:
    import streamlit
    print("[OK] streamlit imported successfully.")
except ImportError:
    print("[ERROR] streamlit import failed.")

try:
    import google.generativeai
    print("[OK] google-generativeai imported successfully.")
except ImportError:
    print("[ERROR] google-generativeai import failed.")

try:
    import duckduckgo_search
    print("[OK] duckduckgo_search imported successfully.")
except ImportError:
    print("[ERROR] duckduckgo_search import failed.")

try:
    import reportlab
    print("[OK] reportlab imported successfully.")
except ImportError:
    print("[ERROR] reportlab import failed.")

try:
    from database.db_manager import DBManager
    db = DBManager("test_sage.db")
    print("[OK] SQLite database initialized successfully.")
    
    # Test Register
    success = db.register_user("test_user", "test_pass")
    if success:
        print("  [OK] User registration verified.")
    else:
        print("  [ERROR] User registration failed (maybe user already exists).")
        
    # Test Verify
    verified = db.verify_user("test_user", "test_pass")
    if verified:
        print("  [OK] User login verification verified.")
    else:
        print("  [ERROR] User login verification failed.")
        
    # Clean up test database
    if os.path.exists("test_sage.db"):
        os.remove("test_sage.db")
        print("  [OK] Cleaned up test database.")
except Exception as e:
    print(f"[ERROR] Database tests failed: {e}")

try:
    from agents.report_generator import ReportGeneratorAgent
    report_agent = ReportGeneratorAgent(reports_dir="test_reports")
    # Build a tiny dummy report to test PDF layout engine
    dummy_data = {
        "inputs": {
            "startup_idea": "Test validation service",
            "target_audience": "Software developers",
            "industry": "Testing",
            "market": "Global",
            "budget": 5000,
            "business_goals": "Run test report"
        },
        "market_research": {
            "market_demand_summary": "Strong testing demand",
            "tam": 1000000,
            "sam": 500000,
            "som": 50000,
            "currency_symbol": "$",
            "market_size_explanation": "Simple math",
            "growth_drivers": ["CI/CD adoption"],
            "market_trends": ["Automation"],
            "opportunities": ["Custom test scripts"],
            "challenges": ["Flaky tests"]
        },
        "competitor_analysis": {
            "competitors": [
                {
                    "name": "Test Rival",
                    "features": "Baseline tests",
                    "strengths": "Fast",
                    "weaknesses": "No graphics",
                    "pricing": "Free",
                    "market_position": "Challenger"
                }
            ],
            "gaps_identified": ["Custom charts"],
            "market_positioning_strategy": "Differentiate on visual appeal"
        },
        "swot_analysis": {
            "strengths": ["Quick execution"],
            "weaknesses": ["Small team"],
            "opportunities": ["Growth"],
            "threats": ["Bugs"],
            "strategic_action_plan": {
                "so_strategies": ["Go fast"],
                "wo_strategies": ["Hire freelancers"],
                "st_strategies": ["Do quality control"],
                "wt_strategies": ["Stay alert"]
            }
        },
        "financial_insights": {
            "currency_symbol": "$",
            "startup_costs": [{"category": "Servers", "amount": 1000}],
            "total_startup_cost": 1000,
            "projections": [{"year": "Year 1", "revenue": 5000, "expenses": 4000, "net_profit": 1000}],
            "break_even": {
                "months_to_breakeven": 6,
                "target_units_or_customers": 10,
                "pricing_assumption": "SaaS at $10/mo",
                "monthly_burn_rate": 200
            },
            "risks": [
                {
                    "factor": "Security vulnerability",
                    "impact_score": 5,
                    "likelihood_score": 1,
                    "mitigation": "Encrypt everything"
                }
            ]
        },
        "innovation_suggestions": {
            "value_proposition": "Fast and beautiful automated testing",
            "unique_selling_proposition": "Only testing system with built-in Matplotlib chart reporting",
            "mvp_features": [{"feature": "Chart reports", "description": "Generate charts", "priority": "High"}],
            "growth_hacks": ["Write templates"],
            "future_expansion_ideas": ["Enterprise scale"]
        }
    }
    
    pdf_path = report_agent.build_pdf(9999, dummy_data)
    print(f"[OK] PDF report engine validated. Report built at: {pdf_path}")
    
    # Cleanup test reports
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
    # Remove charts generated
    for name in ["market_9999.png", "projections_9999.png", "risks_9999.png"]:
        path = os.path.join("test_reports", name)
        if os.path.exists(path):
            os.remove(path)
    if os.path.exists("test_reports"):
        os.rmdir("test_reports")
    print("  [OK] Cleaned up test reports.")
except Exception as e:
    print(f"[ERROR] Report generator tests failed: {e}")

print("------------------------------------------")

