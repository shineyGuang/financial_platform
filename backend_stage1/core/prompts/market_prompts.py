"""市场分析提示词模板"""
from core.prompts.base_prompts import BasePromptTemplate

from typing import Dict, Any

class MarketPromptTemplate(BasePromptTemplate):
    """市场分析提示词模板类"""
    
    VERSION = "1.0"
    DESCRIPTION = "市场分析提示词模板"
    
    # 市场分析专用系统提示词
    MARKET_SYSTEM_PROMPTS = {
        'zh': {
            'expertise': '你专精于市场分析，深度理解宏观经济、行业趋势和市场情绪。',
            'analysis_focus': '''市场分析重点：
1. 宏观经济环境：分析GDP、通胀、利率、货币政策等因素
2. 行业发展趋势：评估行业生命周期、政策影响、技术变革
3. 市场情绪指标：分析投资者情绪、资金流向、市场热点
4. 板块轮动：识别强势板块和资金流向变化
5. 风险偏好：评估市场风险偏好和避险情绪
6. 国际市场：关注全球市场联动和外部冲击''',
            'methodology': '''分析方法：
- 自上而下的分析框架
- 多维度数据综合分析
- 历史规律与当前环境结合
- 定量指标与定性判断并重'''
        },
        'en': {
            'expertise': 'You specialize in market analysis with deep understanding of macroeconomics, industry trends, and market sentiment.',
            'analysis_focus': '''Market Analysis Focus:
1. Macroeconomic Environment: Analyze GDP, inflation, interest rates, monetary policy and other factors
2. Industry Development Trends: Assess industry lifecycle, policy impacts, technological changes
3. Market Sentiment Indicators: Analyze investor sentiment, capital flows, market hotspots
4. Sector Rotation: Identify strong sectors and changes in capital flows
5. Risk Appetite: Assess market risk appetite and risk-aversion sentiment
6. International Markets: Monitor global market linkages and external shocks''',
            'methodology': '''Analysis Methodology:
- Top-down analytical framework
- Multi-dimensional data comprehensive analysis
- Combination of historical patterns and current environment
- Integration of quantitative indicators and qualitative judgment'''
        }
    }
    
    # 市场分析用户提示词
    MARKET_USER_PROMPTS = {
        'zh': {
            'data_description': '以下是市场相关数据，包括宏观经济指标、行业数据和市场表现：',
            'specific_request': '''请重点分析：
1. 当前市场环境和趋势
2. 宏观经济因素影响
3. 行业发展状况和前景
4. 市场情绪和资金流向
5. 投资机会和风险提示'''
        },
        'en': {
            'data_description': 'The following is market-related data, including macroeconomic indicators, industry data, and market performance:',
            'specific_request': '''Please focus on analyzing:
1. Current market environment and trends
2. Macroeconomic factor impacts
3. Industry development status and prospects
4. Market sentiment and capital flows
5. Investment opportunities and risk alerts'''
        }
    }
    
    def get_system_prompt(self, lang: str = 'en', **kwargs) -> str:
        """获取市场分析系统提示词"""
        base_prompt = super().get_system_prompt(lang, **kwargs)
        lang = lang if lang in self.SUPPORTED_LANGUAGES else 'en'
        market_prompts = self.MARKET_SYSTEM_PROMPTS[lang]
        
        system_prompt = f"""{base_prompt}

{market_prompts['expertise']}

{market_prompts['analysis_focus']}

{market_prompts['methodology']}"""
        
        return system_prompt
    
    def get_user_prompt(self, data: str, lang: str = 'en', **kwargs) -> str:
        """获取市场分析用户提示词"""
        lang = lang if lang in self.SUPPORTED_LANGUAGES else 'en'
        market_prompts = self.MARKET_USER_PROMPTS[lang]
        
        user_prompt = f"""{market_prompts['data_description']}

{data}

{market_prompts['specific_request']}"""
        
        return user_prompt
    
    def format_output_template(self, lang: str = 'en') -> str:
        """市场分析输出格式模板"""
        if lang == 'zh':
            return '''请按照以下格式返回市场分析结果：

## 市场分析摘要
[当前市场状况概述]

## 宏观环境分析
### 经济基本面
- GDP增长：[数据及趋势]
- 通胀水平：[CPI/PPI数据]
- 利率环境：[央行政策及影响]

### 政策环境
- 货币政策：[宽松/紧缩及影响]
- 财政政策：[政策方向及影响]
- 监管政策：[行业政策变化]

## 行业分析
### 行业景气度
- 景气行业：[识别及原因]
- 低迷行业：[识别及原因]
- 新兴机会：[政策或技术驱动]

### 板块轮动
- 强势板块：[表现及持续性]
- 资金流向：[主力资金动向]
- 轮动逻辑：[驱动因素分析]

## 市场情绪
### 情绪指标
- 恐慌指数：[VIX等指标]
- 资金流向：[北向资金、融资融券]
- 市场热度：[成交量、换手率]

### 投资者行为
- 机构动向：[基金、保险等配置]
- 散户情绪：[开户数、交易活跃度]
- 外资态度：[QFII、RQFII动向]

## 风险评估
### 系统性风险
[宏观经济、政策风险]

### 结构性风险
[行业、板块特定风险]

## 投资策略建议
- 配置建议：[资产配置方向]
- 行业选择：[推荐行业及理由]
- 风险控制：[仓位管理建议]
- 时机把握：[进出场时点]'''
        else:
            return '''Please return market analysis results in the following format:

## Market Analysis Summary
[Overview of current market conditions]

## Macroeconomic Environment Analysis
### Economic Fundamentals
- GDP Growth: [Data and trends]
- Inflation Level: [CPI/PPI data]
- Interest Rate Environment: [Central bank policy and impact]

### Policy Environment
- Monetary Policy: [Loose/tight and impact]
- Fiscal Policy: [Policy direction and impact]
- Regulatory Policy: [Industry policy changes]

## Industry Analysis
### Industry Prosperity
- Prosperous Industries: [Identification and reasons]
- Sluggish Industries: [Identification and reasons]
- Emerging Opportunities: [Policy or technology driven]

### Sector Rotation
- Strong Sectors: [Performance and sustainability]
- Capital Flows: [Main fund movements]
- Rotation Logic: [Driving factor analysis]

## Market Sentiment
### Sentiment Indicators
- Fear Index: [VIX and other indicators]
- Capital Flows: [Northbound funds, margin trading]
- Market Heat: [Trading volume, turnover rate]

### Investor Behavior
- Institutional Movements: [Fund, insurance allocations]
- Retail Sentiment: [Account openings, trading activity]
- Foreign Capital Attitude: [QFII, RQFII movements]

## Risk Assessment
### Systematic Risks
[Macroeconomic, policy risks]

### Structural Risks
[Industry, sector-specific risks]

## Investment Strategy Recommendations
- Allocation Advice: [Asset allocation direction]
- Industry Selection: [Recommended industries and rationale]
- Risk Control: [Position management advice]
- Timing: [Entry and exit timing]'''

