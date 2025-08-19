"""基础分析器抽象类"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from enum import Enum
from datetime import datetime
import logging

# 导入本地配置文件
import sys
import os
# 添加backend_stage1根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from openai import OpenAI
from config import (
    LLM_PROVIDER, ZHIPU_API_KEY, ZHIPU_BASE_URL, ZHIPU_MODEL,
    OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL
)

# 导入提示词管理器
from core.prompt_manager import PromptManager

logger = logging.getLogger(__name__)

class AnalysisStatus(Enum):
    """分析状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class AnalysisResult:
    """分析结果类"""
    
    def __init__(self, analyzer_name: str, status: AnalysisStatus = None, error: str = None):
        self.analyzer_name = analyzer_name
        self.status = status or AnalysisStatus.PENDING
        self.result = None
        self.error = error
        self.start_time = None
        self.end_time = None
        self.progress = 0.0
        self.timestamp = None
    
    def start(self):
        """开始分析"""
        self.status = AnalysisStatus.RUNNING
        self.start_time = datetime.now()
        self.progress = 0.0
    
    def complete(self, result: Dict[str, Any]):
        """完成分析"""
        self.status = AnalysisStatus.COMPLETED
        self.result = result
        self.end_time = datetime.now()
        self.progress = 100.0
    
    def fail(self, error: str):
        """分析失败"""
        self.status = AnalysisStatus.FAILED
        self.error = error
        self.end_time = datetime.now()
    
    def update_progress(self, progress: float):
        """更新进度"""
        self.progress = min(100.0, max(0.0, progress))
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'analyzer_name': self.analyzer_name,
            'status': self.status.value,
            'result': self.result,
            'error': self.error,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'progress': self.progress,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

class BaseAnalyzer(ABC):
    """分析器基类 - 集成提示词管理和原始LLM功能"""
    
    def __init__(self, data_manager):
        self.data_manager = data_manager
        self.llm_client = None
        self.llm_model = None
        self.prompt_manager = PromptManager()
        self._init_llm_client()
    
    def _init_llm_client(self):
        """初始化大模型客户端（使用原始配置）"""
        try:
            if LLM_PROVIDER == 'zhipu':
                self.llm_client = OpenAI(
                    api_key=ZHIPU_API_KEY,
                    base_url=ZHIPU_BASE_URL
                )
                self.llm_model = ZHIPU_MODEL
                logger.info(f"🤖 使用智谱AI模型: {self.llm_model}")
            else:
                self.llm_client = OpenAI(
                    api_key=OPENAI_API_KEY,
                    base_url=OPENAI_BASE_URL
                )
                self.llm_model = OPENAI_MODEL
                logger.info(f"🤖 使用OpenAI模型: {self.llm_model}")
        except Exception as e:
            logger.error(f"❌ 大模型客户端初始化失败: {e}")
            self.llm_client = None
            self.llm_model = None
    
    @abstractmethod
    def get_required_data_types(self) -> List[str]:
        """获取所需的数据类型"""
        pass
    
    @abstractmethod
    async def analyze(self, symbol: str, market: str, lang: str = 'en') -> AnalysisResult:
        """执行分析"""
        pass
    
    @abstractmethod
    def get_analyzer_name(self) -> str:
        """获取分析器名称"""
        pass
    
    @abstractmethod
    def get_analysis_type(self) -> str:
        """获取分析类型（用于提示词管理）"""
        pass
    
    def update_progress(self, result: AnalysisResult, progress: float):
        """更新分析进度"""
        result.update_progress(progress)
        logger.info(f"{self.get_analyzer_name()} progress: {progress:.1f}%")
    
    async def call_llm_with_prompts(self, data: str, lang: str = 'en', **kwargs) -> Optional[str]:
        """使用提示词管理器调用大模型"""
        if not self.llm_client:
            logger.error("LLM client not initialized")
            return None
        
        try:
            # 获取系统提示词和用户提示词
            analysis_type = self.get_analysis_type()
            system_prompt = self.prompt_manager.get_system_prompt(analysis_type, lang, **kwargs)
            user_prompt = self.prompt_manager.get_user_prompt(analysis_type, data, lang, **kwargs)
            
            response = self.llm_client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            return None
    
    async def call_llm(self, prompt: str, lang: str = 'en') -> Optional[str]:
        """调用大模型（保留原始实现以兼容现有代码）"""
        if not self.llm_client:
            logger.error("LLM client not initialized")
            return None
        
        try:
            response = self.llm_client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            return None