import google.generativeai as genai
import json
from typing import Dict, Any
from utils.logger import setup_logger
from utils.helpers import parse_json_response

logger = setup_logger("agents.swot_analysis")

class SWOTAnalysisAgent:
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel("gemini-1.5-flash")

    def run(self, inputs: Dict[str, Any], market_data: Dict[str, Any], competitor_data: Dict[str, Any]) -> Dict[str, Any]:
        """Synthesizes input, market data, and competitor data into a formal SWOT analysis."""
        idea = inputs.get("startup_idea")
        audience = inputs.get("target_audience")
        industry = inputs.get("industry")
        market = inputs.get("market")
        
        logger.info(f"Running SWOT Analysis Agent for idea '{idea}'.")
        
        prompt = f"""
You are a top-tier SWOT Analysis Business Consultant.
Your task is to produce a SWOT analysis for a new startup based on the startup inputs, market research findings, and competitive landscape.

STARTUP INPUTS:
- Startup Idea: {idea}
- Target Audience: {audience}
- Industry: {industry}
- Target Country/Market: {market}

MARKET RESEARCH DATA:
{json.dumps(market_data, indent=2)}

COMPETITOR LANDSCAPE DATA:
{json.dumps(competitor_data, indent=2)}

Generate a detailed SWOT analysis. Provide at least 4 items for each SWOT quadrant.
Also generate actionable combinations (SO, WO, ST, WT strategies).
Provide your output strictly as a JSON object.
Do not write any introductory or concluding text, only the raw JSON.

Your output JSON must contain exactly these keys:
{{
  "strengths": ["Strength 1", "Strength 2", "Strength 3", "Strength 4"],
  "weaknesses": ["Weakness 1", "Weakness 2", "Weakness 3", "Weakness 4"],
  "opportunities": ["Opportunity 1", "Opportunity 2", "Opportunity 3", "Opportunity 4"],
  "threats": ["Threat 1", "Threat 2", "Threat 3", "Threat 4"],
  "strategic_action_plan": {{
    "so_strategies": ["SO Strategy 1: How to use strengths to capture opportunities"],
    "wo_strategies": ["WO Strategy 1: How to overcome weaknesses by using opportunities"],
    "st_strategies": ["ST Strategy 1: How to use strengths to avoid/mitigate threats"],
    "wt_strategies": ["WT Strategy 1: How to minimize weaknesses and avoid threats (defensive moves)"]
  }}
}}
"""
        try:
            response = self.model.generate_content(prompt)
            result = parse_json_response(response.text)
            
            if not result:
                raise ValueError("Parsed Gemini JSON was empty or invalid format.")
                
            logger.info("SWOT Analysis Agent execution succeeded.")
            return result
        except Exception as e:
            logger.error(f"Error running SWOT Analysis Agent: {e}. Returning fallback analysis.")
            # Standard fallback
            return {
                "strengths": [
                    "Lean operations model allowing quick product iterations.",
                    "Strong focus on a specific, underserved customer segment.",
                    "Direct feedback channel with initial target audience.",
                    "Lower pricing structure compared to enterprise incumbents."
                ],
                "weaknesses": [
                    "Limited startup budget and runway compared to funded rivals.",
                    "Low initial brand recognition in a busy marketplace.",
                    "Small founding team with limited bandwidth.",
                    "No proprietary technological moat at launch."
                ],
                "opportunities": [
                    "Rapid market adoption of digital tools in the target country.",
                    "Expanding distribution partnerships with complementary platforms.",
                    "Rising customer dissatisfaction with competitor pricing models.",
                    "Targeted marketing campaigns utilizing low-cost digital acquisition."
                ],
                "threats": [
                    "Aggressive pricing cuts or feature copies by established market leaders.",
                    "Escalating digital ad costs driving up customer acquisition cost (CAC).",
                    "Security breaches or regulatory compliance penalties.",
                    "Economic slowdown reducing customer budget allocations."
                ],
                "strategic_action_plan": {
                    "so_strategies": [
                        "Leverage lean operations to quickly deploy features addressing gaps in competitor products."
                    ],
                    "wo_strategies": [
                        "Focus the small budget on hyper-targeted ads within the underserved niche to build brand awareness."
                    ],
                    "st_strategies": [
                        "Use high-touch customer service and feedback loops to build high switching costs and customer loyalty."
                    ],
                    "wt_strategies": [
                        "Create strategic alliances with larger partners to distribute the product without heavy upfront marketing budget."
                    ]
                }
            }
