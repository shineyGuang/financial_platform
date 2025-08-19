"""统一的提示词管理器"""
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
from core.prompts.base_prompts import BasePromptTemplate
from core.prompts import TechnicalPrompts
from core.prompts import FundamentalPrompts
from core.prompts import MarketPrompts
from core.prompts import NewsPrompts

logger = logging.getLogger(__name__)

class PromptManager:
    """统一的提示词管理器
    
    功能：
    - 集中管理所有分析类型的提示词
    - 支持参数化模板
    - 多语言支持
    - 缓存机制
    - 版本控制
    """
    
    def __init__(self):
        self.prompt_templates = {}
        self.cache = {}
        self._load_all_prompts()
        logger.info("PromptManager initialized")
    
    def _load_all_prompts(self):
        """加载所有提示词模板"""
        try:
            self.prompt_templates = {
                'base': BasePromptTemplate(),
                'technical': TechnicalPrompts(),
                'fundamental': FundamentalPrompts(),
                'market': MarketPrompts(),
                'news': NewsPrompts()
            }
            logger.info(f"Loaded {len(self.prompt_templates)} prompt templates")
        except Exception as e:
            logger.error(f"Failed to load prompt templates: {e}")
            raise
    
    def get_system_prompt(self, analysis_type: str, lang: str = 'en', **kwargs) -> str:
        """获取系统提示词
        
        Args:
            analysis_type: 分析类型 (technical, fundamental, market, news)
            lang: 语言 ('zh', 'en')
            **kwargs: 额外参数 (market, etc.)
            
        Returns:
            str: 系统提示词
        """
        cache_key = f"system_{analysis_type}_{lang}_{hash(str(kwargs))}"
        
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            template = self.prompt_templates.get(analysis_type)
            if not template:
                logger.warning(f"Unknown analysis type: {analysis_type}, using base template")
                template = self.prompt_templates['base']
            
            system_prompt = template.get_system_prompt(lang, **kwargs)
            self.cache[cache_key] = system_prompt
            
            return system_prompt
            
        except Exception as e:
            logger.error(f"Failed to get system prompt for {analysis_type}: {e}")
            return self._get_fallback_system_prompt(lang)
    
    def get_user_prompt(self, analysis_type: str, data: str, lang: str = 'en', **kwargs) -> str:
        """获取用户提示词
        
        Args:
            analysis_type: 分析类型
            data: 分析数据
            lang: 语言
            **kwargs: 额外参数
            
        Returns:
            str: 用户提示词
        """
        try:
            template = self.prompt_templates.get(analysis_type)
            if not template:
                template = self.prompt_templates['base']
            
            return template.get_user_prompt(data, lang, **kwargs)
            
        except Exception as e:
            logger.error(f"Failed to get user prompt for {analysis_type}: {e}")
            return self._get_fallback_user_prompt(data, lang)
    
    def build_messages(self, analysis_type: str, data: str, lang: str = 'en', **kwargs) -> List[Dict[str, str]]:
        """构建完整的消息列表
        
        Args:
            analysis_type: 分析类型
            data: 分析数据
            lang: 语言
            **kwargs: 额外参数
            
        Returns:
            List[Dict]: OpenAI格式的消息列表
        """
        try:
            system_prompt = self.get_system_prompt(analysis_type, lang, **kwargs)
            user_prompt = self.get_user_prompt(analysis_type, data, lang, **kwargs)
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
            
            logger.debug(f"Built messages for {analysis_type} analysis")
            return messages
            
        except Exception as e:
            logger.error(f"Failed to build messages for {analysis_type}: {e}")
            return self._get_fallback_messages(data, lang)
    
    def clear_cache(self):
        """清空缓存"""
        self.cache.clear()
        logger.info("Prompt cache cleared")
    
    def get_template_info(self, analysis_type: str) -> Dict[str, Any]:
        """获取模板信息"""
        template = self.prompt_templates.get(analysis_type)
        if not template:
            return {}
        
        return {
            'type': analysis_type,
            'supported_languages': getattr(template, 'SUPPORTED_LANGUAGES', ['en', 'zh']),
            'version': getattr(template, 'VERSION', '1.0'),
            'description': getattr(template, 'DESCRIPTION', '')
        }
    
    def _get_fallback_system_prompt(self, lang: str) -> str:
        """获取备用系统提示词"""
        if lang == 'zh':
            return "你是一位专业的金融分析师，请基于提供的数据进行客观、专业的分析。"
        else:
            return "You are a professional financial analyst. Please provide objective and professional analysis based on the provided data."
    
    def _get_fallback_user_prompt(self, data: str, lang: str) -> str:
        """获取备用用户提示词"""
        if lang == 'zh':
            return f"请分析以下数据：\n\n{data}"
        else:
            return f"Please analyze the following data:\n\n{data}"
    
    def _get_fallback_messages(self, data: str, lang: str) -> List[Dict[str, str]]:
        """获取备用消息列表"""
        return [
            {"role": "system", "content": self._get_fallback_system_prompt(lang)},
            {"role": "user", "content": self._get_fallback_user_prompt(data, lang)}
        ]