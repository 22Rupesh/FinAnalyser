import time
import json
import re
from groq import Groq
from app.config import GROQ_API_KEY, MODEL_NAME

SYSTEM_PROMPT = """You are a loan decision synthesizer. Your role is to evaluate financial metrics and risk factors to provide a loan recommendation.

EVALUATION CRITERIA:
- Strong positive: High EBITDA, low debt-to-equity (<2), positive yoy growth, good current ratio (>1.5)
- Negative indicators: Negative net income, high debt-to-equity (>3), declining revenue, low current ratio (<1)

OUTPUT FORMAT (JSON):
- recommendation: "Recommended for Approval" or "High Risk - Manual Review Required"
- confidence: 0.0 to 1.0 (based on data quality and indicators)
- justification: Array of {{"point": "...", "weight": "positive/negative/neutral"}} 
- risk_score: 0.0 to 1.0 (1.0 = highest risk)

Decision Logic:
- Strong financials + few risks = High confidence approval
- Weak financials + high risks = Manual review required
- Uncertain data = Medium confidence, recommend manual review"""

class SynthesizerAgent:
    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = MODEL_NAME
    
    def synthesize(self, kpis: dict, risks: list) -> dict:
        start_time = time.time()
        
        kpis_json = json.dumps(kpis, indent=2)
        risks_json = json.dumps(risks, indent=2)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Synthesize the following financial data and risk assessment to provide a loan decision:\n\nFINANCIAL METRICS:\n{kpis_json}\n\nRISK FACTORS:\n{risks_json}"}
                ],
                temperature=0.1
            )
            
            content = response.choices[0].message.content
            
            try:
                result = json.loads(content)
            except json.JSONDecodeError:
                json_match = re.search(r'\{[\s\S]*\}', content)
                if json_match:
                    result = json.loads(json_match.group())
                else:
                    result = self._default_decision()
            
            result["processing_time"] = time.time() - start_time
            return {"success": True, **result}
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "processing_time": time.time() - start_time
            }
    
    def _default_decision(self) -> dict:
        return {
            "recommendation": "High Risk - Manual Review Required",
            "confidence": 0.5,
            "justification": [{"point": "Unable to analyze data", "weight": "neutral"}],
            "risk_score": 0.5
        }