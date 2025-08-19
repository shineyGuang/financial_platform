"""分析服务"""

import uuid
import asyncio
from concurrent.futures import ThreadPoolExecutor
from core.analysis_coordinator import AnalysisCoordinator
from core.data_manager import DataManager
# 添加分析器导入
from analyzers.technical_analyzer import TechnicalAnalyzer
from analyzers.fundamental_analyzer import FundamentalAnalyzer
from analyzers.market_analyzer import MarketAnalyzer
from analyzers.news_analyzer import NewsAnalyzer


class AnalysisService:
    """分析服务"""
    
    def __init__(self):
        self.data_manager = DataManager()
        self.coordinator = AnalysisCoordinator(self.data_manager)
        self.tasks = {}  # 存储任务状态
        self.executor = ThreadPoolExecutor(max_workers=4)
        
        # 注册所有分析器
        self._register_analyzers()
    
    def _register_analyzers(self):
        """注册所有分析器"""
        try:
            # 创建并注册技术分析器
            technical_analyzer = TechnicalAnalyzer(self.data_manager)
            self.coordinator.register_analyzer(technical_analyzer)
            
            # 创建并注册基本面分析器
            fundamental_analyzer = FundamentalAnalyzer(self.data_manager)
            self.coordinator.register_analyzer(fundamental_analyzer)
            
            # 创建并注册市场分析器
            market_analyzer = MarketAnalyzer(self.data_manager)
            self.coordinator.register_analyzer(market_analyzer)
            
            # 创建并注册新闻分析器
            news_analyzer = NewsAnalyzer(self.data_manager)
            self.coordinator.register_analyzer(news_analyzer)
            
            print("✅ 所有分析器注册成功")
            
        except Exception as e:
            print(f"❌ 分析器注册失败: {e}")
            raise
    
    def start_analysis(self, symbol, analysis_types, market='US'):
        """开始分析任务"""
        task_id = str(uuid.uuid4())
        
        # 初始化任务状态
        self.tasks[task_id] = {
            'status': 'running',
            'progress': 0,
            'result': None,
            'error': None
        }
        
        # 异步执行分析 - 修复方法名
        future = self.executor.submit(
            self._run_analysis_async, task_id, symbol, analysis_types, market
        )
        
        return task_id
    
    def _run_analysis(self, task_id, symbol, analysis_types, market):
        """同步包装器，用于在线程池中运行异步分析"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(
                self._run_analysis_async(task_id, symbol, analysis_types, market)
            )
        finally:
            loop.close()
    
    async def _run_analysis_async(self, task_id, symbol, analysis_types, market):
        """异步运行分析任务"""
        try:
            print(f"🔍 开始分析任务: {task_id}, 股票: {symbol}, 类型: {analysis_types}")
            
            # 映射分析类型到分析器名称
            analyzer_mapping = {
                'technical': 'TechnicalAnalyzer',
                'fundamental': 'FundamentalAnalyzer', 
                'market': 'MarketAnalyzer',
                'news': 'NewsAnalyzer'
            }
            
            analyzer_names = [analyzer_mapping.get(t) for t in analysis_types if t in analyzer_mapping]
            if not analyzer_names:
                raise ValueError(f"无效的分析类型: {analysis_types}")
            
            print(f"📊 使用分析器: {analyzer_names}")
            
            # 修复：正确调用异步方法
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(
                    self.coordinator.start_analysis(symbol, analyzer_names)
                )
                # 获取任务结果
                task_result = self.coordinator.get_task_result(result)
                self.tasks[task_id].update({
                    'status': 'completed',
                    'progress': 100,
                    'result': task_result
                })
                print(f"✅ 分析任务完成: {task_id}")
            finally:
                loop.close()
        except Exception as e:
            print(f"❌ 分析任务失败: {task_id}, 错误: {e}")
            self.tasks[task_id].update({
                'status': 'failed',
                'error': str(e)
            })
    
    def get_progress(self, task_id):
        """获取分析进度"""
        if task_id not in self.tasks:
            raise ValueError(f"Task {task_id} not found")
        
        task = self.tasks[task_id]
        return {
            'status': task['status'],
            'progress': task['progress']
        }
    
    def get_result(self, task_id):
        """获取分析结果"""
        if task_id not in self.tasks:
            raise ValueError(f"Task {task_id} not found")
        
        task = self.tasks[task_id]
        if task['status'] != 'completed':
            raise ValueError(f"Task {task_id} is not completed yet")
        
        return task['result']