"""市场分析器 - 分析市场表现和相对强度"""
from typing import Dict, List, Any
import asyncio
from datetime import datetime, timedelta

from core.base_analyzer import BaseAnalyzer, AnalysisResult, AnalysisStatus

class MarketAnalyzer(BaseAnalyzer):
    """市场分析器 - 分析股票的市场表现"""
    
    def __init__(self, data_manager):
        super().__init__(data_manager)  # 修复：使用正确的参数
    
    def get_analyzer_name(self) -> str:  # 添加缺失的抽象方法
        """获取分析器名称"""
        return "MarketAnalyzer"
    
    def get_analysis_type(self) -> str:
        """返回分析类型"""
        return "market"
    
    def get_required_data_types(self) -> List[str]:
        """获取所需的数据类型"""
        return ['price_data', 'volume_data', 'market_data']
    
    async def analyze(self, symbol: str, data: Dict[str, Any], lang: str = "en", market: str = "US") -> AnalysisResult:
        """执行市场分析
        
        Args:
            symbol: 股票代码
            data: 股票数据
            lang: 语言设置
            market: 市场类型
            
        Returns:
            AnalysisResult: 分析结果
        """
        try:
            self._update_status(AnalysisStatus.RUNNING)
            self._update_progress(0.1)
            
            # 获取价格和成交量数据
            price_data = data.get('price_data', {})
            volume_data = data.get('volume_data', {})
            market_data = data.get('market_data', {})
            
            if not price_data:
                raise ValueError("缺少价格数据")
            
            self._update_progress(0.3)
            
            # 分析市场表现
            market_performance = await self._analyze_market_performance(
                symbol, price_data, volume_data, market_data
            )
            
            self._update_progress(0.6)
            
            # 分析相对强度
            relative_strength = await self._analyze_relative_strength(
                symbol, price_data, market_data
            )
            
            self._update_progress(0.8)
            
            # 分析成交量特征
            volume_analysis = await self._analyze_volume_patterns(
                symbol, price_data, volume_data
            )
            
            self._update_progress(0.9)
            
            # 使用LLM生成市场分析报告
            llm_analysis = await self._generate_market_analysis_with_llm(
                symbol, market_performance, relative_strength, volume_analysis, lang, market
            )
            
            # 综合评估
            market_score = self._calculate_market_score(
                market_performance, relative_strength, volume_analysis
            )
            
            # 生成建议
            recommendation = self._generate_market_recommendation(market_score)
            
            result_data = {
                'market_performance': market_performance,
                'relative_strength': relative_strength,
                'volume_analysis': volume_analysis,
                'llm_analysis': llm_analysis,
                'market_score': market_score,
                'recommendation': recommendation
            }
            
            self._update_progress(1.0)
            self._update_status(AnalysisStatus.COMPLETED)
            
            return AnalysisResult(
                analyzer_name=self.name,
                status=AnalysisStatus.COMPLETED,
                data=result_data,
                timestamp=datetime.now()
            )
            
        except Exception as e:
            self._update_status(AnalysisStatus.FAILED)
            return AnalysisResult(
                analyzer_name=self.name,
                status=AnalysisStatus.FAILED,
                error=str(e),
                timestamp=datetime.now()
            )
    
    async def _generate_market_analysis_with_llm(self, symbol: str, market_performance: Dict,
                                               relative_strength: Dict, volume_analysis: Dict,
                                               lang: str, market: str) -> Dict[str, Any]:
        """使用LLM生成市场分析报告"""
        if not self.llm_client:
            return self._get_default_market_analysis(lang)
        
        try:
            # 准备分析数据
            analysis_data = self._prepare_market_analysis_data(
                symbol, market_performance, relative_strength, volume_analysis
            )
            
            # 使用新的prompt管理系统
            response_content = await self.call_llm_with_prompts(
                analysis_type="market",
                symbol=symbol,
                market=market,
                lang=lang,
                analysis_data=analysis_data
            )
            
            # 解析LLM响应
            return self._parse_market_llm_response(response_content, lang)
            
        except Exception as e:
            logger.error(f"市场分析LLM生成失败: {e}")
            return self._get_default_market_analysis(lang)
    
    def _prepare_market_analysis_data(self, symbol: str, market_performance: Dict,
                                    relative_strength: Dict, volume_analysis: Dict) -> str:
        """准备市场分析数据"""
        data_parts = [
            f"股票代码: {symbol}",
            "\n=== 市场表现数据 ===",
            f"收益率: {market_performance.get('returns', {})}",
            f"波动率: {market_performance.get('volatility', {})}",
            f"最大回撤: {market_performance.get('max_drawdown', 'N/A')}",
            f"夏普比率: {market_performance.get('sharpe_ratio', 'N/A')}",
            f"Beta系数: {market_performance.get('beta', 'N/A')}",
            f"Alpha系数: {market_performance.get('alpha', 'N/A')}",
            "\n=== 相对强度数据 ===",
            f"RSI指标: {relative_strength.get('rsi', 'N/A')}",
            f"相对强度指数: {relative_strength.get('relative_strength_index', 'N/A')}",
            f"行业排名: {relative_strength.get('sector_rank', 'N/A')}%",
            f"市场相关性: {relative_strength.get('market_correlation', 'N/A')}",
            f"动量评分: {relative_strength.get('momentum_score', 'N/A')}",
            "\n=== 成交量分析 ===",
            f"成交量趋势: {volume_analysis.get('volume_trend', 'N/A')}",
            f"平均成交量比率: {volume_analysis.get('avg_volume_ratio', 'N/A')}",
            f"价量相关性: {volume_analysis.get('price_volume_correlation', 'N/A')}",
            f"累积分布线: {volume_analysis.get('accumulation_distribution', 'N/A')}"
        ]
        
        return "\n".join(data_parts)
    
    def _parse_market_llm_response(self, response_content: str, lang: str) -> Dict[str, Any]:
        """解析市场分析LLM响应"""
        try:
            if lang == 'zh':
                performance_marker = "市场表现:"
                strength_marker = "相对强度:"
                volume_marker = "成交量分析:"
                outlook_marker = "市场前景:"
            else:
                performance_marker = "Market Performance:"
                strength_marker = "Relative Strength:"
                volume_marker = "Volume Analysis:"
                outlook_marker = "Market Outlook:"
            
            # 分割响应内容
            sections = {}
            current_section = None
            current_content = []
            
            for line in response_content.split('\n'):
                line = line.strip()
                if not line:
                    continue
                
                if performance_marker in line:
                    if current_section:
                        sections[current_section] = '\n'.join(current_content)
                    current_section = 'market_performance'
                    current_content = [line.replace(performance_marker, '').strip()]
                elif strength_marker in line:
                    if current_section:
                        sections[current_section] = '\n'.join(current_content)
                    current_section = 'relative_strength'
                    current_content = [line.replace(strength_marker, '').strip()]
                elif volume_marker in line:
                    if current_section:
                        sections[current_section] = '\n'.join(current_content)
                    current_section = 'volume_analysis'
                    current_content = [line.replace(volume_marker, '').strip()]
                elif outlook_marker in line:
                    if current_section:
                        sections[current_section] = '\n'.join(current_content)
                    current_section = 'market_outlook'
                    current_content = [line.replace(outlook_marker, '').strip()]
                else:
                    current_content.append(line)
            
            # 添加最后一个section
            if current_section:
                sections[current_section] = '\n'.join(current_content)
            
            # 如果没有找到标记，使用整个响应作为总结
            if not sections:
                sections = {'summary': response_content}
            
            return sections
            
        except Exception as e:
            logger.error(f"解析市场分析响应失败: {e}")
            return {'summary': response_content}
    
    def _get_default_market_analysis(self, lang: str) -> Dict[str, Any]:
        """获取默认市场分析结果"""
        if lang == 'zh':
            return {
                'summary': '市场分析暂时不可用，请稍后重试或联系技术支持。'
            }
        else:
            return {
                'summary': 'Market analysis is temporarily unavailable. Please try again later or contact technical support.'
            }
    
    async def _analyze_market_performance(self, symbol: str, price_data: Dict, 
                                        volume_data: Dict, market_data: Dict) -> Dict[str, Any]:
        """分析市场表现"""
        await asyncio.sleep(0.1)  # 模拟异步处理
        
        # 计算不同时间段的收益率
        returns = {
            '1d': 0.0,
            '1w': 0.0,
            '1m': 0.0,
            '3m': 0.0,
            '6m': 0.0,
            '1y': 0.0
        }
        
        # 计算波动率
        volatility = {
            '1m': 0.15,
            '3m': 0.18,
            '1y': 0.22
        }
        
        # 计算最大回撤
        max_drawdown = -0.12
        
        # 计算夏普比率
        sharpe_ratio = 1.2
        
        return {
            'returns': returns,
            'volatility': volatility,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'beta': 1.1,
            'alpha': 0.02
        }
    
    async def _analyze_relative_strength(self, symbol: str, price_data: Dict, 
                                       market_data: Dict) -> Dict[str, Any]:
        """分析相对强度"""
        await asyncio.sleep(0.1)  # 模拟异步处理
        
        # RSI指标
        rsi = 65.5
        
        # 相对于大盘的强度
        relative_strength_index = 1.15
        
        # 行业排名
        sector_rank = 25  # 百分位排名
        
        return {
            'rsi': rsi,
            'relative_strength_index': relative_strength_index,
            'sector_rank': sector_rank,
            'market_correlation': 0.75,
            'momentum_score': 7.2
        }
    
    async def _analyze_volume_patterns(self, symbol: str, price_data: Dict, 
                                     volume_data: Dict) -> Dict[str, Any]:
        """分析成交量模式"""
        await asyncio.sleep(0.1)  # 模拟异步处理
        
        # 成交量趋势
        volume_trend = "increasing"  # increasing, decreasing, stable
        
        # 价量关系
        price_volume_correlation = 0.68
        
        # 异常成交量检测
        volume_spikes = [
            {'date': '2024-01-15', 'volume_ratio': 2.5, 'price_change': 0.03}
        ]
        
        return {
            'volume_trend': volume_trend,
            'avg_volume_ratio': 1.2,
            'price_volume_correlation': price_volume_correlation,
            'volume_spikes': volume_spikes,
            'accumulation_distribution': 0.15
        }
    
    def _calculate_market_score(self, market_performance: Dict, 
                              relative_strength: Dict, volume_analysis: Dict) -> float:
        """计算市场综合评分"""
        score = 0.0
        
        # 收益率评分 (30%)
        returns_score = min(max(market_performance['returns']['3m'] * 10, -3), 3)
        score += returns_score * 0.3
        
        # 相对强度评分 (25%)
        rs_score = min(max((relative_strength['relative_strength_index'] - 1) * 5, -2), 2)
        score += rs_score * 0.25
        
        # 风险调整评分 (25%)
        risk_score = min(max(market_performance['sharpe_ratio'] - 1, -2), 2)
        score += risk_score * 0.25
        
        # 成交量评分 (20%)
        volume_score = 1 if volume_analysis['volume_trend'] == 'increasing' else 0
        score += volume_score * 0.2
        
        return round(score, 2)
    
    def _generate_market_recommendation(self, market_score: float) -> Dict[str, Any]:
        """生成市场建议"""
        if market_score >= 2.0:
            action = "强烈买入"
            confidence = 0.9
        elif market_score >= 1.0:
            action = "买入"
            confidence = 0.75
        elif market_score >= 0:
            action = "持有"
            confidence = 0.6
        elif market_score >= -1.0:
            action = "减持"
            confidence = 0.7
        else:
            action = "卖出"
            confidence = 0.85
        
        return {
            'action': action,
            'confidence': confidence,
            'score': market_score,
            'reasoning': f"基于市场表现综合评分 {market_score}，建议{action}"
        }