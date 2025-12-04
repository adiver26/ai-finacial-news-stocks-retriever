"""SpaCy NER service for entity extraction."""

import spacy
from typing import NamedTuple
from app.config import settings
from app.data.stock_mappings import (
    COMPANY_ALIASES, REGULATORS, SECTOR_KEYWORDS, STOCK_DATABASE
)


class ExtractedEntity(NamedTuple):
    """Extracted entity with type."""
    name: str
    entity_type: str  # COMPANY, SECTOR, REGULATOR, PERSON, EVENT


class NERService:
    """Service for Named Entity Recognition using spaCy."""
    
    _instance = None
    _nlp = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._nlp is None:
            self._load_model()
    
    def _load_model(self):
        """Load the spaCy model."""
        print(f"Loading spaCy model: {settings.spacy_model}")
        self._nlp = spacy.load(settings.spacy_model)
        print("spaCy model loaded successfully")
    
    def extract_entities(self, text: str) -> list[ExtractedEntity]:
        """
        Extract financial entities from text.
        
        Args:
            text: Input text to process
        
        Returns:
            List of extracted entities with types
        """
        entities = []
        seen = set()
        
        # Process with spaCy
        doc = self._nlp(text)
        
        # Extract spaCy entities
        for ent in doc.ents:
            if ent.label_ in ["ORG", "PERSON", "GPE", "EVENT"]:
                entity_name = ent.text.strip()
                
                # Check if it's a known company
                if entity_name in COMPANY_ALIASES or entity_name in STOCK_DATABASE.values():
                    entity_type = "COMPANY"
                # Check if it's a regulator
                elif entity_name in REGULATORS:
                    entity_type = "REGULATOR"
                elif ent.label_ == "PERSON":
                    entity_type = "PERSON"
                elif ent.label_ == "EVENT":
                    entity_type = "EVENT"
                else:
                    entity_type = "COMPANY"  # Default ORG to company
                
                if entity_name not in seen:
                    entities.append(ExtractedEntity(entity_name, entity_type))
                    seen.add(entity_name)
        
        # Custom rule-based extraction for financial entities
        entities.extend(self._extract_custom_entities(text, seen))
        
        # Extract sectors mentioned
        entities.extend(self._extract_sectors(text, seen))
        
        return entities
    
    def _extract_custom_entities(self, text: str, seen: set) -> list[ExtractedEntity]:
        """Extract entities using custom rules."""
        entities = []
        text_lower = text.lower()
        
        # Check for company aliases
        for alias, symbol in COMPANY_ALIASES.items():
            if alias.lower() in text_lower and alias not in seen:
                entities.append(ExtractedEntity(alias, "COMPANY"))
                seen.add(alias)
        
        # Check for regulators
        for reg_name, reg_info in REGULATORS.items():
            if reg_name.lower() in text_lower and reg_name not in seen:
                entities.append(ExtractedEntity(reg_name, "REGULATOR"))
                seen.add(reg_name)
        
        return entities
    
    def _extract_sectors(self, text: str, seen: set) -> list[ExtractedEntity]:
        """Extract sector mentions from text."""
        entities = []
        text_lower = text.lower()
        
        for sector, keywords in SECTOR_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower and sector not in seen:
                    entities.append(ExtractedEntity(sector, "SECTOR"))
                    seen.add(sector)
                    break
        
        return entities
    
    def extract_query_entities(self, query: str) -> dict:
        """
        Extract entities from a query for search context expansion.
        
        Args:
            query: User query string
        
        Returns:
            Dict with companies, sectors, regulators found
        """
        entities = self.extract_entities(query)
        
        result = {
            "companies": [],
            "sectors": [],
            "regulators": [],
            "persons": [],
            "raw_entities": entities
        }
        
        for entity in entities:
            if entity.entity_type == "COMPANY":
                result["companies"].append(entity.name)
            elif entity.entity_type == "SECTOR":
                result["sectors"].append(entity.name)
            elif entity.entity_type == "REGULATOR":
                result["regulators"].append(entity.name)
            elif entity.entity_type == "PERSON":
                result["persons"].append(entity.name)
        
        return result


# Singleton instance
ner_service = NERService()
