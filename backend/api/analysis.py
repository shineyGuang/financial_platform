import logging
from fastapi import APIRouter, HTTPException, Query
from .analysis_service import AnalysisService

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()
analysis_service = AnalysisService()

@router.get("/analysis", tags=["Analysis"])
async def get_analysis(symbol: str = Query(...), market: str = Query(...), lang: str = Query('en')):
    """获取股票分析数据"""
    logger.info(f"Received analysis request for symbol: {symbol}, market: {market}, lang: {lang}")

    if not symbol or not market:
        logger.error("Missing symbol or market in request")
        raise HTTPException(status_code=400, detail="Symbol and market are required.")

    try:
        response_data = analysis_service.get_stock_analysis(symbol, market, lang)
        logger.info(f"Sending response data for {symbol}")
        return response_data
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing analysis for {symbol}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")