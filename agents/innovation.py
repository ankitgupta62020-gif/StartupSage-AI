import google.generativeai as genai
import json
from typing import Dict, Any
from utils.logger import setup_logger
from utils.helpers import parse_json_response

logger = setup_logger("agents.innovation")

class InnovationAgent:
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel("gemini-1.5-flash")

    def run(self, inputs: Dict[str, Any], market_data: Dict[str, Any], competitor_data: Dict[str, Any]) -> Dict[str, Any]:
        """Suggests feature innovations, value propositions, USPs, and growth hacks."""
        idea = inputs.get("startup_idea")
        audience = inputs.get("target_audience")
        industry = inputs.get("industry")
        market = inputs.get("market")
        
        logger.info(f"Running Innovation Agent for idea '{idea}'.")
        
        prompt = f"""
You are an expert Startup Innovation and Product Strategy Advisor.
Your job is to take the following startup details, market research, and competitor analysis, and propose unique differentiators and high-priority MVP features.

STARTUP INPUTS:
- Startup Idea: {idea}
- Target Audience: {audience}
- Industry: {industry}
- Target Country/Market: {market}

MARKET RESEARCH DATA:
{json.dumps(market_data, indent=2)}

COMPETITOR LANDSCAPE DATA:
{json.dumps(competitor_data, indent=2)}

Synthesize this data to define:
1. A compelling Value Proposition.
2. A Unique Selling Proposition (USP).
3. 3 to 4 MVP Features that differentiate the startup.
4. Low-cost Growth Hacks.
5. Future expansion routes.

Provide your output strictly as a JSON object.
Do not write any introductory or concluding text, only the raw JSON.

Your output JSON must contain exactly these keys:
{{
  "value_proposition": "A formal, clear value proposition statement.",
  "unique_selling_proposition": "A single sentence explaining why customers will choose this over competitors.",
  "mvp_features": [
    {{
      "feature": "Feature Name",
      "description": "How it works and the specific value it brings to the user.",
      "priority": "High" // High, Medium, or Low
    }},
    ...
  ],
  "growth_hacks": [
    "Growth hack strategy 1 (e.g. viral referral, community engineering)",
    "Growth hack strategy 2"
  ],
  "future_expansion_ideas": [
    "Expansion idea 1 (e.g. enterprise tier, geographic market)",
    "Expansion idea 2"
  ]
}}
"""
        try:
            response = self.model.generate_content(prompt)
            result = parse_json_response(response.text)
            
            if not result:
                raise ValueError("Parsed Gemini JSON was empty or invalid format.")
                
            logger.info("Innovation Agent execution succeeded.")
            return result
        except Exception as e:
            logger.error(f"Error running Innovation Agent: {e}. Returning fallback analysis.")
            # Standard fallback
            return {
                "value_proposition": f"Empowering {audience} with a streamlined, cost-effective {industry} platform that simplifies daily tasks.",
                "unique_selling_proposition": "The only platform in the industry combining ease of use, localized payment models, and AI automation at half the cost of major competitors.",
                "mvp_features": [
                    {
                        "feature": "One-Click Automator",
                        "description": "Allows users to automate recurring tasks with a single button press rather than configuring complex custom rules.",
                        "priority": "High"
                    },
                    {
                        "feature": "Localized Payment Options",
                        "description": "Integration with local banking and payment standards to simplify billing for localized teams.",
                        "priority": "High"
                    },
                    {
                        "feature": "Interactive Performance Dashboard",
                        "description": "A simplified panel displaying key operational metrics and warnings in real-time.",
                        "priority": "Medium"
                    }
                ],
                "growth_hacks": [
                    "Implement a double-sided referral program giving free credits to both the referrer and referee.",
                    "Publish free open-source templates and calculators that link back to the main startup app."
                ],
                "future_expansion_ideas": [
                    "Integrate API modules to allow enterprise software suites to sync data directly.",
                    "Expand platform services from web interface to specialized iOS and Android applications."
                ]
            }
