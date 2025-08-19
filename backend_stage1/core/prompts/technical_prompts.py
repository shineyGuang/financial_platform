"""技术分析提示词模板"""
from core.prompts.base_prompts import BasePromptTemplate

from typing import Dict, Any

class TechnicalPromptTemplate(BasePromptTemplate):
    """技术分析提示词模板类"""
    
    VERSION = "1.0"
    DESCRIPTION = "技术分析提示词模板"
    
    # 技术分析专用系统提示词
    TECHNICAL_SYSTEM_PROMPTS = {
        'zh': {
            'expertise': '你专精于技术分析，熟练掌握各种技术指标和图表模式分析。',
            'analysis_focus': '''技术分析重点：
1. 价格趋势分析：识别上升、下降或横盘趋势
2. 支撑阻力位：确定关键的价格支撑和阻力水平
3. 技术指标：分析移动平均线、RSI、MACD、布林带等指标
4. 成交量分析：结合成交量变化验证价格走势
5. 图表形态：识别头肩顶、双顶双底、三角形等经典形态''',
            'methodology': '''分析方法：
- 多时间框架分析（日线、周线、月线）
- 技术指标组合使用
- 价量配合分析
- 风险收益比评估'''
        },
        'en': {
            'expertise': 'You specialize in technical analysis and are proficient in various technical indicators and chart pattern analysis.',
            'analysis_focus': '''Technical Analysis Focus:
1. Price Trend Analysis: Identify upward, downward, or sideways trends
2. Support and Resistance: Determine key price support and resistance levels
3. Technical Indicators: Analyze moving averages, RSI, MACD, Bollinger Bands, etc.
4. Volume Analysis: Combine volume changes to verify price movements
5. Chart Patterns: Identify classic patterns like head and shoulders, double tops/bottoms, triangles''',
            'methodology': '''Analysis Methodology:
- Multi-timeframe analysis (daily, weekly, monthly)
- Combined use of technical indicators
- Price-volume analysis
- Risk-reward ratio assessment'''
        }
    }
    
    # 技术分析用户提示词
    TECHNICAL_USER_PROMPTS = {
        'zh': {
            'data_description': '以下是股票的技术分析数据，包括价格、成交量和技术指标：',
            'specific_request': '''请重点分析：
1. 当前趋势方向和强度
2. 关键支撑阻力位
3. 技术指标信号
4. 短期和中期价格预期
5. 买卖点建议'''
        },
        'en': {
            'data_description': 'The following is technical analysis data for the stock, including price, volume, and technical indicators:',
            'specific_request': '''Please focus on analyzing:
1. Current trend direction and strength
2. Key support and resistance levels
3. Technical indicator signals
4. Short-term and medium-term price expectations
5. Buy/sell point recommendations'''
        }
    }
    
    def get_system_prompt(self, lang: str = 'en', **kwargs) -> str:
        """获取技术分析系统提示词"""
        base_prompt = super().get_system_prompt(lang, **kwargs)
        lang = lang if lang in self.SUPPORTED_LANGUAGES else 'en'
        tech_prompts = self.TECHNICAL_SYSTEM_PROMPTS[lang]
        
        system_prompt = f"""{base_prompt}

{tech_prompts['expertise']}

{tech_prompts['analysis_focus']}

{tech_prompts['methodology']}"""
        
        return system_prompt
    
    def get_user_prompt(self, data: str, lang: str = 'en', **kwargs) -> str:
        """获取技术分析用户提示词"""
        lang = lang if lang in self.SUPPORTED_LANGUAGES else 'en'
        tech_prompts = self.TECHNICAL_USER_PROMPTS[lang]
        
        user_prompt = f"""{tech_prompts['data_description']}

{data}

{tech_prompts['specific_request']}"""
        
        return user_prompt
    
    def format_output_template(self, lang: str = 'en') -> str:
        """技术分析输出格式模板"""
        if lang == 'zh':
            return '''请按照以下格式返回技术分析结果：

## 技术分析摘要
[当前技术状态概述]

## 趋势分析
- 主要趋势：[上升/下降/横盘]
- 趋势强度：[强/中/弱]
- 趋势持续性：[评估]

## 关键价位
- 支撑位：[具体价位]
- 阻力位：[具体价位]
- 突破位：[关键突破点]

## 技术指标分析
- 移动平均线：[分析]
- RSI：[数值及解读]
- MACD：[信号分析]
- 其他指标：[补充分析]

## 成交量分析
[价量关系分析]

## 交易建议
- 买入信号：[条件和价位]
- 卖出信号：[条件和价位]
- 止损位：[建议止损价位]
- 目标位：[预期目标价位]'''
        else:
            return '''Please return technical analysis results in the following format:

## Technical Analysis Summary
[Overview of current technical status]

## Trend Analysis
- Primary Trend: [Upward/Downward/Sideways]
- Trend Strength: [Strong/Medium/Weak]
- Trend Sustainability: [Assessment]

## Key Price Levels
- Support Levels: [Specific prices]
- Resistance Levels: [Specific prices]
- Breakout Levels: [Key breakout points]

## Technical Indicator Analysis
- Moving Averages: [Analysis]
- RSI: [Value and interpretation]
- MACD: [Signal analysis]
- Other Indicators: [Supplementary analysis]

## Volume Analysis
[Price-volume relationship analysis]

## Trading Recommendations
- Buy Signals: [Conditions and price levels]
- Sell Signals: [Conditions and price levels]
- Stop Loss: [Recommended stop loss levels]
- Target Levels: [Expected target prices]'''