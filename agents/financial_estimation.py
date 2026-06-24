import google.generativeai as genai
from typing import Dict, Any
from utils.logger import setup_logger
from utils.helpers import parse_json_response

logger = setup_logger("agents.financial_estimation")

class FinancialEstimationAgent:
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel("gemini-1.5-flash")

    def run(self, inputs: Dict[str, Any], market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Performs financial modeling, cost estimation, projections, and risk scoring."""
        idea = inputs.get("startup_idea")
        budget = inputs.get("budget", 0)
        industry = inputs.get("industry")
        market = inputs.get("market")
        goals = inputs.get("business_goals")
        som = market_data.get("som", 0)
        currency_symbol = market_data.get("currency_symbol", "$")
        
        logger.info(f"Running Financial Estimation Agent with budget={budget}.")
        
        prompt = f"""
You are a venture capital Chief Financial Officer (CFO). 
Your task is to create a realistic 3-year financial model and risk assessment for a new startup.

STARTUP INPUTS:
- Startup Idea: {idea}
- Industry: {industry}
- Country/Market: {market}
- User's Starting Budget/Capital: {budget}
- Business Goals: {goals}
- Estimated Serviceable Obtainable Market (SOM): {currency_symbol}{som:,.2f}

Based on this data, estimate:
1. Startup Launch Costs (Must sum up to total_startup_cost. Ensure this is realistic relative to the user's starting budget).
2. 3-Year Projections (Revenue, Expenses, and Net Profit. Note: Net Profit MUST equal Revenue - Expenses exactly).
3. Break-even analysis details.
4. Core risk factors, scoring their severity/impact (1 to 5) and likelihood (1 to 5), and detailing mitigation plans.

Provide your output strictly as a JSON object. Ensure all numbers are integers or floats.
Do not write any introductory or concluding text, only the raw JSON.

Your output JSON must contain exactly these keys:
{{
  "currency_symbol": "{currency_symbol}",
  "startup_costs": [
    {{
      "category": "Product Development (software, equipment, etc.)",
      "amount": 25000
    }},
    {{
      "category": "Marketing & Sales (customer acquisition)",
      "amount": 10000
    }},
    {{
      "category": "Operational Reserves (salaries, utilities, runway)",
      "amount": 12000
    }},
    {{
      "category": "Legal, Licensing & Incorporation",
      "amount": 3000
    }}
  ],
  "total_startup_cost": 50000, // Sum of the above items
  "projections": [
    {{
      "year": "Year 1",
      "revenue": 80000,
      "expenses": 75000,
      "net_profit": 5000 // Net Profit MUST equal Revenue - Expenses
    }},
    {{
      "year": "Year 2",
      "revenue": 220000,
      "expenses": 140000,
      "net_profit": 80000
    }},
    {{
      "year": "Year 3",
      "revenue": 500000,
      "expenses": 250000,
      "net_profit": 250000
    }}
  ],
  "break_even": {{
    "months_to_breakeven": 14,
    "target_units_or_customers": 450,
    "pricing_assumption": "SaaS Subscription at $29/month per customer.",
    "monthly_burn_rate": 6000
  }},
  "risks": [
    {{
      "factor": "High Customer Acquisition Cost (CAC)",
      "impact_score": 4, // Integer 1-5
      "likelihood_score": 3, // Integer 1-5
      "mitigation": "Utilize organic content marketing, local partnerships, and referral codes to drive viral growth."
    }},
    {{
      "factor": "Product/Feature Mimicry by Competitors",
      "impact_score": 3,
      "likelihood_score": 4,
      "mitigation": "Focus on proprietary customer service, community building, and fast execution to establish brand loyalty."
    }},
    {{
      "factor": "Runway Depletion",
      "impact_score": 5,
      "likelihood_score": 2,
      "mitigation": "Monitor burn rate monthly, delay non-essential hires, and begin fundraising 6 months before runway ends."
    }}
  ]
}}
"""
        try:
            response = self.model.generate_content(prompt)
            result = parse_json_response(response.text)
            
            if not result:
                raise ValueError("Parsed Gemini JSON was empty or invalid format.")
                
            # Verify mathematical consistency
            for proj in result.get("projections", []):
                rev = proj.get("revenue", 0)
                exp = proj.get("expenses", 0)
                proj["net_profit"] = round(rev - exp, 2)
                
            logger.info("Financial Estimation Agent execution succeeded.")
            return result
        except Exception as e:
            logger.error(f"Error running Financial Estimation Agent: {e}. Returning fallback analysis.")
            # Standard fallback
            f_budget = float(budget) if budget else 30000.0
            return {
                "currency_symbol": currency_symbol,
                "startup_costs": [
                    {"category": "MVP Product Development", "amount": round(f_budget * 0.5, 2)},
                    {"category": "Marketing & Beta Launch", "amount": round(f_budget * 0.25, 2)},
                    {"category": "Operations & Server Hosting", "amount": round(f_budget * 0.15, 2)},
                    {"category": "Legal & Incorporation", "amount": round(f_budget * 0.1, 2)}
                ],
                "total_startup_cost": f_budget,
                "projections": [
                    {"year": "Year 1", "revenue": round(f_budget * 1.5, 2), "expenses": round(f_budget * 1.3, 2), "net_profit": round(f_budget * 0.2, 2)},
                    {"year": "Year 2", "revenue": round(f_budget * 3.5, 2), "expenses": round(f_budget * 2.2, 2), "net_profit": round(f_budget * 1.3, 2)},
                    {"year": "Year 3", "revenue": round(f_budget * 7.0, 2), "expenses": round(f_budget * 3.8, 2), "net_profit": round(f_budget * 3.2, 2)}
                ],
                "break_even": {
                    "months_to_breakeven": 12,
                    "target_units_or_customers": 250,
                    "pricing_assumption": "SaaS Subscription at $49/month.",
                    "monthly_burn_rate": round(f_budget / 12.0, 2)
                },
                "risks": [
                    {
                        "factor": "High Customer Acquisition Cost",
                        "impact_score": 4,
                        "likelihood_score": 3,
                        "mitigation": "Leverage organic distribution channels and community-led growth."
                    },
                    {
                        "factor": "Incumbent Copycat Features",
                        "impact_score": 3,
                        "likelihood_score": 4,
                        "mitigation": "Focus on customer success and proprietary integration speed."
                    }
                ]
            }
