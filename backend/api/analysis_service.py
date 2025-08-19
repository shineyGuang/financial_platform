import logging
from typing import Dict, Any, List
from datetime import datetime
from openai import OpenAI
from .data_providers import FinnhubDataProvider, AlphaVantageDataProvider, YFinanceDataProvider, ITickForexDataProvider
from .technical_indicators import TechnicalIndicatorCalculator
from .config import DATA_SOURCE, FOREX_DATA_SOURCE, LLM_PROVIDER, ZHIPU_API_KEY, ZHIPU_BASE_URL, ZHIPU_MODEL, OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL
from .data_providers import YFinanceForexDataProvider
from .google_search import get_news_from_google

logger = logging.getLogger(__name__)

class AnalysisService:
    """股票分析服务"""
    
    def __init__(self):
        self.data_providers = {
            'finnhub': FinnhubDataProvider(),
            'alpha_vantage': AlphaVantageDataProvider(),
            'yfinance': YFinanceDataProvider()
        }
        self.itick_forex_provider = ITickForexDataProvider()
        self.yfinance_forex_provider = YFinanceForexDataProvider()
        self.indicator_calculator = TechnicalIndicatorCalculator()
        self._init_llm_client()
    
    def _init_llm_client(self):
        """初始化大模型客户端"""
        try:
            if LLM_PROVIDER == 'zhipu':
                self.llm_client = OpenAI(
                    api_key=ZHIPU_API_KEY,
                    base_url=ZHIPU_BASE_URL
                )
                self.llm_model = ZHIPU_MODEL
                print(f"🤖 使用智谱AI模型: {self.llm_model}")
            else:
                self.llm_client = OpenAI(
                    api_key=OPENAI_API_KEY,
                    base_url=OPENAI_BASE_URL
                )
                self.llm_model = OPENAI_MODEL
                print(f"🤖 使用OpenAI模型: {self.llm_model}")
        except Exception as e:
            print(f"❌ 大模型客户端初始化失败: {e}")
            self.llm_client = None
            self.llm_model = None
    
    def get_stock_analysis(self, symbol: str, market: str, lang: str = 'en') -> Dict[str, Any]:
        """获取股票/外汇分析数据"""
        print(f"\n🔍 开始分析: {symbol}, 市场: {market}, 语言: {lang}")
        logger.info(f"Processing analysis for symbol: {symbol}, market: {market}, lang: {lang}")
        
        if market.upper() == 'FOREX':
            print("📈 使用外汇数据提供者")
            if FOREX_DATA_SOURCE == 'itick':
                provider = self.itick_forex_provider
            else:
                provider = self.yfinance_forex_provider
        else:
            print(f"📊 使用股票数据提供者: {DATA_SOURCE}")
            provider = self.data_providers.get(DATA_SOURCE, self.data_providers['yfinance'])
            logger.info(f"Using {DATA_SOURCE} provider for {symbol}")
        
        print("📥 获取股票数据和历史价格...")
        stock_data, price_history = provider.get_stock_data(symbol, market)
        print(f"✅ 股票数据获取成功，历史数据点数: {len(price_history)}")
        
        print("📈 计算技术指标...")
        technical_indicators = self.indicator_calculator.calculate_indicators(price_history)
        print("✅ 技术指标计算完成")
        
        financial_statements = {}
        if market.upper() != 'FOREX' and hasattr(provider, 'get_financial_statements'):
            print(f"💰 开始获取 {symbol} 的财务报表...")
            try:
                financial_statements = provider.get_financial_statements(symbol)
                print(f"✅ 财务报表获取成功！包含: {list(financial_statements.keys())}")
                logger.info(f"Retrieved financial statements for {symbol}")
            except Exception as e:
                print(f"❌ 财务报表获取失败: {e}")
                logger.error(f"Error fetching financial statements for {symbol}: {e}")
                financial_statements = {}
        else:
            if market.upper() == 'FOREX':
                print("ℹ️  外汇产品不提供财务报表")
            else:
                print("⚠️  当前数据提供者不支持财务报表")
        
        print("📰 获取相关新闻...")
        news_data = []
        try:
            news_query = f"{symbol} stock news" if market.upper() != 'FOREX' else f"{symbol} forex news"
            news_data = get_news_from_google(news_query, num_results=8)
            print(f"✅ 新闻获取成功，共 {len(news_data)} 条")
            logger.info(f"Retrieved {len(news_data)} news items for {symbol}")
        except Exception as e:
            print(f"⚠️  新闻获取失败: {e}")
            logger.error(f"Error fetching news for {symbol}: {str(e)}")
            news_data = []
        
        print("📝 生成分析报告...")
        analysis_data = self._generate_analysis_report(stock_data, price_history, technical_indicators, financial_statements, news_data, lang, market)
        
        result = {
            "stock_data": stock_data,
            "price_history": price_history,
            "technical_indicators": technical_indicators,
            "analysis": analysis_data,
            "news": news_data,
            "timestamp": datetime.now().isoformat()
        }
        
        if financial_statements:
            result["financial_statements"] = financial_statements
            print(f"💰 财务报表已添加到返回结果中")
        
        print(f"🎉 分析完成！返回数据包含: {list(result.keys())}")
        return result
    
    def _generate_analysis_report(self, stock_data: Dict[str, Any], price_history: List[Dict[str, Any]], 
                                technical_indicators: Dict[str, Any], financial_statements: Dict[str, Any], 
                                news_data: List[Dict[str, Any]], lang: str = 'en', market: str = 'US') -> Dict[str, Any]:
        """生成分析报告"""
        
        if not hasattr(self, 'llm_client') or not self.llm_client:
            return self._get_default_analysis(lang, market)
        
        try:
            analysis_data = self._prepare_analysis_data(stock_data, price_history, technical_indicators, financial_statements, news_data)
            
            system_prompt = self._build_system_prompt(lang, market)
            user_prompt = self._build_user_prompt(analysis_data, lang)
            
            print(f"🤖 调用大模型进行分析...")
            
            completion = self.llm_client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                top_p=0.7,
                temperature=0.3
            )
            
            response_content = completion.choices[0].message.content
            analysis_result = self._parse_llm_response(response_content, lang)
            
            ai_summary = self._generate_ai_summary(analysis_result, lang)
            analysis_result['ai_summary'] = ai_summary
            
            print("✅ 大模型分析完成")
            return analysis_result
            
        except Exception as e:
            print(f"❌ 大模型分析失败: {e}")
            logger.error(f"LLM analysis failed: {e}")
            default_analysis = self._get_default_analysis(lang, market)
            default_analysis['ai_summary'] = self._generate_ai_summary(default_analysis, lang)
            return default_analysis
    
    def _prepare_analysis_data(self, stock_data: Dict[str, Any], price_history: List[Dict[str, Any]], 
                             technical_indicators: Dict[str, Any], financial_statements: Dict[str, Any], 
                             news_data: List[Dict[str, Any]]) -> str:
        """准备分析数据"""
        
        latest_price = price_history[-1] if price_history else {}
        recent_prices = price_history[-30:] if len(price_history) >= 30 else price_history
        
        latest_indicators = {}
        if technical_indicators:
            for key, values in technical_indicators.items():
                if isinstance(values, list) and values:
                    latest_indicators[key] = values[-1]
        
        news_summary = ""
        if news_data:
            news_titles = [item.get('title', '') for item in news_data[:5]]
            news_summary = "; ".join(news_titles)
        
        data_summary = f"""
📊 股票基本信息:
- 代码: {stock_data.get('symbol', 'N/A')}
- 名称: {stock_data.get('name', 'N/A')}
- 当前价格: {latest_price.get('close', 'N/A')}
- 开盘价: {latest_price.get('open', 'N/A')}
- 最高价: {latest_price.get('high', 'N/A')}
- 最低价: {latest_price.get('low', 'N/A')}
- 成交量: {latest_price.get('volume', 'N/A')}

📈 技术指标:
- RSI: {latest_indicators.get('rsi', 'N/A')}
- MACD: {latest_indicators.get('macd', 'N/A')}
- MACD信号线: {latest_indicators.get('macd_signal', 'N/A')}
- MACD柱状图: {latest_indicators.get('macd_histogram', 'N/A')}
- 布林带上轨: {latest_indicators.get('bb_upper', 'N/A')}
- 布林带中轨: {latest_indicators.get('bb_middle', 'N/A')}
- 布林带下轨: {latest_indicators.get('bb_lower', 'N/A')}
- KDJ-K: {latest_indicators.get('kdj_k', 'N/A')}
- KDJ-D: {latest_indicators.get('kdj_d', 'N/A')}
- KDJ-J: {latest_indicators.get('kdj_j', 'N/A')}

近期价格趋势 (最近30天):
{self._format_price_trend(recent_prices)}

相关新闻:
{news_summary}
"""
        
        if financial_statements:
            data_summary += "\n\n📊 详细财务分析:\n"
            
            if 'balance_sheet' in financial_statements:
                balance_sheet = financial_statements['balance_sheet']
                if not balance_sheet.get('error') and balance_sheet.get('data'):
                    data_summary += "\n💰 资产负债表分析（负债情况）:\n"
                    
                    key_balance_items = [
                        'Total Assets', 'Total Liabilities Net Minority Interest', 
                        'Stockholders Equity', 'Current Assets', 'Current Liabilities',
                        'Long Term Debt', 'Cash And Cash Equivalents'
                    ]
                    
                    for item in balance_sheet['data']:
                        if isinstance(item, dict):
                            item_name = item.get('item', '')
                            if any(key in item_name for key in key_balance_items):
                                latest_year, latest_value = self._get_latest_financial_value(item)
                                if latest_year and latest_value and latest_value != "N/A":
                                    data_summary += f"- {item_name} ({latest_year}): {latest_value}\n"
            
            if 'income_statement' in financial_statements:
                income_statement = financial_statements['income_statement']
                if not income_statement.get('error') and income_statement.get('data'):
                    data_summary += "\n📈 利润表分析（盈利情况）:\n"
                    
                    key_income_items = [
                        'Total Revenue', 'Gross Profit', 'Operating Income',
                        'Net Income', 'EBITDA', 'Basic EPS'
                    ]
                    
                    for item in income_statement['data']:
                        if isinstance(item, dict):
                            item_name = item.get('item', '')
                            if any(key in item_name for key in key_income_items):
                                latest_year, latest_value = self._get_latest_financial_value(item)
                                if latest_year and latest_value and latest_value != "N/A":
                                    data_summary += f"- {item_name} ({latest_year}): {latest_value}\n"
            
            if 'cash_flow' in financial_statements:
                cash_flow = financial_statements['cash_flow']
                if not cash_flow.get('error') and cash_flow.get('data'):
                    data_summary += "\n💵 现金流量表分析（现金流情况）:\n"
                    
                    key_cashflow_items = [
                        'Operating Cash Flow', 'Investing Cash Flow', 'Financing Cash Flow',
                        'Free Cash Flow', 'Capital Expenditure'
                    ]
                    
                    for item in cash_flow['data']:
                        if isinstance(item, dict):
                            item_name = item.get('item', '')
                            if any(key in item_name for key in key_cashflow_items):
                                latest_year, latest_value = self._get_latest_financial_value(item)
                                if latest_year and latest_value and latest_value != "N/A":
                                    data_summary += f"- {item_name} ({latest_year}): {latest_value}\n"
        
        return data_summary
    
    def _format_price_trend(self, recent_prices: List[Dict[str, Any]]) -> str:
        """格式化价格趋势"""
        if not recent_prices:
            return "无数据"
        
        trend_lines = []
        for i, price in enumerate(recent_prices[-10:]):
            trend_lines.append(f"{price.get('date', 'N/A')}: {price.get('close', 'N/A')}")
        
        return "\n".join(trend_lines)
    
    def _build_system_prompt(self, lang: str, market: str) -> str:
        """构建系统提示词"""
        is_forex = market.upper() == 'FOREX'
        
        if lang == 'zh':
            if is_forex:
                return """
你是一位专业的外汇分析师，具有丰富的外汇市场分析经验。请基于提供的数据进行专业的外汇分析。

分析要求:
1. 趋势预测: 基于技术指标和价格走势，分析外汇对的未来趋势
2. 投资建议: 提供具体的交易建议，包括进场点位、止损止盈等
3. 风险评估: 分析当前市场风险和注意事项

请确保分析客观、专业，并明确指出这仅供参考，不构成投资建议。
"""
            else:
                return """
你是一位专业的股票分析师，具有丰富的股票市场分析经验。请基于提供的数据进行专业的股票分析。

分析要求:
1. 趋势预测: 基于技术指标、基本面和市场情况，分析股票的未来趋势
2. 投资建议: 提供具体的投资建议，包括买入、持有或卖出建议
3. 风险评估: 分析投资风险和市场风险

特别注意:
- 如果提供了财务报表数据，请重点分析企业的经营状况、盈利能力、财务健康度
- 结合财务指标（如营收、净利润、资产负债率、现金流等）进行基本面分析
- 评估企业的成长性和投资价值

请确保分析客观、专业，并明确指出这仅供参考，不构成投资建议。
"""
        else:
            if is_forex:
                return """
You are a professional forex analyst with extensive experience in forex market analysis. Please provide professional forex analysis based on the provided data.

Analysis requirements:
1. Trend Prediction: Analyze future trends of the forex pair based on technical indicators and price movements
2. Investment Advice: Provide specific trading recommendations, including entry points, stop-loss and take-profit levels
3. Risk Assessment: Analyze current market risks and considerations

Please ensure the analysis is objective and professional, and clearly state that this is for reference only and does not constitute investment advice.
"""
            else:
                return """
You are a professional stock analyst with extensive experience in stock market analysis. Please provide professional stock analysis based on the provided data.

Analysis requirements:
1. Trend Prediction: Analyze future trends of the stock based on technical indicators, fundamentals, and market conditions
2. Investment Advice: Provide specific investment recommendations, including buy, hold, or sell suggestions
3. Risk Assessment: Analyze investment risks and market risks

Special attention:
- If financial statement data is provided, focus on analyzing the company's operating conditions, profitability, and financial health
- Combine financial indicators (such as revenue, net profit, debt-to-asset ratio, cash flow, etc.) for fundamental analysis
- Evaluate the company's growth potential and investment value

Please ensure the analysis is objective and professional, and clearly state that this is for reference only and does not constitute investment advice.
"""
    
    def _build_user_prompt(self, analysis_data: str, lang: str) -> str:
        """构建用户提示词"""
        if lang == 'zh':
            return f"""
请基于以下数据进行专业分析:

{analysis_data}

请按照以下格式返回分析结果:

趋势预测:
[在此提供详细的趋势分析]

投资建议:
[在此提供具体的投资建议]

风险评估:
[在此提供风险分析和注意事项]
"""
        else:
            return f"""
Please provide professional analysis based on the following data:

{analysis_data}

Please return the analysis results in the following format:

Trend Prediction:
[Provide detailed trend analysis here]

Investment Advice:
[Provide specific investment recommendations here]

Risk Assessment:
[Provide risk analysis and considerations here]
"""
    
    def _parse_llm_response(self, response_content: str, lang: str) -> Dict[str, Any]:
        """解析大模型响应"""
        try:
            if lang == 'zh':
                trend_marker = "趋势预测:"
                advice_marker = "投资建议:"
                risk_marker = "风险评估:"
            else:
                trend_marker = "Trend Prediction:"
                advice_marker = "Investment Advice:"
                risk_marker = "Risk Assessment:"
            
            sections = response_content.split(trend_marker)
            if len(sections) < 2:
                raise ValueError("无法解析趋势预测部分")
            
            remaining = sections[1]
            
            advice_sections = remaining.split(advice_marker)
            if len(advice_sections) < 2:
                raise ValueError("无法解析投资建议部分")
            
            trend_prediction = advice_sections[0].strip()
            remaining = advice_sections[1]
            
            risk_sections = remaining.split(risk_marker)
            if len(risk_sections) < 2:
                raise ValueError("无法解析风险评估部分")
            
            investment_advice = risk_sections[0].strip()
            risk_assessment = risk_sections[1].strip()
            
            return {
                "trend_prediction": trend_prediction,
                "investment_advice": investment_advice,
                "risk_assessment": risk_assessment
            }
            
        except Exception as e:
            print(f"❌ 解析大模型响应失败: {e}")
            return {
                "trend_prediction": response_content[:len(response_content)//3],
                "investment_advice": response_content[len(response_content)//3:2*len(response_content)//3],
                "risk_assessment": response_content[2*len(response_content)//3:]
            }
    
    def _get_latest_financial_value(self, item: dict) -> tuple:
        """获取最新的财务数据值"""
        latest_year = None
        latest_value = None
        
        for key, value in item.items():
            if key != 'item':
                try:
                    import re
                    year_match = re.search(r'(\d{4})', key)
                    if year_match:
                        year = int(year_match.group(1))
                        if latest_year is None or year > latest_year:
                            latest_year = year
                            latest_value = value
                        elif key.isdigit() and len(key) == 4:
                            year = int(key)
                            if latest_year is None or year > latest_year:
                                latest_year = year
                                latest_value = value
                except:
                    if latest_year is None:
                        latest_year = key
                        latest_value = value
        
        return str(latest_year), latest_value
    
    def _get_default_analysis(self, lang: str, market: str) -> Dict[str, Any]:
        """获取默认分析"""
        is_forex = market.upper() == 'FOREX'
        
        if lang == 'zh':
            if is_forex:
                analysis = {
                    "trend_prediction": "综合分析，该外汇对呈现稳定态势。技术指标显示，RSI处于合理区间，MACD线显示当前趋势方向。",
                    "investment_advice": "建议关注重要经济数据发布和央行政策变化，适时调整仓位。外汇市场波动较大，请注意风险控制。",
                    "risk_assessment": "外汇市场受多种因素影响，包括经济数据、地缘政治、央行政策等。请注意，所有投资建议仅供参考。"
                }
                analysis['ai_summary'] = "该外汇对技术面稳定，建议关注经济数据变化，控制仓位风险。市场波动较大，投资需谨慎。"
            else:
                analysis = {
                    "trend_prediction": "综合分析，该公司股价呈现积极态势。技术指标显示，RSI处于健康区间，表明有上升动力；MACD线在信号线上方，为看涨信号。",
                    "investment_advice": "建议逢低买入，长期持有。基本面方面，公司盈利能力强，市场领导地位稳固。",
                    "risk_assessment": "短期内需关注市场波动风险，但长期增长潜力巨大。请注意，所有投资建议仅供参考。"
                }
                analysis['ai_summary'] = "该股票技术面积极，基本面强劲，建议逢低买入长期持有。需关注短期波动，长期潜力巨大。"
        else:
            if is_forex:
                analysis = {
                    "trend_prediction": "Based on comprehensive analysis, this forex pair shows a stable trend. Technical indicators suggest that RSI is in a reasonable range, and MACD shows the current trend direction.",
                    "investment_advice": "It is recommended to pay attention to important economic data releases and central bank policy changes, and adjust positions in a timely manner. The forex market is highly volatile, please pay attention to risk control",
                    "risk_assessment": "The forex market is affected by various factors, including economic data, geopolitics, and central bank policies. Please note that all investment advice is for reference only."
                }
                analysis['ai_summary'] = "This forex pair shows technical stability. Monitor economic data changes and control position risks. High market volatility requires cautious investment."
            else:
                analysis = {
                    "trend_prediction": "Based on a comprehensive analysis, the stock shows a positive trend. Technical indicators suggest that the RSI is in a healthy range, indicating upward momentum, and the MACD line is above the signal line, which is a bullish sign.",
                    "investment_advice": "It is recommended to buy on dips and hold for the long term. Fundamentally, the company has strong profitability and a solid market leadership position.",
                    "risk_assessment": "In the short term, it is necessary to pay attention to market volatility risks, but the long-term growth potential is significant. Please note that all investment advice is for reference only."
                }
                analysis['ai_summary'] = "Strong technical and fundamental outlook. Recommend buying on dips for long-term holding. Monitor short-term volatility while focusing on significant long-term potential."
        
        return analysis

    def _generate_ai_summary(self, analysis_result: Dict[str, Any], lang: str) -> str:
        """生成AI摘要"""
        try:
            trend = analysis_result.get('trend_prediction', '')
            advice = analysis_result.get('investment_advice', '')
            risk = analysis_result.get('risk_assessment', '')
            
            if lang == 'zh':
                summary_prompt = f"""
请基于以下三个方面的分析，生成一个简洁的投资摘要（不超过100字）：

趋势预测：{trend}

投资建议：{advice}

风险评估：{risk}

要求：
1. 摘要应该综合三个方面的关键信息
2. 突出最重要的投资要点
3. 语言简洁明了，适合快速阅读
4. 不要重复原文内容，要进行提炼和总结
"""
            else:
                summary_prompt = f"""
Please generate a concise investment summary (no more than 100 words) based on the following three aspects of analysis:

Trend Prediction: {trend}

Investment Advice: {advice}

Risk Assessment: {risk}

Requirements:
1. The summary should integrate key information from all three aspects
2. Highlight the most important investment points
3. Use concise and clear language suitable for quick reading
4. Do not repeat the original content, but refine and summarize
"""
            
            if hasattr(self, 'llm_client') and self.llm_client:
                completion = self.llm_client.chat.completions.create(
                    model=self.llm_model,
                    messages=[
                        {"role": "user", "content": summary_prompt}
                    ],
                    top_p=0.7,
                    temperature=0.5,
                    max_tokens=200
                )
                
                ai_summary = completion.choices[0].message.content.strip()
                print(f"✅ AI摘要生成完成: {ai_summary[:50]}...")
                return ai_summary
            else:
                return self._generate_simple_summary(analysis_result, lang)
                
        except Exception as e:
            print(f"❌ AI摘要生成失败: {e}")
            return self._generate_simple_summary(analysis_result, lang)
    
    def _generate_simple_summary(self, analysis_result: Dict[str, Any], lang: str) -> str:
        """生成简单摘要（备用方案）"""
        if lang == 'zh':
            return "基于技术分析和基本面研究，该标的呈现出明确的投资特征。建议投资者结合个人风险偏好和投资目标，谨慎决策。"
        else:
            return "Based on technical analysis and fundamental research, this asset shows clear investment characteristics. Investors are advised to make prudent decisions based on personal risk preferences and investment objectives."