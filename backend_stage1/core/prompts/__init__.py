"""提示词模板包"""

__version__ = "1.0.0"
__author__ = "AI Investment Platform"

# 导出主要类
from core.prompts.base_prompts import BasePromptTemplate
from core.prompts.technical_prompts import TechnicalPromptTemplate
from core.prompts.fundamental_prompts import FundamentalPromptTemplate
from core.prompts.market_prompts import MarketPromptTemplate
from core.prompts.news_prompts import NewsPromptTemplate

# 为了保持向后兼容，创建别名
TechnicalPrompts = TechnicalPromptTemplate
FundamentalPrompts = FundamentalPromptTemplate
MarketPrompts = MarketPromptTemplate
NewsPrompts = NewsPromptTemplate

__all__ = [
    'BasePromptTemplate',
    'TechnicalPromptTemplate', 
    'FundamentalPromptTemplate',
    'MarketPromptTemplate',
    'NewsPromptTemplate',
    # 别名
    'TechnicalPrompts',
    'FundamentalPrompts',
    'MarketPrompts',
    'NewsPrompts'
]