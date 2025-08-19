from typing import Dict, Any, List
from datetime import datetime
import logging
from core.base_analyzer import BaseAnalyzer
from core.data_manager import DataManager

logger = logging.getLogger(__name__)

class FundamentalAnalyzer(BaseAnalyzer):
    """基本面分析器 - 基于原始analysis_service.py的基本面分析逻辑"""
    
    def __init__(self, data_manager: DataManager):
        super().__init__(data_manager)  # 修复：传递 data_manager 参数
        self.analysis_type = "fundamental"
    
    def get_analyzer_name(self) -> str:  # 添加缺失的抽象方法
        """获取分析器名称"""
        return "FundamentalAnalyzer"
    
    def get_analysis_type(self) -> str:
        """返回分析类型"""
        return "fundamental"
    
    def get_required_data_types(self) -> List[str]:
        """返回所需的数据类型"""
        return ["stock_data", "financial_statements"]
    
    async def analyze(self, symbol: str, market: str = "US", lang: str = "en", **kwargs) -> Dict[str, Any]:
        """执行基本面分析"""
        try:
            print(f"💰 开始基本面分析: {symbol}")
            
            # 外汇不进行基本面分析
            if market.upper() == 'FOREX':
                return {
                    "type": self.analysis_type,
                    "symbol": symbol,
                    "market": market,
                    "analysis": self._get_forex_notice(lang),
                    "timestamp": datetime.now().isoformat(),
                    "status": "skipped",
                    "message": "外汇产品不提供基本面分析"
                }
            
            # 获取股票基础数据
            stock_data = await self._get_stock_data(symbol, market)
            
            # 获取财务报表数据
            financial_statements = await self._get_financial_statements(symbol)
            
            # 生成基本面分析报告
            analysis_result = await self._generate_fundamental_analysis(
                symbol, stock_data, financial_statements, lang, market
            )
            
            return {
                "type": self.analysis_type,
                "symbol": symbol,
                "market": market,
                "stock_data": stock_data,
                "financial_statements": financial_statements,
                "analysis": analysis_result,
                "timestamp": datetime.now().isoformat(),
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"基本面分析失败 {symbol}: {e}")
            return {
                "type": self.analysis_type,
                "symbol": symbol,
                "market": market,
                "analysis": self._get_default_fundamental_analysis(lang),
                "timestamp": datetime.now().isoformat(),
                "status": "error",
                "error": str(e)
            }
    
    async def _get_stock_data(self, symbol: str, market: str) -> Dict[str, Any]:
        """获取股票基础数据"""
        try:
            provider = self.data_manager.get_stock_provider()
            stock_data, _ = provider.get_stock_data(symbol, market)
            return stock_data
        except Exception as e:
            logger.error(f"获取股票数据失败 {symbol}: {e}")
            return {}
    
    async def _get_financial_statements(self, symbol: str) -> Dict[str, Any]:
        """获取财务报表数据 - 基于原始代码逻辑"""
        try:
            provider = self.data_manager.get_stock_provider()
            if hasattr(provider, 'get_financial_statements'):
                print(f"💰 开始获取 {symbol} 的财务报表...")
                financial_statements = provider.get_financial_statements(symbol)
                print(f"✅ 财务报表获取成功！包含: {list(financial_statements.keys())}")
                return financial_statements
            else:
                print("⚠️  当前数据提供者不支持财务报表")
                return {}
        except Exception as e:
            logger.error(f"获取财务报表失败 {symbol}: {e}")
            return {}
    
    async def _generate_fundamental_analysis(self, symbol: str, stock_data: Dict[str, Any], 
                                           financial_statements: Dict[str, Any], lang: str, market: str) -> Dict[str, Any]:
        """生成基本面分析报告 - 使用新的prompt管理系统"""
        if not self.llm_client:
            return self._get_default_fundamental_analysis(lang)
        
        try:
            # 准备分析数据
            analysis_data = self._prepare_fundamental_analysis_data(symbol, stock_data, financial_statements)
            
            # 使用新的prompt管理系统
            response_content = await self.call_llm_with_prompts(
                analysis_type="fundamental",
                symbol=symbol,
                market=market,
                lang=lang,
                analysis_data=analysis_data
            )
            
            # 解析LLM响应
            return self._parse_fundamental_llm_response(response_content, lang)
            
        except Exception as e:
            logger.error(f"基本面分析生成失败: {e}")
            return self._get_default_fundamental_analysis(lang)
    
    def _prepare_fundamental_analysis_data(self, symbol: str, stock_data: Dict[str, Any], 
                                         financial_statements: Dict[str, Any]) -> str:
        """准备基本面分析数据"""
        data_parts = []
        
        # 添加股票基础信息
        if stock_data:
            data_parts.append(f"股票代码: {symbol}")
            if 'name' in stock_data:
                data_parts.append(f"公司名称: {stock_data['name']}")
            if 'sector' in stock_data:
                data_parts.append(f"行业: {stock_data['sector']}")
            if 'market_cap' in stock_data:
                data_parts.append(f"市值: {stock_data['market_cap']}")
            if 'price' in stock_data:
                data_parts.append(f"当前价格: {stock_data['price']}")
        
        # 添加财务报表数据
        if financial_statements:
            data_parts.append("\n=== 财务报表数据 ===")
            
            # 资产负债表
            if 'balance_sheet' in financial_statements:
                data_parts.append("\n--- 资产负债表 ---")
                balance_sheet = financial_statements['balance_sheet']
                for item_name, item_data in balance_sheet.items():
                    if isinstance(item_data, dict) and 'data' in item_data:
                        latest_value, latest_date = self._get_latest_financial_value(item_data)
                        if latest_value is not None:
                            data_parts.append(f"{item_name}: {latest_value} ({latest_date})")
            
            # 利润表
            if 'income_statement' in financial_statements:
                data_parts.append("\n--- 利润表 ---")
                income_statement = financial_statements['income_statement']
                for item_name, item_data in income_statement.items():
                    if isinstance(item_data, dict) and 'data' in item_data:
                        latest_value, latest_date = self._get_latest_financial_value(item_data)
                        if latest_value is not None:
                            data_parts.append(f"{item_name}: {latest_value} ({latest_date})")
            
            # 现金流量表
            if 'cash_flow' in financial_statements:
                data_parts.append("\n--- 现金流量表 ---")
                cash_flow = financial_statements['cash_flow']
                for item_name, item_data in cash_flow.items():
                    if isinstance(item_data, dict) and 'data' in item_data:
                        latest_value, latest_date = self._get_latest_financial_value(item_data)
                        if latest_value is not None:
                            data_parts.append(f"{item_name}: {latest_value} ({latest_date})")
        
        return "\n".join(data_parts) if data_parts else f"股票代码: {symbol} (财务数据暂不可用)"
    
    def _get_latest_financial_value(self, item: dict) -> tuple:
        """获取最新的财务数据值"""
        try:
            if 'data' in item and isinstance(item['data'], list) and item['data']:
                # 获取最新的数据点
                latest_data = item['data'][0]  # 假设数据按时间倒序排列
                if isinstance(latest_data, dict):
                    value = latest_data.get('value')
                    date = latest_data.get('date', latest_data.get('period', 'N/A'))
                    return value, date
                elif isinstance(latest_data, (int, float)):
                    return latest_data, 'Latest'
            return None, None
        except Exception as e:
            logger.error(f"解析财务数据失败: {e}")
            return None, None
    
    def _parse_fundamental_llm_response(self, response_content: str, lang: str) -> Dict[str, Any]:
        """解析基本面分析LLM响应"""
        try:
            if lang == 'zh':
                health_marker = "财务健康度:"
                profit_marker = "盈利能力:"
                cash_marker = "现金流分析:"
                value_marker = "投资价值:"
            else:
                health_marker = "Financial Health:"
                profit_marker = "Profitability:"
                cash_marker = "Cash Flow Analysis:"
                value_marker = "Investment Value:"
            
            # 分割响应内容
            sections = {}
            current_section = None
            current_content = []
            
            for line in response_content.split('\n'):
                line = line.strip()
                if not line:
                    continue
                
                if health_marker in line:
                    if current_section:
                        sections[current_section] = '\n'.join(current_content)
                    current_section = 'financial_health'
                    current_content = [line.replace(health_marker, '').strip()]
                elif profit_marker in line:
                    if current_section:
                        sections[current_section] = '\n'.join(current_content)
                    current_section = 'profitability'
                    current_content = [line.replace(profit_marker, '').strip()]
                elif cash_marker in line:
                    if current_section:
                        sections[current_section] = '\n'.join(current_content)
                    current_section = 'cash_flow'
                    current_content = [line.replace(cash_marker, '').strip()]
                elif value_marker in line:
                    if current_section:
                        sections[current_section] = '\n'.join(current_content)
                    current_section = 'investment_value'
                    current_content = [line.replace(value_marker, '').strip()]
                else:
                    current_content.append(line)
            
            # 添加最后一个section
            if current_section:
                sections[current_section] = '\n'.join(current_content)
            
            # 如果没有找到标记，使用整个响应作为总结
            if not sections:
                sections = {'summary': response_content}
            
            return sections
            
        except Exception as e:
            logger.error(f"解析基本面分析响应失败: {e}")
            return {'summary': response_content}
    
    def _get_forex_notice(self, lang: str) -> Dict[str, Any]:
        """获取外汇产品提示信息"""
        if lang == 'zh':
            return {
                'summary': '外汇产品主要基于技术分析和市场情绪分析，不适用传统的基本面分析方法。'
            }
        else:
            return {
                'summary': 'Forex products are primarily based on technical analysis and market sentiment analysis, and traditional fundamental analysis methods are not applicable.'
            }
    
    def _get_default_fundamental_analysis(self, lang: str) -> Dict[str, Any]:
        """获取默认基本面分析结果"""
        if lang == 'zh':
            return {
                'summary': '基本面分析暂时不可用，请稍后重试或联系技术支持。'
            }
        else:
            return {
                'summary': 'Fundamental analysis is temporarily unavailable. Please try again later or contact technical support.'
            }