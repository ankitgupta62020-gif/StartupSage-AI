import google.generativeai as genai
from typing import Dict, Any
from utils.logger import setup_logger
from utils.helpers import parse_json_response
from tools.search import search_market_trends

logger = setup_logger("agents.market_research")

class MarketResearchAgent:
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel("gemini-1.5-flash")

    def run(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Analyzes market demand, trends, and estimates market sizing (TAM/SAM/SOM)."""
        idea = inputs.get("startup_idea")
        audience = inputs.get("target_audience")
        industry = inputs.get("industry")
        market = inputs.get("market")
        budget = inputs.get("budget")
        goals = inputs.get("business_goals")
        
        logger.info(f"Running Market Research Agent for industry '{industry}' in market '{market}'.")
        
        # 1. Search for real-time market data
        search_data = search_market_trends(industry, market)
        
        # 2. Build prompt for Gemini
        prompt = f"""
You are an expert Market Research Agent for a venture capital firm. 
Your task is to analyze the following startup idea and estimate the market opportunity.

STARTUP INPUTS:
- Startup Idea: {idea}
- Target Audience: {audience}
- Industry: {industry}
- Target Country/Market: {market}
- Startup Budget: {budget}
- Business Goals: {goals}

REAL-TIME WEB SEARCH RESULTS (Use this as context for market sizing and trends):
{search_data}

Provide your analysis strictly as a JSON object. Ensure all numbers for TAM, SAM, and SOM are integers or floats.
Do not write any introductory or concluding text, only the raw JSON.

Your output JSON must contain exactly these keys:
{{
  "market_demand_summary": "A detailed 2-3 sentence summary of market demand.",
  "tam": 1000000000, // Total Addressable Market (estimated in annual revenue, USD or equivalent local currency)
  "sam": 50000000,   // Serviceable Addressable Market (annual revenue segment matching target audience)
  "som": 2000000,    // Serviceable Obtainable Market (realistic market share user can capture within 3 years)
  "currency_symbol": "$", // The currency symbol used (e.g. $, €, ₹, etc.)
  "market_size_explanation": "A logical explanation of how the TAM, SAM, and SOM figures were calculated, referencing the search data or general industry standards.",
  "growth_drivers": ["Driver 1", "Driver 2", "Driver 3"],
  "market_trends": ["Trend 1", "Trend 2", "Trend 3"],
  "opportunities": ["Opportunity 1", "Opportunity 2", "Opportunity 3"],
  "challenges": ["Challenge 1", "Challenge 2", "Challenge 3"]
}}
"""
        try:
            response = self.model.generate_content(prompt)
            result = parse_json_response(response.text)
            
            if not result:
                raise ValueError("Parsed Gemini JSON was empty or invalid format.")
                
            logger.info("Market Research Agent execution succeeded.")
            return result
        except Exception as e:
            logger.error(f"Error running Market Research Agent: {e}. Returning fallback analysis.")
            # Standard fallback to ensure multi-agent flow does not break
            return {
                "market_demand_summary": f"Strong general demand identified for {industry} services targeting {audience}.",
                "tam": 10000000,
                "sam": 1500000,
                "som": 250000,
                "currency_symbol": "$",
                "market_size_explanation": "Fallback estimation based on default global SaaS and service growth projections.",
                "growth_drivers": ["Increased digital adoption", "Need for workflow automation", "Remote access convenience"],
                "market_trends": ["Growth in customer personalization", "Integration of AI tools", "Mobile-first user experience"],
                "opportunities": ["Unserved local micro-markets", "Value-driven premium tier", "API integration options"],
                "challenges": ["Customer acquisition cost", "Data privacy compliance", "High switching costs for users"]
            }
