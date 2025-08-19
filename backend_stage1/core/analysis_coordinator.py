"""分析协调器 - 协调各个分析器的执行"""
from typing import Dict, List, Any, Optional
import asyncio
import uuid
from datetime import datetime, timedelta
import logging

from core.base_analyzer import BaseAnalyzer, AnalysisStatus, AnalysisResult
from core.data_manager import DataManager

logger = logging.getLogger(__name__)

class AnalysisTask:
    """分析任务类"""
    def __init__(self, task_id: str, symbol: str, analyzers: List[BaseAnalyzer]):
        self.task_id = task_id
        self.symbol = symbol
        self.analyzers = analyzers
        self.status = AnalysisStatus.PENDING
        self.progress = 0.0
        self.results = {}
        self.start_time = None
        self.end_time = None
        self.error = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'task_id': self.task_id,
            'symbol': self.symbol,
            'status': self.status.value,
            'progress': self.progress,
            'results': {name: result.to_dict() for name, result in self.results.items()},
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'error': self.error
        }

class AnalysisCoordinator:
    """分析协调器 - 管理和协调所有分析器的执行"""
    
    def __init__(self, data_manager: DataManager):
        self.data_manager = data_manager
        self.analyzers = {}
        self.tasks = {}
        self.logger = logging.getLogger(__name__)
    
    def register_analyzer(self, analyzer: BaseAnalyzer):
        """注册分析器
        
        Args:
            analyzer: 分析器实例
        """
        self.analyzers[analyzer.get_analyzer_name()] = analyzer
        self.logger.info(f"注册分析器: {analyzer.get_analyzer_name()}")
    
    async def start_analysis(self, symbol: str, analyzer_names: Optional[List[str]] = None) -> str:
        """开始分析
        
        Args:
            symbol: 股票代码
            analyzer_names: 要使用的分析器名称列表，None表示使用所有分析器
            
        Returns:
            str: 任务ID
        """
        task_id = str(uuid.uuid4())
        
        # 选择要使用的分析器
        if analyzer_names is None:
            selected_analyzers = list(self.analyzers.values())
        else:
            selected_analyzers = [self.analyzers[name] for name in analyzer_names 
                                if name in self.analyzers]
        
        if not selected_analyzers:
            raise ValueError("没有可用的分析器")
        
        # 创建分析任务
        task = AnalysisTask(task_id, symbol, selected_analyzers)
        self.tasks[task_id] = task
        
        # 异步执行分析
        asyncio.create_task(self._execute_analysis(task))
        
        self.logger.info(f"开始分析任务: {task_id}, 股票: {symbol}")
        return task_id
    
    async def _execute_analysis(self, task: AnalysisTask):
        """执行分析任务"""
        try:
            task.status = AnalysisStatus.RUNNING
            task.start_time = datetime.now()
            
            # 收集所有分析器需要的数据类型
            required_data_types = set()
            for analyzer in task.analyzers:
                required_data_types.update(analyzer.get_required_data_types())
            
            # 获取数据 - 修复：添加market参数
            self.logger.info(f"获取数据: {task.symbol}, 类型: {list(required_data_types)}")
            data = await self.data_manager.get_stock_data(task.symbol, 'US')  # 添加默认market参数
            
            # 并行执行所有分析器
            analysis_tasks = []
            for analyzer in task.analyzers:
                # 修复：传递正确的参数
                analysis_task = self._run_analyzer(analyzer, task.symbol, 'US', 'en', data)
                analysis_tasks.append((analyzer.get_analyzer_name(), analysis_task))
            
            # 等待所有分析完成
            results = await asyncio.gather(
                *[task for _, task in analysis_tasks],
                return_exceptions=True
            )
            
            # 处理结果
            for (analyzer_name, _), result in zip(analysis_tasks, results):
                if isinstance(result, Exception):
                    self.logger.error(f"分析器 {analyzer_name} 执行失败: {result}")
                    # 修复：正确创建失败的AnalysisResult
                    failed_result = AnalysisResult(analyzer_name, AnalysisStatus.FAILED, str(result))
                    failed_result.end_time = datetime.now()
                    task.results[analyzer_name] = failed_result
                else:
                    task.results[analyzer_name] = result
            
            # 更新任务状态
            task.status = AnalysisStatus.COMPLETED
            task.progress = 1.0
            task.end_time = datetime.now()
            
            self.logger.info(f"分析任务完成: {task.task_id}")
            
        except Exception as e:
            self.logger.error(f"分析任务失败: {task.task_id}, 错误: {e}")
            task.status = AnalysisStatus.FAILED
            task.error = str(e)
            task.end_time = datetime.now()

    async def _run_analyzer(self, analyzer: BaseAnalyzer, symbol: str, market: str, lang: str, data: Dict[str, Any]) -> AnalysisResult:
        """运行单个分析器"""
        try:
            self.logger.info(f"开始执行分析器: {analyzer.get_analyzer_name()}")
            # 修复：传递正确的参数顺序
            result = await analyzer.analyze(symbol, market, lang)
            result.timestamp = datetime.now()
            return result
        except Exception as e:
            self.logger.error(f"分析器 {analyzer.get_analyzer_name()} 执行失败: {e}")
            raise
    
    def get_task_progress(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取任务进度
        
        Args:
            task_id: 任务ID
            
        Returns:
            Dict[str, Any]: 任务进度信息
        """
        task = self.tasks.get(task_id)
        if not task:
            return None
        
        # 计算总体进度
        if task.status == AnalysisStatus.RUNNING:
            total_progress = 0.0
            for analyzer in task.analyzers:
                total_progress += analyzer.get_progress()
            task.progress = total_progress / len(task.analyzers) if task.analyzers else 0.0
        
        return {
            'task_id': task_id,
            'status': task.status.value,
            'progress': task.progress,
            'analyzer_progress': {
                analyzer.name: {
                    'progress': analyzer.get_progress(),
                    'status': analyzer.get_status().value
                }
                for analyzer in task.analyzers
            }
        }
    
    def get_task_result(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取任务结果
        
        Args:
            task_id: 任务ID
            
        Returns:
            Dict[str, Any]: 任务结果
        """
        task = self.tasks.get(task_id)
        if not task:
            return None
        
        return task.to_dict()
    
    def cleanup_old_tasks(self, max_age_hours: int = 24):
        """清理旧任务
        
        Args:
            max_age_hours: 最大保留时间（小时）
        """
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        
        tasks_to_remove = []
        for task_id, task in self.tasks.items():
            if task.end_time and task.end_time < cutoff_time:
                tasks_to_remove.append(task_id)
        
        for task_id in tasks_to_remove:
            del self.tasks[task_id]
        
        if tasks_to_remove:
            self.logger.info(f"清理了 {len(tasks_to_remove)} 个旧任务")