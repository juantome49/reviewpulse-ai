import openai
import json
import structlog
from typing import Dict, List, Optional
from app.core.config import settings

logger = structlog.get_logger()

class AIService:
    def __init__(self):
        self.client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
    
    async def analyze_review(self, content: str, rating: int, language: str = "es") -> Dict:
        system_prompt = f"""Eres un analista de reseñas experto. Analiza la siguiente reseña y devuelve un JSON estricto con:
- sentiment: (very_positive, positive, neutral, negative, very_negative)
- sentiment_score: número entre -1.0 y 1.0
- topics: array de strings (máx 5 tópicos)
- entities: array de objetos {{name, type, sentiment}}
- keywords: array de palabras clave
- urgency_level: número 0-10
- language: idioma detectado (ISO 639-1)

Responde SOLO con el JSON, sin markdown ni explicaciones."""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Rating: {rating}/5\nReview: {content}"}
                ],
                temperature=0.3,
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            analysis = json.loads(response.choices[0].message.content)
            logger.info("Review analyzed", sentiment=analysis.get("sentiment"))
            return analysis
            
        except Exception as e:
            logger.error("Error analyzing review", error=str(e))
            return self._fallback_analysis(content, rating)
    
    async def generate_reply(self, review_content: str, rating: int, business_name: str, 
                           business_type: str, ai_personality: str = "professional",
                           custom_prompt: Optional[str] = None) -> Dict:
        tone_instructions = {
            "professional": "tono profesional, cortés y formal",
            "friendly": "tono amigable, cálido y cercano",
            "casual": "tono casual y conversacional",
            "luxury": "tono sofisticado y exclusivo"
        }
        
        tone = tone_instructions.get(ai_personality, "professional")
        
        system_prompt = f"""Eres el community manager de {business_name}, un {business_type}. 
Genera una respuesta a la siguiente reseña con {tone}.

REGLAS ESTRICTAS:
- Máximo 150 palabras
- Si es queja (1-3 estrellas): muestra empatía, pide disculpas, ofrece solución, invita a contacto privado
- Si es elogio (4-5 estrellas): agradece específicamente, menciona detalles, invita a volver
- NUNCA uses frases genéricas sin contexto
- NUNCA reveles que eres una IA
- Si mencionan un producto/servicio específico, nómbralo

{custom_prompt if custom_prompt else ""}

Devuelve JSON:
{{
    "reply": "texto de respuesta",
    "alternative_replies": ["opción 2", "opción 3"],
    "confidence_score": 0.95,
    "tone_analysis": {{"empathetic": 0.9, "professional": 0.8}},
    "key_points_addressed": ["punto 1", "punto 2"]
}}"""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Rating: {rating}/5\nReview: {review_content}"}
                ],
                temperature=0.7,
                max_tokens=600,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            word_count = len(result["reply"].split())
            if word_count > 150:
                result["reply"] = " ".join(result["reply"].split()[:150]) + "..."
            
            return result
            
        except Exception as e:
            logger.error("Error generating reply", error=str(e))
            return self._fallback_reply(rating, business_name)
    
    async def generate_insights(self, reviews_data: List[Dict], period: str = "month") -> Dict:
        system_prompt = f"""Analiza estas reseñas de negocio y genera insights accionables.
Devuelve JSON con:
- summary: resumen ejecutivo de 2-3 oraciones
- trends: array de {{trend, direction, severity, description}}
- top_positive_topics: array de strings
- top_negative_topics: array de strings  
- actionable_recommendations: array de {{priority, issue, solution, expected_impact}}
- sentiment_evolution: {{current, previous, change}}

Datos: {json.dumps(reviews_data[:50])}"""

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "Eres un analista de negocios experto en reputación online."},
                    {"role": "user", "content": system_prompt}
                ],
                temperature=0.4,
                max_tokens=1500,
                response_format={"type": "json_object"}
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error("Error generating insights", error=str(e))
            return {"error": "Could not generate insights"}
    
    async def detect_crisis(self, reviews: List[Dict]) -> Optional[Dict]:
        negative_reviews = [r for r in reviews if r.get("rating", 5) <= 2]
        if len(negative_reviews) < 3:
            return None
        
        system_prompt = """Analiza si estas reseñas negativas indican una crisis reputacional.
Devuelve JSON:
- is_crisis: boolean
- crisis_type: "food_safety", "service_breakdown", "facility_issue", "staff_issue", "other"
- severity: "low", "medium", "high", "critical"
- affected_areas: array de strings
- recommended_actions: array de strings"""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": json.dumps(negative_reviews)}
                ],
                temperature=0.3,
                max_tokens=800,
                response_format={"type": "json_object"}
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error("Error detecting crisis", error=str(e))
            return None
    
    def _fallback_analysis(self, content: str, rating: int) -> Dict:
        sentiment_map = {5: ("very_positive", 0.9), 4: ("positive", 0.6), 3: ("neutral", 0.0), 
                        2: ("negative", -0.6), 1: ("very_negative", -0.9)}
        sent, score = sentiment_map.get(rating, ("neutral", 0.0))
        
        return {
            "sentiment": sent, "sentiment_score": score, "topics": ["general"],
            "entities": [], "keywords": [], "urgency_level": 5 if rating <= 2 else 1, "language": "es"
        }
    
    def _fallback_reply(self, rating: int, business_name: str) -> Dict:
        if rating >= 4:
            reply = f"¡Muchas gracias por tu visita a {business_name}! Nos alegra mucho que hayas tenido una buena experiencia. Esperamos verte pronto."
        else:
            reply = f"Lamentamos mucho que tu experiencia en {business_name} no haya sido la esperada. Por favor, contáctanos para que podamos resolver esto."
        
        return {"reply": reply, "alternative_replies": [], "confidence_score": 0.5, 
                "tone_analysis": {}, "key_points_addressed": []}

ai_service = AIService()
