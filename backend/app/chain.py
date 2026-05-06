import uuid
import time
import logging
from app.services.pdf_parser import PDFParser
from app.services.agents.quantitative_agent import QuantitativeAgent
from app.services.agents.qualitative_agent import QualitativeAgent
from app.services.agents.synthesizer_agent import SynthesizerAgent
from app.models import (
    AnalysisResponse, Agent1Result, Agent2Result, Agent3Result,
    KPIResult, RiskFactor, JustificationItem
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AnalysisPipeline:
    def __init__(self):
        self.pdf_parser = PDFParser()
        self.agent1 = QuantitativeAgent()
        self.agent2 = QualitativeAgent()
        self.agent3 = SynthesizerAgent()
    
    async def process(self, file_bytes: bytes) -> AnalysisResponse:
        task_id = str(uuid.uuid4())
        start_time = time.time()
        
        try:
            logger.info("Starting PDF parsing...")
            parse_result = self.pdf_parser.extract_text(file_bytes)
            logger.info(f"PDF parsing result: success={parse_result.get('success')}, chars={parse_result.get('char_count', 0)}")
            
            if not parse_result["success"]:
                return AnalysisResponse(
                    task_id=task_id,
                    status="error",
                    error=f"PDF parsing failed: {parse_result['error']}",
                    total_processing_time=time.time() - start_time
                )
            
            document_text = parse_result["text"]
            logger.info(f"Extracted text length: {len(document_text)} chars")
            logger.info(f"Text preview: {document_text[:200]}")
            
            if not document_text or len(document_text.strip()) < 50:
                return AnalysisResponse(
                    task_id=task_id,
                    status="error",
                    error="No readable text found in PDF. The document may be scanned or image-based.",
                    total_processing_time=time.time() - start_time
                )
            
            logger.info("Running Agent 1 (Quantitative Extractor)...")
            agent1_result = self.agent1.extract(document_text)
            logger.info(f"Agent 1 result: success={agent1_result.get('success')}")
            
            if not agent1_result["success"]:
                logger.error(f"Agent 1 error: {agent1_result.get('error')}")
                return AnalysisResponse(
                    task_id=task_id,
                    status="error",
                    error=f"Agent 1 failed: {agent1_result['error']}",
                    total_processing_time=time.time() - start_time
                )
            
            logger.info("Running Agent 2 (Qualitative Risk Assessor)...")
            agent2_result = self.agent2.assess(document_text)
            logger.info(f"Agent 2 result: success={agent2_result.get('success')}")
            
            if not agent2_result["success"]:
                logger.error(f"Agent 2 error: {agent2_result.get('error')}")
                return AnalysisResponse(
                    task_id=task_id,
                    status="error",
                    error=f"Agent 2 failed: {agent2_result['error']}",
                    total_processing_time=time.time() - start_time
                )
            
            logger.info("Running Agent 3 (Decision Synthesizer)...")
            agent3_result = self.agent3.synthesize(
                agent1_result["kpis"],
                agent2_result["risks"]
            )
            logger.info(f"Agent 3 result: success={agent3_result.get('success')}")
            
            if not agent3_result["success"]:
                logger.error(f"Agent 3 error: {agent3_result.get('error')}")
                return AnalysisResponse(
                    task_id=task_id,
                    status="error",
                    error=f"Agent 3 failed: {agent3_result['error']}",
                    total_processing_time=time.time() - start_time
                )
            
            kpis = agent1_result["kpis"]
            kpi_result = KPIResult(
                revenue=kpis.get("revenue"),
                ebitda=kpis.get("ebitda"),
                net_income=kpis.get("net_income"),
                total_assets=kpis.get("total_assets"),
                total_liabilities=kpis.get("total_liabilities"),
                equity=kpis.get("equity"),
                debt_to_equity=kpis.get("debt_to_equity"),
                current_ratio=kpis.get("current_ratio"),
                yoy_growth=kpis.get("yoy_growth"),
                confidence=agent1_result["confidence"]
            )
            
            agent1_response = Agent1Result(
                kpis=kpi_result,
                raw_extraction=agent1_result["raw_extraction"],
                processing_time=agent1_result["processing_time"]
            )
            
            risk_factors = []
            for r in agent2_result["risks"]:
                page_ref = r.get("page_reference")
                if page_ref is not None:
                    try:
                        if isinstance(page_ref, str):
                            import re
                            match = re.search(r'\d+', page_ref)
                            page_ref = int(match.group()) if match else None
                        else:
                            page_ref = int(page_ref)
                    except (ValueError, TypeError):
                        page_ref = None
                risk_factors.append(RiskFactor(
                    category=r.get("category", "Unknown"),
                    description=r.get("description", ""),
                    severity=r.get("severity", "low"),
                    page_reference=page_ref
                ))
            
            agent2_response = Agent2Result(
                risks=risk_factors,
                risk_summary=agent2_result["risk_summary"],
                processing_time=agent2_result["processing_time"]
            )
            
            justification_items = [
                JustificationItem(
                    point=j.get("point", ""),
                    weight=j.get("weight", "neutral")
                )
                for j in agent3_result.get("justification", [])
            ]
            
            agent3_response = Agent3Result(
                recommendation=agent3_result.get("recommendation", "Manual Review Required"),
                confidence=agent3_result.get("confidence", 0.5),
                justification=justification_items,
                risk_score=agent3_result.get("risk_score", 0.5),
                processing_time=agent3_result["processing_time"]
            )
            
            logger.info("Analysis completed successfully!")
            return AnalysisResponse(
                task_id=task_id,
                status="completed",
                agent_1=agent1_response,
                agent_2=agent2_response,
                agent_3=agent3_response,
                total_processing_time=time.time() - start_time
            )
            
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return AnalysisResponse(
                task_id=task_id,
                status="error",
                error=str(e),
                total_processing_time=time.time() - start_time
            )