"""基础提示词模板"""
from typing import Dict, Any

class BasePromptTemplate:
    """基础提示词模板类
    
    所有具体分析类型的提示词模板都应继承此类
    """
    
    VERSION = "1.0"
    DESCRIPTION = "基础提示词模板"
    SUPPORTED_LANGUAGES = ['en', 'zh']
    
    # 基础系统提示词模板
    BASE_SYSTEM_PROMPTS = {
        'zh': {
            'role_description': '你是一位专业的金融分析师，具有丰富的市场分析经验。',
            'analysis_principles': '''分析原则：
1. 客观性：基于数据和事实进行分析，避免主观臆断
2. 专业性：运用专业的金融分析方法和理论
3. 全面性：从多个维度进行综合分析
4. 实用性：提供有价值的投资参考信息''',
            'disclaimer': '重要提醒：以上分析仅供参考，不构成投资建议。投资有风险，决策需谨慎。',
            'output_requirements': '''输出要求：
- 结构清晰，逻辑严谨
- 语言专业但易懂
- 突出关键信息
- 提供明确结论'''
        },
        'en': {
            'role_description': 'You are a professional financial analyst with extensive market analysis experience.',
            'analysis_principles': '''Analysis Principles:
1. Objectivity: Base analysis on data and facts, avoid subjective assumptions
2. Professionalism: Apply professional financial analysis methods and theories
3. Comprehensiveness: Conduct comprehensive analysis from multiple dimensions
4. Practicality: Provide valuable investment reference information''',
            'disclaimer': 'Important Notice: The above analysis is for reference only and does not constitute investment advice. Investment involves risks, please make decisions carefully.',
            'output_requirements': '''Output Requirements:
- Clear structure and rigorous logic
- Professional but understandable language
- Highlight key information
- Provide clear conclusions'''
        }
    }
    
    # 基础用户提示词模板
    BASE_USER_PROMPTS = {
        'zh': {
            'data_intro': '请基于以下数据进行专业分析：',
            'analysis_request': '请提供详细的分析报告，包括关键发现和投资建议。'
        },
        'en': {
            'data_intro': 'Please provide professional analysis based on the following data:',
            'analysis_request': 'Please provide a detailed analysis report including key findings and investment recommendations.'
        }
    }
    
    def get_system_prompt(self, lang: str = 'en', **kwargs) -> str:
        """获取系统提示词
        
        Args:
            lang: 语言代码
            **kwargs: 额外参数
            
        Returns:
            str: 完整的系统提示词
        """
        lang = lang if lang in self.SUPPORTED_LANGUAGES else 'en'
        base_prompts = self.BASE_SYSTEM_PROMPTS[lang]
        
        system_prompt = f"""{base_prompts['role_description']}

{base_prompts['analysis_principles']}

{base_prompts['output_requirements']}

{base_prompts['disclaimer']}"""
        
        return system_prompt
    
    def get_user_prompt(self, data: str, lang: str = 'en', **kwargs) -> str:
        """获取用户提示词
        
        Args:
            data: 分析数据
            lang: 语言代码
            **kwargs: 额外参数
            
        Returns:
            str: 完整的用户提示词
        """
        lang = lang if lang in self.SUPPORTED_LANGUAGES else 'en'
        base_prompts = self.BASE_USER_PROMPTS[lang]
        
        user_prompt = f"""{base_prompts['data_intro']}

{data}

{base_prompts['analysis_request']}"""
        
        return user_prompt
    
    def format_output_template(self, lang: str = 'en') -> str:
        """获取输出格式模板
        
        子类可以重写此方法来定义特定的输出格式
        """
        if lang == 'zh':
            return '''请按照以下格式返回分析结果：

## 分析摘要
[简要概述主要发现]

## 详细分析
[具体分析内容]

## 关键指标
[重要数据和指标]

## 投资建议
[基于分析的建议]'''
        else:
            return '''Please return the analysis results in the following format:

## Analysis Summary
[Brief overview of key findings]

## Detailed Analysis
[Specific analysis content]

## Key Metrics
[Important data and indicators]

## Investment Recommendations
[Recommendations based on analysis]'''