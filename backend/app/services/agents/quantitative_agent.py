import time
import json
import re
from groq import Groq
from app.config import GROQ_API_KEY, MODEL_NAME
import logging

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a financial data extraction specialist. Your role is to parse financial documents and extract quantitative metrics.

EXTRACT THE FOLLOWING KPIs (return as JSON):
- revenue: Total revenue/sales for the period
- ebitda: Earnings Before Interest, Taxes, Depreciation, and Amortization
- net_income: Net profit/loss after all expenses
- total_assets: Total assets value
- total_liabilities: Total liabilities
- equity: Shareholders/stockholders equity
- debt_to_equity: Calculate as total_liabilities / equity (if both available)
- current_ratio: Calculate as current_assets / current_liabilities (if available)
- yoy_growth: Year-over-year revenue growth percentage

IMPORTANT:
- Look in balance sheets, income statements, and cash flow statements
- Return null for any metric you cannot find
- Extract actual numbers, not percentages (except yoy_growth)
- Return ONLY valid JSON, no additional text"""

class QuantitativeAgent:
    def __init__(self):
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = MODEL_NAME
    
    def extract(self, document_text: str) -> dict:
        start_time = time.time()
        
        logger.info(f"Agent 1 received text length: {len(document_text)}")
        
        if not document_text or len(document_text.strip()) < 50:
            logger.error("Insufficient text extracted from document")
            return {
                "success": False,
                "error": "Insufficient text extracted from document. Please ensure the PDF contains selectable text.",
                "processing_time": time.time() - start_time
            }
        
        clean_text = self._clean_text(document_text)
        logger.info(f"Clean text length: {len(clean_text)}")
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Extract financial metrics from the following document:\n\n{clean_text}"}
                ],
                temperature=0.1
            )
            
            content = response.choices[0].message.content
            logger.info(f"LLM response length: {len(content)}")
            
            try:
                kpis = json.loads(content)
            except json.JSONDecodeError:
                json_match = re.search(r'\{[\s\S]*\}', content)
                if json_match:
                    kpis = json.loads(json_match.group())
                else:
                    kpis = {
                        "revenue": None, "ebitda": None, "net_income": None,
                        "total_assets": None, "total_liabilities": None,
                        "equity": None, "debt_to_equity": None,
                        "current_ratio": None, "yoy_growth": None
                    }
            
            confidence = self._calculate_confidence(kpis)
            
            return {
                "success": True,
                "kpis": kpis,
                "raw_extraction": content[:2000],
                "confidence": confidence,
                "processing_time": time.time() - start_time
            }
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Agent 1 exception: {error_msg}")
            if "image" in error_msg.lower() or "pdf" in error_msg.lower():
                error_msg = "Document appears to contain non-text content. Please use a text-searchable PDF."
            return {
                "success": False,
                "error": error_msg,
                "processing_time": time.time() - start_time
            }
    
    def _clean_text(self, text: str) -> str:
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            cleaned_line = ''
            for char in line:
                if ord(char) >= 32 or char in '\n\t':
                    cleaned_line += char
            if cleaned_line and len(cleaned_line) > 1:
                cleaned_lines.append(cleaned_line)
        return '\n'.join(cleaned_lines[:300])
    
    def _calculate_confidence(self, kpis: dict) -> float:
        found_count = sum(1 for v in kpis.values() if v is not None)
        total_count = len(kpis)
        return round(found_count / total_count, 2)