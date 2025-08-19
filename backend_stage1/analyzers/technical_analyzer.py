from typing import Dict, Any, List
from datetime import datetime
import logging
from core.base_analyzer import BaseAnalyzer, AnalysisResult
from core.data_manager import DataManager

logger = logging.getLogger(__name__)

class TechnicalAnalyzer(BaseAnalyzer):
    """技术分析器 - 集成提示词管理模块"""
    
    def __init__(self, data_manager: DataManager):
        super().__init__(data_manager)
        self.analysis_type = "technical"
    
    def get_analyzer_name(self) -> str:
        """获取分析器名称"""
        return "TechnicalAnalyzer"
    
    def get_analysis_type(self) -> str:
        """获取分析类型"""
        return "technical"
    
    def get_required_data_types(self) -> List[str]:
        """获取所需的数据类型"""
        return ["price_history", "technical_indicators"]
    
    async def analyze(self, symbol: str, market: str = "US", lang: str = "en") -> AnalysisResult:
        """执行技术分析"""
        result = AnalysisResult(self.get_analyzer_name())
        result.start()
        
        try:
            logger.info(f"📈 开始技术分析: {symbol}")
            self.update_progress(result, 10.0)
            
            # 获取数据
            data = await self.data_manager.get_stock_data(symbol, market)
            
            # 获取价格历史数据
            price_history = data.get('price_history', [])
            if not price_history:
                raise ValueError("无法获取价格历史数据")
            self.update_progress(result, 30.0)
            
            # 计算技术指标
            technical_indicators = self._calculate_technical_indicators(price_history)
            self.update_progress(result, 50.0)
            
            # 生成技术分析报告
            analysis_result = await self._generate_technical_analysis(
                symbol, price_history, technical_indicators, lang, market
            )
            self.update_progress(result, 90.0)
            
            final_result = {
                "type": self.analysis_type,
                "symbol": symbol,
                "market": market,
                "price_history": price_history,
                "technical_indicators": technical_indicators,
                "analysis": analysis_result,
                "timestamp": datetime.now().isoformat(),
                "status": "success"
            }
            
            result.complete(final_result)
            return result
            
        except Exception as e:
            logger.error(f"技术分析失败 {symbol}: {e}")
            error_result = {
                "type": self.analysis_type,
                "symbol": symbol,
                "market": market,
                "analysis": self._get_default_technical_analysis(lang, market),
                "timestamp": datetime.now().isoformat(),
                "status": "error",
                "error": str(e)
            }
            result.complete(error_result)
            return result
    
    async def _get_price_history(self, symbol: str, market: str) -> List[Dict[str, Any]]:
        """获取价格历史数据"""
        try:
            if market.upper() == 'FOREX':
                provider = self.data_manager.get_forex_provider()
            else:
                provider = self.data_manager.get_stock_provider()
            
            _, price_history = provider.get_stock_data(symbol, market)
            return price_history
        except Exception as e:
            logger.error(f"获取价格历史失败 {symbol}: {e}")
            return []
    
    def _calculate_technical_indicators(self, price_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """计算技术指标"""
        try:
            return self.data_manager.indicator_calculator.calculate_indicators(price_history)
        except Exception as e:
            logger.error(f"技术指标计算失败: {e}")
            return {}
    
    async def _generate_technical_analysis(self, symbol: str, price_history: List[Dict[str, Any]], 
                                         technical_indicators: Dict[str, Any], lang: str, market: str) -> Dict[str, Any]:
        """生成技术分析报告 - 使用新的提示词管理系统"""
        if not self.llm_client:
            return self._get_default_technical_analysis(lang, market)
        
        try:
            # 准备技术分析数据
            analysis_data = self._prepare_technical_analysis_data(symbol, price_history, technical_indicators)
            
            logger.info(f"🤖 调用大模型进行技术分析...")
            
            # 使用新的提示词管理系统
            response_content = await self.call_llm_with_prompts(
                data=analysis_data,
                lang=lang,
                market=market,
                symbol=symbol
            )
            
            if response_content:
                return self._parse_technical_llm_response(response_content, lang)
            else:
                return self._get_default_technical_analysis(lang, market)
                
        except Exception as e:
            logger.error(f"技术分析生成失败: {e}")
            return self._get_default_technical_analysis(lang, market)
    
    def _prepare_technical_analysis_data(self, symbol: str, price_history: List[Dict[str, Any]], 
                                       technical_indicators: Dict[str, Any]) -> str:
        """准备技术分析数据"""
        try:
            # 获取最近的价格数据
            recent_prices = price_history[-20:] if len(price_history) >= 20 else price_history
            current_price = recent_prices[-1] if recent_prices else {}
            
            # 格式化价格趋势
            price_trend = self._format_price_trend(recent_prices)
            
            # 格式化技术指标
            indicators_text = ""
            if technical_indicators:
                indicators_text = f"""
技术指标:
- RSI: {technical_indicators.get('rsi', 'N/A')}
- MACD: {technical_indicators.get('macd', 'N/A')}
- 布林带: {technical_indicators.get('bollinger_bands', 'N/A')}
- KDJ: {technical_indicators.get('kdj', 'N/A')}
- 移动平均线: {technical_indicators.get('moving_averages', 'N/A')}
"""
            
            return f"""
股票代码: {symbol}
当前价格: {current_price.get('close', 'N/A')}

{price_trend}

{indicators_text}
"""
        except Exception as e:
            logger.error(f"准备技术分析数据失败: {e}")
            return f"股票代码: {symbol}\n数据准备失败: {str(e)}"
    
    def _format_price_trend(self, recent_prices: List[Dict[str, Any]]) -> str:
        """格式化价格趋势"""
        if not recent_prices:
            return "价格趋势: 无数据"
        
        try:
            trend_text = "最近价格趋势:\n"
            for i, price in enumerate(recent_prices[-5:]):
                date = price.get('date', f'Day {i+1}')
                close = price.get('close', 'N/A')
                trend_text += f"- {date}: {close}\n"
            return trend_text
        except Exception:
            return "价格趋势: 格式化失败"
    
    def _parse_technical_llm_response(self, response_content: str, lang: str) -> Dict[str, Any]:
        """解析技术分析LLM响应"""
        try:
            # 简化的解析逻辑，实际可以更复杂
            return {
                "summary": response_content[:200] + "..." if len(response_content) > 200 else response_content,
                "full_analysis": response_content,
                "trends": "基于LLM分析",
                "signals": "基于LLM分析",
                "support_resistance": "基于LLM分析",
                "forecast": "基于LLM分析"
            }
        except Exception as e:
            logger.error(f"解析LLM响应失败: {e}")
            return self._get_default_technical_analysis(lang, "")
    
    def _get_default_technical_analysis(self, lang: str, market: str) -> Dict[str, Any]:
        """获取默认技术分析结果"""
        if lang == 'zh':
            return {
                "summary": "技术分析暂时无法完成，请稍后重试。",
                "trends": "趋势分析不可用",
                "signals": "交易信号不可用", 
                "support_resistance": "支撑阻力分析不可用",
                "forecast": "短期预测不可用"
            }
        else:
            return {
                "summary": "Technical analysis temporarily unavailable, please try again later.",
                "trends": "Trend analysis unavailable",
                "signals": "Trading signals unavailable",
                "support_resistance": "Support/resistance analysis unavailable", 
                "forecast": "Short-term forecast unavailable"
            }