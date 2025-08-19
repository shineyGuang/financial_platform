"""数据接口端点"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, Any
from services.data_service import DataService

data_router = APIRouter(prefix="/api/data", tags=["data"])
data_service = DataService()

class DataResponse(BaseModel):
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None

@data_router.get("/stock/{symbol}", response_model=DataResponse)
async def get_stock_data(
    symbol: str,
    market: str = Query(default="US", description="市场代码")
):
    """获取股票基础数据"""
    try:
        data = await data_service.get_stock_basic_data(symbol, market)
        return DataResponse(
            success=True,
            data=data
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@data_router.get("/history/{symbol}", response_model=DataResponse)
async def get_history_data(
    symbol: str, 
    period: str = Query(default="1y", description="时间周期"),
    market: str = Query(default="US", description="市场代码")
):
    """获取历史数据"""
    try:
        data = await data_service.get_historical_data(symbol, period, market)
        return DataResponse(
            success=True,
            data=data
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@data_router.get("/news/{symbol}", response_model=DataResponse)
async def get_news_data(
    symbol: str, 
    limit: int = Query(default=10, description="新闻数量限制"),
    market: str = Query(default="US", description="市场代码")
):
    """获取新闻数据"""
    try:
        data = await data_service.get_news_data(symbol, limit, market)
        return DataResponse(
            success=True,
            data=data
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))