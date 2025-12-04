"""Gemini LLM service."""

import google.generativeai as genai
from typing import Optional
from app.config import settings


class LLMService:
    """Service for Gemini LLM interactions."""
    
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._model is None:
            self._initialize()
    
    def _initialize(self):
        """Initialize Gemini model."""
        if not settings.google_api_key or settings.google_api_key == "your_gemini_api_key_here":
            print("Warning: GOOGLE_API_KEY not set. LLM features will be limited.")
            self._model = None
            return
        
        genai.configure(api_key=settings.google_api_key)
        self._model = genai.GenerativeModel('gemini-2.5-flash')
        print("Gemini LLM initialized successfully")
    
    def is_available(self) -> bool:
        """Check if LLM is available."""
        return self._model is not None
    
    async def generate_response(
        self,
        query: str,
        context: list[dict],
        entities: dict
    ) -> str:
        """
        Generate a response to user query with context.
        
        Args:
            query: User query
            context: List of relevant news articles
            entities: Extracted entities from query
        
        Returns:
            Generated response
        """
        if not self.is_available():
            return self._generate_fallback_response(query, context, entities)
        
        # Format context
        context_text = self._format_context(context)
        entities_text = self._format_entities(entities)
        
        prompt = f"""You are a financial news intelligence assistant. Answer the user's query based on the provided news context.

User Query: {query}

Detected Entities:
{entities_text}

Relevant News Articles:
{context_text}

Instructions:
1. Provide a concise, informative answer based on the news articles
2. Mention specific companies, numbers, and facts from the articles
3. If the query asks about a sector, summarize news across relevant companies
4. If information is not available in the context, say so clearly
5. Keep the response focused and actionable for traders/investors

Response:"""

        try:
            response = self._model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"LLM generation error: {e}")
            return self._generate_fallback_response(query, context, entities)
    
    def _format_context(self, context: list[dict]) -> str:
        """Format context articles for prompt."""
        if not context:
            return "No relevant articles found."
        
        formatted = []
        for i, article in enumerate(context[:5], 1):
            formatted.append(f"""
Article {i}:
Title: {article.get('title', 'N/A')}
Source: {article.get('source', 'N/A')}
Date: {article.get('published_at', 'N/A')}
Content: {article.get('content', 'N/A')[:500]}...
""")
        return "\n".join(formatted)
    
    def _format_entities(self, entities: dict) -> str:
        """Format entities for prompt."""
        parts = []
        if entities.get("companies"):
            parts.append(f"Companies: {', '.join(entities['companies'])}")
        if entities.get("sectors"):
            parts.append(f"Sectors: {', '.join(entities['sectors'])}")
        if entities.get("regulators"):
            parts.append(f"Regulators: {', '.join(entities['regulators'])}")
        return "\n".join(parts) if parts else "No specific entities detected"
    
    def _generate_fallback_response(
        self,
        query: str,
        context: list[dict],
        entities: dict
    ) -> str:
        """Generate a basic response without LLM."""
        if not context:
            return f"No relevant news found for your query: '{query}'"
        
        response_parts = [f"Found {len(context)} relevant article(s) for your query:\n"]
        
        for i, article in enumerate(context[:5], 1):
            response_parts.append(f"{i}. {article.get('title', 'N/A')}")
            response_parts.append(f"   Source: {article.get('source', 'N/A')}")
            response_parts.append(f"   Date: {article.get('published_at', 'N/A')}")
            response_parts.append("")
        
        if entities.get("companies"):
            response_parts.append(f"\nMentioned companies: {', '.join(entities['companies'])}")
        if entities.get("sectors"):
            response_parts.append(f"Related sectors: {', '.join(entities['sectors'])}")
        
        return "\n".join(response_parts)
    
    async def analyze_stock_impact(
        self,
        article: dict,
        entities: list[dict]
    ) -> list[dict]:
        """
        Analyze stock impact from article using LLM.
        
        Args:
            article: News article
            entities: Extracted entities
        
        Returns:
            List of stock impacts with confidence scores
        """
        if not self.is_available():
            return []
        
        entities_text = ", ".join([e.get("name", "") for e in entities])
        
        prompt = f"""Analyze this financial news and identify impacted stocks with confidence levels.

Title: {article.get('title', '')}
Content: {article.get('content', '')}
Entities mentioned: {entities_text}

For each impacted stock, provide:
1. Stock symbol (NSE)
2. Confidence level (1.0 for direct mention, 0.7 for sector impact, 0.5 for regulatory/indirect)
3. Impact type (direct/sector/regulatory)

Format your response as a simple list:
SYMBOL, confidence, impact_type
(one per line, only include high-confidence impacts)

Response:"""

        try:
            response = self._model.generate_content(prompt)
            return self._parse_stock_impacts(response.text)
        except Exception as e:
            print(f"LLM stock impact analysis error: {e}")
            return []
    
    def _parse_stock_impacts(self, response: str) -> list[dict]:
        """Parse LLM response into stock impact list."""
        impacts = []
        lines = response.strip().split('\n')
        
        for line in lines:
            parts = [p.strip() for p in line.split(',')]
            if len(parts) >= 3:
                try:
                    impacts.append({
                        "symbol": parts[0].upper(),
                        "confidence": float(parts[1]),
                        "impact_type": parts[2].lower()
                    })
                except (ValueError, IndexError):
                    continue
        
        return impacts


# Singleton instance
llm_service = LLMService()
