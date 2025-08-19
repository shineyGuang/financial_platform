"""新闻分析提示词模板"""
from .base_prompts import BasePromptTemplate
from typing import Dict, Any

class NewsPromptTemplate(BasePromptTemplate):
    """新闻分析提示词模板类"""
    
    VERSION = "1.0"
    DESCRIPTION = "新闻分析提示词模板"
    
    def get_system_prompt(self, lang: str = 'en', **kwargs) -> str:
        """获取新闻分析系统提示词"""
        if lang == 'zh':
            return """你是一个专业的新闻分析师，擅长分析新闻对股票价格的影响。
请根据新闻内容分析其对股票的潜在影响，包括情感倾向和影响程度。"""
        else:
            return """You are a professional news analyst who specializes in analyzing the impact of news on stock prices.
Please analyze the potential impact of news content on stocks, including sentiment and impact level."""
    
    def get_user_prompt(self, data: str, lang: str = 'en', **kwargs) -> str:
        """获取新闻分析用户提示词"""
        if lang == 'zh':
            return f"""请分析以下新闻数据：

{data}

请重点分析：
1. 新闻情感倾向（正面/负面/中性）
2. 对股票价格的潜在影响
3. 影响的时间范围
4. 投资建议"""
        else:
            return f"""Please analyze the following news data:

{data}

Please focus on:
1. News sentiment (positive/negative/neutral)
2. Potential impact on stock price
3. Time range of impact
4. Investment recommendations"""