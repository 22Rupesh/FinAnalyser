from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class AnalysisStatus(BaseModel):
    status: str
    message: str

class KPIResult(BaseModel):
    revenue: Optional[float] = None
    ebitda: Optional[float] = None
    net_income: Optional[float] = None
    total_assets: Optional[float] = None
    total_liabilities: Optional[float] = None
    equity: Optional[float] = None
    debt_to_equity: Optional[float] = None
    current_ratio: Optional[float] = None
    yoy_growth: Optional[float] = None
    confidence: float

class Agent1Result(BaseModel):
    kpis: KPIResult
    raw_extraction: str
    processing_time: float

class RiskFactor(BaseModel):
    category: str
    description: str
    severity: str
    page_reference: Optional[Any] = None

class Agent2Result(BaseModel):
    risks: List[RiskFactor]
    risk_summary: str
    processing_time: float

class JustificationItem(BaseModel):
    point: str
    weight: str

class Agent3Result(BaseModel):
    recommendation: str
    confidence: float
    justification: List[JustificationItem]
    risk_score: float
    processing_time: float

class AnalysisResponse(BaseModel):
    task_id: str
    status: str
    agent_1: Optional[Agent1Result] = None
    agent_2: Optional[Agent2Result] = None
    agent_3: Optional[Agent3Result] = None
    total_processing_time: float = 0.0
    error: Optional[str] = None