from typing import Dict, Any, Callable, Optional
from utils.logger import setup_logger
from agents.market_research import MarketResearchAgent
from agents.competitor_analysis import CompetitorAnalysisAgent
from agents.swot_analysis import SWOTAnalysisAgent
from agents.financial_estimation import FinancialEstimationAgent
from agents.innovation import InnovationAgent

logger = setup_logger("agents.orchestrator")

class AgentOrchestrator:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.market_research_agent = MarketResearchAgent(api_key)
        self.competitor_agent = CompetitorAnalysisAgent(api_key)
        self.swot_agent = SWOTAnalysisAgent(api_key)
        self.financial_agent = FinancialEstimationAgent(api_key)
        self.innovation_agent = InnovationAgent(api_key)

    def run_validation(self, inputs: Dict[str, Any], progress_callback: Optional[Callable[[float, str], None]] = None) -> Dict[str, Any]:
        """Runs the multi-agent pipeline sequentially, updating progress along the way."""
        state = {
            "inputs": inputs,
            "market_research": {},
            "competitor_analysis": {},
            "swot_analysis": {},
            "financial_insights": {},
            "innovation_suggestions": {},
            "status": "Starting"
        }
        
        def update_progress(val: float, status_msg: str):
            logger.info(f"Progress {val * 100}% - {status_msg}")
            if progress_callback:
                progress_callback(val, status_msg)

        try:
            # Step 1: Market Research
            update_progress(0.1, "Step 1/5: Performing market research and trend validation...")
            state["market_research"] = self.market_research_agent.run(inputs)
            
            # Step 2: Competitor Analysis
            update_progress(0.3, "Step 2/5: Identifying and profiling top market competitors...")
            state["competitor_analysis"] = self.competitor_agent.run(inputs)
            
            # Step 3: SWOT Analysis
            update_progress(0.5, "Step 3/5: Compiling SWOT matrix and strategic actions...")
            state["swot_analysis"] = self.swot_agent.run(
                inputs, 
                state["market_research"], 
                state["competitor_analysis"]
            )
            
            # Step 4: Financial Estimation
            update_progress(0.7, "Step 4/5: Projecting costs, break-even targets, and pricing...")
            state["financial_insights"] = self.financial_agent.run(
                inputs, 
                state["market_research"]
            )
            
            # Step 5: Innovation Agent
            update_progress(0.9, "Step 5/5: Mapping MVP features, value propositions, and growth hacks...")
            state["innovation_suggestions"] = self.innovation_agent.run(
                inputs,
                state["market_research"],
                state["competitor_analysis"]
            )
            
            update_progress(1.0, "Validation complete! Compiling final business summary.")
            state["status"] = "Success"
            
        except Exception as e:
            logger.error(f"Error in multi-agent pipeline: {e}")
            state["status"] = f"Failed: {str(e)}"
            
        return state
