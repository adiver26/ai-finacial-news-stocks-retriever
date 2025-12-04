"""Stock Impact Analysis Agent - maps entities to stock impacts."""

from app.agents.state import AgentState, StockImpactDict, ExtractedEntityDict
from app.data.stock_mappings import (
    COMPANY_ALIASES, STOCK_DATABASE, SECTOR_STOCKS, REGULATORS
)


def stock_impact_agent(state: AgentState) -> dict:
    """
    Stock Impact Analysis Agent - maps entities to impacted stocks.
    
    Responsibilities:
    - Map company mentions to stock symbols (confidence: 1.0)
    - Map sector mentions to sector stocks (confidence: 0.7)
    - Map regulator mentions to affected sectors (confidence: 0.5)
    """
    article = state.get("current_article")
    entities = state.get("entities", [])
    is_duplicate = state.get("is_duplicate", False)
    
    if article is None or is_duplicate or not entities:
        return {"stock_impacts": []}
    
    stock_impacts: list[StockImpactDict] = []
    seen_symbols = set()
    
    for entity in entities:
        entity_name = entity["name"]
        entity_type = entity["entity_type"]
        
        if entity_type == "COMPANY":
            # Direct company mention
            symbol = _get_stock_symbol(entity_name)
            if symbol and symbol not in seen_symbols:
                stock_impacts.append({
                    "symbol": symbol,
                    "confidence": 1.0,
                    "impact_type": "direct"
                })
                seen_symbols.add(symbol)
        
        elif entity_type == "SECTOR":
            # Sector-wide impact
            sector_name = entity_name
            if sector_name in SECTOR_STOCKS:
                for symbol in SECTOR_STOCKS[sector_name][:3]:  # Top 3 stocks per sector
                    if symbol not in seen_symbols:
                        stock_impacts.append({
                            "symbol": symbol,
                            "confidence": 0.7,
                            "impact_type": "sector"
                        })
                        seen_symbols.add(symbol)
        
        elif entity_type == "REGULATOR":
            # Regulatory impact
            regulator_info = REGULATORS.get(entity_name, {})
            affected_sectors = regulator_info.get("impacts", [])
            
            for sector in affected_sectors:
                if sector == "All":
                    continue  # Skip generic "All" impact
                if sector in SECTOR_STOCKS:
                    for symbol in SECTOR_STOCKS[sector][:2]:  # Top 2 stocks per sector
                        if symbol not in seen_symbols:
                            stock_impacts.append({
                                "symbol": symbol,
                                "confidence": 0.5,
                                "impact_type": "regulatory"
                            })
                            seen_symbols.add(symbol)
    
    print(f"Mapped {len(stock_impacts)} stock impacts for '{article['title'][:50]}...'")
    
    return {"stock_impacts": stock_impacts}


def _get_stock_symbol(company_name: str) -> str | None:
    """Get stock symbol from company name."""
    # Check direct alias match
    if company_name in COMPANY_ALIASES:
        return COMPANY_ALIASES[company_name]
    
    # Check if already a symbol
    if company_name.upper() in STOCK_DATABASE:
        return company_name.upper()
    
    # Fuzzy match on company names
    company_lower = company_name.lower()
    for alias, symbol in COMPANY_ALIASES.items():
        if alias.lower() in company_lower or company_lower in alias.lower():
            return symbol
    
    # Check stock database names
    for symbol, info in STOCK_DATABASE.items():
        if info["name"].lower() in company_lower or company_lower in info["name"].lower():
            return symbol
    
    return None
