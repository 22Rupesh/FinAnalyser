import time
import json
import re
from groq import Groq
from app.config import GROQ_API_KEY, MODEL_NAME

SYSTEM_PROMPT = """You are a qualitative risk assessment specialist. Your role is to scan financial documents for text-based risk factors.

SCAN FOR THESE RISK CATEGORIES:
1. Legal/Regulatory: Lawsuits, compliance violations, regulatory investigations
2. Management: Key person departures, leadership changes, fraud allegations
3. Operational: Supply chain disruptions, dependency on single supplier/customer, capacity issues
4. Market: Competitive threats, industry trends, commodity price risks
5. Financial: Going concern issues, liquidity problems, covenant breaches
6. Environmental: Climate risks, environmental liabilities, sustainability concerns

For each risk found, provide:
- category: One of the above categories
- description: What the risk is
- severity: "high", "medium", or "low"
- page_reference: Page number where found (if identifiable)

Return JSON array of risks found. If none found, return empty array []."""

class QualitativeAgent:
    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = MODEL_NAME
    
    def assess(self, document_text: str) -> dict:
        start_time = time.time()
        
        if not document_text or len(document_text.strip()) < 50:
            return {
                "success": False,
                "error": "Insufficient text extracted from document.",
                "processing_time": time.time() - start_time
            }
        
        clean_text = self._clean_text(document_text[:20000])
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Analyze the following document for qualitative risk factors:\n\n{clean_text}"}
                ],
                temperature=0.2
            )
            
            content = response.choices[0].message.content
            
            try:
                risks = json.loads(content)
            except json.JSONDecodeError:
                array_match = re.search(r'\[[\s\S]*\]', content)
                if array_match:
                    risks = json.loads(array_match.group())
                else:
                    risks = []
            
            risk_summary = self._generate_summary(risks)
            
            return {
                "success": True,
                "risks": risks,
                "risk_summary": risk_summary,
                "processing_time": time.time() - start_time
            }
        except Exception as e:
            error_msg = str(e)
            if "image" in error_msg.lower():
                error_msg = "Document contains images that cannot be processed."
            return {
                "success": False,
                "error": error_msg,
                "processing_time": time.time() - start_time
            }
    
    def _clean_text(self, text: str) -> str:
        lines = text.split('\n')
        cleaned_lines = [line for line in lines if len(line.strip()) > 0]
        return '\n'.join(cleaned_lines[:500])
    
    def _generate_summary(self, risks: list) -> str:
        if not risks:
            return "No significant qualitative risks identified."
        
        high_count = sum(1 for r in risks if r.get("severity") == "high")
        med_count = sum(1 for r in risks if r.get("severity") == "medium")
        
        summary = f"Found {len(risks)} risk factor(s): {high_count} high severity, {med_count} medium severity."
        return summary