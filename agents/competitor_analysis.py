import google.generativeai as genai
from typing import Dict, Any
from utils.logger import setup_logger
from utils.helpers import parse_json_response
from tools.search import search_competitors

logger = setup_logger("agents.competitor_analysis")

class CompetitorAnalysisAgent:
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel("gemini-1.5-flash")

    def run(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Identifies key competitors, details their profile, and outlines market gaps."""
        idea = inputs.get("startup_idea")
        audience = inputs.get("target_audience")
        industry = inputs.get("industry")
        market = inputs.get("market")
        
        logger.info(f"Running Competitor Analysis Agent for idea '{idea}' in industry '{industry}'.")
        
        # 1. Web search for competitors
        search_data = search_competitors(idea, industry, market)
        
        # 2. Query Gemini
        prompt = f"""
You are a highly strategic Competitor Analysis Agent.
Your job is to identify the main competitors for the following startup and analyze their strengths and weaknesses.

STARTUP INPUTS:
- Startup Idea: {idea}
- Target Audience: {audience}
- Industry: {industry}
- Target Country/Market: {market}

REAL-TIME WEB SEARCH RESULTS:
{search_data}

Based on this information, output a detailed competitor analysis strictly in JSON format.
Ensure you list 3 to 4 competitors.
Do not write any introductory or concluding text, only the raw JSON.

Your output JSON must contain exactly these keys:
{{
  "competitors": [
    {{
      "name": "Competitor 1 Name",
      "features": "Key product offerings and services.",
      "strengths": "Core strengths and competitive advantages.",
      "weaknesses": "Vulnerabilities and areas of customer dissatisfaction.",
      "pricing": "Pricing model (e.g. Free Tier, SaaS $19/mo, Pay-per-use, etc.)",
      "market_position": "Market leader, Niche player, Challenger, or Unknown"
    }},
    ...
  ],
  "gaps_identified": [
    "Unaddressed customer complaint or underserved niche",
    "Missing product feature in competitor offerings",
    "Pricing model inefficiency that can be disrupted"
  ],
  "market_positioning_strategy": "A concise strategy statement on how the startup should position itself to win against these competitors."
}}
"""
        try:
            response = self.model.generate_content(prompt)
            result = parse_json_response(response.text)
            
            if not result:
                raise ValueError("Parsed Gemini JSON was empty or invalid format.")
                
            logger.info("Competitor Analysis Agent execution succeeded.")
            return result
        except Exception as e:
            logger.error(f"Error running Competitor Analysis Agent: {e}. Returning fallback analysis.")
            # Standard fallback
            return {
                "competitors": [
                    {
                        "name": "Generic Competitor A",
                        "features": "Provides baseline web-based tools and templates.",
                        "strengths": "Established brand name, large user community, and extensive documentation.",
                        "weaknesses": "High price, complex setup, and slow customer support response.",
                        "pricing": "SaaS starting at $29/month",
                        "market_position": "Market Leader"
                    },
                    {
                        "name": "Generic Competitor B",
                        "features": "Mobile-first utility covering basic entry tasks.",
                        "strengths": "Simple UI, cheap entry level, fast onboarding.",
                        "weaknesses": "Lacks advanced enterprise features and customization.",
                        "pricing": "Freemium ($9/month upgrade)",
                        "market_position": "Challenger"
                    }
                ],
                "gaps_identified": [
                    "High setup complexity in enterprise solutions.",
                    "Lack of localized support and language options for small businesses.",
                    "Underserved integration needs with legacy databases."
                ],
                "market_positioning_strategy": "Focus on high-touch user onboarding, lower price point, and deep integrations to capture customer segments underserved by complex market leaders."
            }
