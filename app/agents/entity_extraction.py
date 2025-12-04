"""Entity Extraction Agent - extracts entities using spaCy NER."""

from app.agents.state import AgentState, ExtractedEntityDict
from app.services.ner import ner_service


def entity_extraction_agent(state: AgentState) -> dict:
    """
    Entity Extraction Agent - extracts named entities from articles.
    
    Responsibilities:
    - Extract companies, sectors, regulators, persons
    - Use spaCy NER + custom financial entity rules
    """
    article = state.get("current_article")
    is_duplicate = state.get("is_duplicate", False)
    
    if article is None or is_duplicate:
        # Skip entity extraction for duplicates
        return {"entities": []}
    
    # Combine title and content for entity extraction
    text = f"{article['title']} {article['content']}"
    
    # Extract entities using NER service
    extracted = ner_service.extract_entities(text)
    
    # Convert to dict format
    entities: list[ExtractedEntityDict] = [
        {"name": ent.name, "entity_type": ent.entity_type}
        for ent in extracted
    ]
    
    print(f"Extracted {len(entities)} entities from '{article['title'][:50]}...'")
    
    return {"entities": entities}
