import os
import sys
import time

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DBManager
from agents.orchestrator import AgentOrchestrator
from agents.report_generator import ReportGeneratorAgent

print("--- Pre-populating Demo Startup Analysis ---")

try:
    db = DBManager("startupsage.db")
    
    # 1. Register User
    username = "demo_user"
    password = "password123"
    
    # Register (will succeed or return False if already exists)
    db.register_user(username, password)
    print(f"[OK] User '{username}' registered/verified.")
    
    # 2. Run Pipeline to get analysis payload
    inputs = {
        "startup_idea": "An eco-friendly laundry detergent subscription service in Germany targeting eco-conscious families. Liquid detergent delivered in biodegradable refill pouches.",
        "target_audience": "Eco-conscious families & busy parents",
        "industry": "Consumer Goods & Green Tech",
        "market": "Germany",
        "budget": 20000.0,
        "business_goals": "Acquire 500 monthly recurring subscribers in Berlin within 6 months, and expand nationwide by Year 2."
    }
    
    print("Running orchestrator with mock configuration...")
    orchestrator = AgentOrchestrator("MOCK_KEY")
    result = orchestrator.run_validation(inputs)
    print(f"[OK] Multi-agent pipeline executed with status: {result['status']}.")
    
    # 3. Compile PDF report
    print("Compiling PDF report...")
    temp_id = int(time.time())
    report_agent = ReportGeneratorAgent()
    pdf_path = report_agent.build_pdf(temp_id, result)
    print(f"[OK] PDF report built at: {pdf_path}")
    
    # 4. Save to history
    analysis_id = db.save_analysis(
        username=username,
        title="Green Tech Validator",
        idea_details=inputs,
        market_research=result["market_research"],
        competitor_analysis=result["competitor_analysis"],
        swot_analysis=result["swot_analysis"],
        financial_insights=result["financial_insights"],
        innovation_suggestions=result["innovation_suggestions"],
        pdf_path=pdf_path
    )
    print(f"[OK] Saved validation report to SQLite database (Analysis ID: {analysis_id}).")
    print("--- Pre-population Complete! ---")
    
except Exception as e:
    print(f"[ERROR] Failed to pre-populate: {e}")
    sys.exit(1)

