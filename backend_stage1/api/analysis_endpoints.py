"""分析接口端点"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from services.analysis_service import AnalysisService

analysis_router = APIRouter(prefix="/api/analysis", tags=["analysis"])
analysis_service = AnalysisService()

# 先定义所有的 Pydantic 模型
class AnalysisRequest(BaseModel):
    symbol: str
    types: Optional[List[str]] = ['technical', 'fundamental']
    market: Optional[str] = 'US'

class AnalysisResponse(BaseModel):
    success: bool
    task_id: Optional[str] = None
    error: Optional[str] = None

class ProgressResponse(BaseModel):
    success: bool
    progress: Optional[dict] = None
    error: Optional[str] = None

class ResultResponse(BaseModel):
    success: bool
    result: Optional[dict] = None
    error: Optional[str] = None

# 然后定义路由
@analysis_router.post("/start", response_model=AnalysisResponse)
async def start_analysis(request: AnalysisRequest):
    """开始分析"""
    try:
        task_id = analysis_service.start_analysis(request.symbol, request.types, request.market)
        return AnalysisResponse(
            success=True,
            task_id=task_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@analysis_router.get("/progress/{task_id}", response_model=ProgressResponse)
async def get_analysis_progress(task_id: str):
    """获取分析进度"""
    try:
        progress = analysis_service.get_progress(task_id)
        return ProgressResponse(
            success=True,
            progress=progress
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@analysis_router.get("/result/{task_id}", response_model=ResultResponse)
async def get_analysis_result(task_id: str):
    """获取分析结果"""
    try:
        result = analysis_service.get_result(task_id)
        return ResultResponse(
            success=True,
            result=result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))