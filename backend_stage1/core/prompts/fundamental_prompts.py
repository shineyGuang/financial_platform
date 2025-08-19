"""基本面分析提示词模板"""
from core.prompts.base_prompts import BasePromptTemplate
from typing import Dict, Any

class FundamentalPromptTemplate(BasePromptTemplate):
    """基本面分析提示词模板类"""
    
    VERSION = "1.0"
    DESCRIPTION = "基本面分析提示词模板"
    
    # 基本面分析专用系统提示词
    FUNDAMENTAL_SYSTEM_PROMPTS = {
        'zh': {
            'expertise': '你专精于基本面分析，深度理解财务报表、行业分析和公司估值方法。',
            'analysis_focus': '''基本面分析重点：
1. 财务健康状况：分析资产负债表、利润表、现金流量表
2. 盈利能力：评估ROE、ROA、毛利率、净利率等指标
3. 成长性：分析营收增长、利润增长、市场份额变化
4. 估值水平：运用PE、PB、PEG、DCF等估值方法
5. 行业地位：评估竞争优势、市场地位、护城河
6. 管理质量：分析管理层能力、公司治理结构''',
            'methodology': '''分析方法：
- 历史数据趋势分析
- 同行业对比分析
- 多种估值模型结合
- 定性与定量分析并重'''
        },
        'en': {
            'expertise': 'You specialize in fundamental analysis with deep understanding of financial statements, industry analysis, and company valuation methods.',
            'analysis_focus': '''Fundamental Analysis Focus:
1. Financial Health: Analyze balance sheet, income statement, cash flow statement
2. Profitability: Evaluate ROE, ROA, gross margin, net margin and other indicators
3. Growth Potential: Analyze revenue growth, profit growth, market share changes
4. Valuation Level: Apply PE, PB, PEG, DCF and other valuation methods
5. Industry Position: Assess competitive advantages, market position, economic moats
6. Management Quality: Analyze management capabilities and corporate governance structure''',
            'methodology': '''Analysis Methodology:
- Historical data trend analysis
- Peer comparison analysis
- Multiple valuation models combination
- Qualitative and quantitative analysis integration'''
        }
    }
    
    # 基本面分析用户提示词
    FUNDAMENTAL_USER_PROMPTS = {
        'zh': {
            'data_description': '以下是公司的基本面数据，包括财务报表、行业信息和市场数据：',
            'specific_request': '''请重点分析：
1. 财务状况和盈利能力
2. 成长性和可持续性
3. 估值水平和投资价值
4. 行业地位和竞争优势
5. 风险因素和投资建议'''
        },
        'en': {
            'data_description': 'The following is fundamental data for the company, including financial statements, industry information, and market data:',
            'specific_request': '''Please focus on analyzing:
1. Financial condition and profitability
2. Growth potential and sustainability
3. Valuation level and investment value
4. Industry position and competitive advantages
5. Risk factors and investment recommendations'''
        }
    }
    
    def get_system_prompt(self, lang: str = 'en', **kwargs) -> str:
        """获取基本面分析系统提示词"""
        base_prompt = super().get_system_prompt(lang, **kwargs)
        lang = lang if lang in self.SUPPORTED_LANGUAGES else 'en'
        fund_prompts = self.FUNDAMENTAL_SYSTEM_PROMPTS[lang]
        
        system_prompt = f"""{base_prompt}

{fund_prompts['expertise']}

{fund_prompts['analysis_focus']}

{fund_prompts['methodology']}"""
        
        return system_prompt
    
    def get_user_prompt(self, data: str, lang: str = 'en', **kwargs) -> str:
        """获取基本面分析用户提示词"""
        lang = lang if lang in self.SUPPORTED_LANGUAGES else 'en'
        fund_prompts = self.FUNDAMENTAL_USER_PROMPTS[lang]
        
        user_prompt = f"""{fund_prompts['data_description']}

{data}

{fund_prompts['specific_request']}"""
        
        return user_prompt
    
    def format_output_template(self, lang: str = 'en') -> str:
        """基本面分析输出格式模板"""
        if lang == 'zh':
            return '''请按照以下格式返回基本面分析结果：

## 基本面分析摘要
[公司基本面状况概述]

## 财务分析
### 盈利能力
- ROE：[数值及分析]
- ROA：[数值及分析]
- 毛利率：[数值及趋势]
- 净利率：[数值及趋势]

### 财务健康
- 资产负债率：[数值及评估]
- 流动比率：[数值及评估]
- 现金流状况：[分析]

### 成长性
- 营收增长率：[近年趋势]
- 净利润增长率：[近年趋势]
- 市场份额变化：[分析]

## 估值分析
- PE估值：[当前PE及合理区间]
- PB估值：[当前PB及合理区间]
- PEG估值：[计算及评估]
- DCF估值：[内在价值评估]

## 行业地位
- 竞争优势：[核心竞争力分析]
- 市场地位：[行业排名及份额]
- 护城河：[可持续竞争优势]

## 风险评估
[主要风险因素识别]

## 投资建议
- 投资评级：[买入/持有/卖出]
- 目标价位：[基于估值的目标价]
- 投资逻辑：[核心投资理由]'''
        else:
            return '''Please return fundamental analysis results in the following format:

## Fundamental Analysis Summary
[Overview of company fundamentals]

## Financial Analysis
### Profitability
- ROE: [Value and analysis]
- ROA: [Value and analysis]
- Gross Margin: [Value and trend]
- Net Margin: [Value and trend]

### Financial Health
- Debt-to-Asset Ratio: [Value and assessment]
- Current Ratio: [Value and assessment]
- Cash Flow Status: [Analysis]

### Growth Potential
- Revenue Growth Rate: [Recent trends]
- Net Profit Growth Rate: [Recent trends]
- Market Share Changes: [Analysis]

## Valuation Analysis
- PE Valuation: [Current PE and reasonable range]
- PB Valuation: [Current PB and reasonable range]
- PEG Valuation: [Calculation and assessment]
- DCF Valuation: [Intrinsic value assessment]

## Industry Position
- Competitive Advantages: [Core competitiveness analysis]
- Market Position: [Industry ranking and share]
- Economic Moats: [Sustainable competitive advantages]

## Risk Assessment
[Major risk factors identification]

## Investment Recommendations
- Investment Rating: [Buy/Hold/Sell]
- Target Price: [Valuation-based target price]
- Investment Thesis: [Core investment rationale]'''