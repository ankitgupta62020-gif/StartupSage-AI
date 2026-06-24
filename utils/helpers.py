import json
import re
from typing import Any, Dict, Optional
from utils.logger import setup_logger

logger = setup_logger("utils.helpers")

def clean_json_string(text: str) -> str:
    """Removes markdown code fences and extraneous text surrounding a JSON response."""
    # Find markdown block
    match = re.search(r"```json\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    
    match_fallback = re.search(r"```\s*([\s\S]*?)\s*```", text)
    if match_fallback:
        return match_fallback.group(1).strip()
        
    return text.strip()

def parse_json_response(text: str) -> Optional[Dict[str, Any]]:
    """Cleans and parses a JSON response from the LLM, falling back gracefully on error."""
    cleaned = clean_json_string(text)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        logger.error(f"Failed to decode JSON. Error: {e}. Raw content:\n{text}")
        
        # Let's try a very basic regex extraction of JSON-like object
        try:
            start_idx = cleaned.find('{')
            end_idx = cleaned.rfind('}')
            if start_idx != -1 and end_idx != -1:
                candidate = cleaned[start_idx:end_idx+1]
                return json.loads(candidate)
        except Exception as ex:
            logger.error(f"Fallback parsing also failed: {ex}")
        return None

def format_currency(amount: float, country: str = "US") -> str:
    """Formats a float as currency. Defaults to dollars, euros or local format."""
    currencies = {
        "US": "$", "USA": "$", "United States": "$",
        "UK": "£", "United Kingdom": "£", "GB": "£",
        "EU": "€", "Germany": "€", "France": "€", "Europe": "€",
        "IN": "₹", "India": "₹"
    }
    symbol = "$"
    for key, sym in currencies.items():
        if key.lower() in country.lower():
            symbol = sym
            break
            
    try:
        return f"{symbol}{amount:,.2f}".replace(".00", "")
    except Exception:
        return f"{symbol}{amount}"
