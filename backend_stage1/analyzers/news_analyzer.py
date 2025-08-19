"""新闻分析器 - 分析新闻情感和影响"""
from typing import Dict, List, Any
import asyncio
import logging
from datetime import datetime, timedelta

from core.base_analyzer import BaseAnalyzer, AnalysisResult, AnalysisStatus

logger = logging.getLogger(__name__)

class NewsAnalyzer(BaseAnalyzer):
    """新闻分析器 - 分析新闻情感和市场影响"""
    
    def __init__(self, data_manager):
        super().__init__(data_manager)  # 修复：使用正确的参数
    
    def get_analyzer_name(self) -> str:  # 添加缺失的抽象方法
        """获取分析器名称"""
        return "NewsAnalyzer"
    
    def get_analysis_type(self) -> str:
        """返回分析类型"""
        return "news"
    
    def get_required_data_types(self) -> List[str]:
        """获取所需的数据类型"""
        return ['news_data', 'social_media_data']
    
    async def analyze(self, symbol: str, data: Dict[str, Any], lang: str = "en", market: str = "US") -> AnalysisResult:
        """执行新闻分析
        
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
            
            # 获取新闻和社交媒体数据
            news_data = data.get('news_data', [])
            social_data = data.get('social_media_data', [])
            
            self._update_progress(0.3)
            
            # 分析新闻情感
            news_sentiment = await self._analyze_news_sentiment(news_data)
            
            self._update_progress(0.5)
            
            # 分析社交媒体情感
            social_sentiment = await self._analyze_social_sentiment(social_data)
            
            self._update_progress(0.7)
            
            # 分析新闻影响力
            news_impact = await self._analyze_news_impact(news_data)
            
            self._update_progress(0.8)
            
            # 使用LLM生成新闻分析报告
            llm_analysis = await self._generate_news_analysis_with_llm(
                symbol, news_sentiment, social_sentiment, news_impact, lang, market
            )
            
            # 综合情感分析
            overall_sentiment = self._calculate_overall_sentiment(
                news_sentiment, social_sentiment, news_impact
            )
            
            self._update_progress(0.9)
            
            # 生成建议
            recommendation = self._generate_sentiment_recommendation(overall_sentiment)
            
            result_data = {
                'news_sentiment': news_sentiment,
                'social_sentiment': social_sentiment,
                'news_impact': news_impact,
                'llm_analysis': llm_analysis,
                'overall_sentiment': overall_sentiment,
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
    
    async def _generate_news_analysis_with_llm(self, symbol: str, news_sentiment: Dict,
                                             social_sentiment: Dict, news_impact: Dict,
                                             lang: str, market: str) -> Dict[str, Any]:
        """使用LLM生成新闻分析报告"""
        if not self.llm_client:
            return self._get_default_news_analysis(lang)
        
        try:
            # 准备分析数据
            analysis_data = self._prepare_news_analysis_data(
                symbol, news_sentiment, social_sentiment, news_impact
            )
            
            # 使用新的prompt管理系统
            response_content = await self.call_llm_with_prompts(
                analysis_type="news",
                symbol=symbol,
                market=market,
                lang=lang,
                analysis_data=analysis_data
            )
            
            # 解析LLM响应
            return self._parse_news_llm_response(response_content, lang)
            
        except Exception as e:
            logger.error(f"新闻分析LLM生成失败: {e}")
            return self._get_default_news_analysis(lang)
    
    def _prepare_news_analysis_data(self, symbol: str, news_sentiment: Dict,
                                  social_sentiment: Dict, news_impact: Dict) -> str:
        """准备新闻分析数据"""
        data_parts = [
            f"股票代码: {symbol}",
            "\n=== 新闻情感分析 ===",
            f"情感评分: {news_sentiment.get('sentiment_score', 'N/A')}",
            f"正面新闻数量: {news_sentiment.get('positive_count', 0)}",
            f"负面新闻数量: {news_sentiment.get('negative_count', 0)}",
            f"中性新闻数量: {news_sentiment.get('neutral_count', 0)}",
            f"情感趋势: {news_sentiment.get('sentiment_trend', 'N/A')}",
            f"关键主题: {', '.join(news_sentiment.get('key_topics', []))}",
            "\n=== 社交媒体情感 ===",
            f"社交媒体情感评分: {social_sentiment.get('sentiment_score', 'N/A')}",
            f"提及次数: {social_sentiment.get('mention_count', 0)}",
            f"参与度评分: {social_sentiment.get('engagement_score', 'N/A')}",
            f"热门话题: {', '.join(social_sentiment.get('trending_topics', []))}",
            "\n=== 新闻影响力分析 ===",
            f"影响力评分: {news_impact.get('impact_score', 'N/A')}",
            f"高影响力新闻数量: {len(news_impact.get('high_impact_news', []))}",
            f"市场推动事件数量: {len(news_impact.get('market_moving_events', []))}"
        ]
        
        # 添加高影响力新闻详情
        high_impact_news = news_impact.get('high_impact_news', [])
        if high_impact_news:
            data_parts.append("\n=== 高影响力新闻 ===")
            for i, news in enumerate(high_impact_news[:3], 1):  # 最多显示3条
                title = news.get('title', f'新闻{i}')
                importance = news.get('importance', 'N/A')
                data_parts.append(f"{i}. {title} (重要性: {importance})")
        
        return "\n".join(data_parts)
    
    def _parse_news_llm_response(self, response_content: str, lang: str) -> Dict[str, Any]:
        """解析新闻分析LLM响应"""
        try:
            if lang == 'zh':
                sentiment_marker = "情感分析:"
                impact_marker = "影响评估:"
                trend_marker = "趋势预测:"
                risk_marker = "风险提示:"
            else:
                sentiment_marker = "Sentiment Analysis:"
                impact_marker = "Impact Assessment:"
                trend_marker = "Trend Forecast:"
                risk_marker = "Risk Alert:"
            
            # 分割响应内容
            sections = {}
            current_section = None
            current_content = []
            
            for line in response_content.split('\n'):
                line = line.strip()
                if not line:
                    continue
                
                if sentiment_marker in line:
                    if current_section:
                        sections[current_section] = '\n'.join(current_content)
                    current_section = 'sentiment_analysis'
                    current_content = [line.replace(sentiment_marker, '').strip()]
                elif impact_marker in line:
                    if current_section:
                        sections[current_section] = '\n'.join(current_content)
                    current_section = 'impact_assessment'
                    current_content = [line.replace(impact_marker, '').strip()]
                elif trend_marker in line:
                    if current_section:
                        sections[current_section] = '\n'.join(current_content)
                    current_section = 'trend_forecast'
                    current_content = [line.replace(trend_marker, '').strip()]
                elif risk_marker in line:
                    if current_section:
                        sections[current_section] = '\n'.join(current_content)
                    current_section = 'risk_alert'
                    current_content = [line.replace(risk_marker, '').strip()]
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
            logger.error(f"解析新闻分析响应失败: {e}")
            return {'summary': response_content}
    
    def _get_default_news_analysis(self, lang: str) -> Dict[str, Any]:
        """获取默认新闻分析结果"""
        if lang == 'zh':
            return {
                'summary': '新闻分析暂时不可用，请稍后重试或联系技术支持。'
            }
        else:
            return {
                'summary': 'News analysis is temporarily unavailable. Please try again later or contact technical support.'
            }
    
    async def _analyze_news_sentiment(self, news_data: List[Dict]) -> Dict[str, Any]:
        """分析新闻情感"""
        await asyncio.sleep(0.2)  # 模拟AI分析处理时间
        
        if not news_data:
            return {
                'sentiment_score': 0.0,
                'positive_count': 0,
                'negative_count': 0,
                'neutral_count': 0,
                'key_topics': [],
                'sentiment_trend': 'neutral'
            }
        
        # 模拟情感分析结果
        positive_count = len([n for n in news_data if n.get('sentiment', 0) > 0.1])
        negative_count = len([n for n in news_data if n.get('sentiment', 0) < -0.1])
        neutral_count = len(news_data) - positive_count - negative_count
        
        # 计算加权情感分数
        sentiment_score = sum(n.get('sentiment', 0) * n.get('importance', 1) 
                            for n in news_data) / len(news_data) if news_data else 0
        
        # 提取关键主题
        key_topics = ['财报发布', '新产品发布', '管理层变动', '行业政策']
        
        # 判断情感趋势
        if sentiment_score > 0.2:
            sentiment_trend = 'positive'
        elif sentiment_score < -0.2:
            sentiment_trend = 'negative'
        else:
            sentiment_trend = 'neutral'
        
        return {
            'sentiment_score': round(sentiment_score, 3),
            'positive_count': positive_count,
            'negative_count': negative_count,
            'neutral_count': neutral_count,
            'key_topics': key_topics,
            'sentiment_trend': sentiment_trend
        }
    
    async def _analyze_social_sentiment(self, social_data: List[Dict]) -> Dict[str, Any]:
        """分析社交媒体情感"""
        await asyncio.sleep(0.1)  # 模拟处理时间
        
        if not social_data:
            return {
                'sentiment_score': 0.0,
                'mention_count': 0,
                'engagement_score': 0.0,
                'trending_topics': []
            }
        
        # 模拟社交媒体分析
        sentiment_score = 0.15  # 轻微正面
        mention_count = len(social_data)
        engagement_score = sum(s.get('engagement', 0) for s in social_data) / len(social_data)
        trending_topics = ['股价上涨', '业绩预期', '技术创新']
        
        return {
            'sentiment_score': sentiment_score,
            'mention_count': mention_count,
            'engagement_score': engagement_score,
            'trending_topics': trending_topics
        }
    
    async def _analyze_news_impact(self, news_data: List[Dict]) -> Dict[str, Any]:
        """分析新闻影响力"""
        await asyncio.sleep(0.1)  # 模拟处理时间
        
        if not news_data:
            return {
                'impact_score': 0.0,
                'high_impact_news': [],
                'market_moving_events': []
            }
        
        # 识别高影响力新闻
        high_impact_news = [
            n for n in news_data 
            if n.get('importance', 0) > 0.7
        ]
        
        # 识别市场推动事件
        market_moving_events = [
            {'title': '季度财报超预期', 'impact': 0.8, 'type': 'earnings'},
            {'title': '新产品发布', 'impact': 0.6, 'type': 'product'}
        ]
        
        # 计算总体影响分数
        impact_score = sum(n.get('importance', 0) for n in news_data) / len(news_data) if news_data else 0
        
        return {
            'impact_score': round(impact_score, 3),
            'high_impact_news': high_impact_news[:5],  # 最多返回5条
            'market_moving_events': market_moving_events
        }
    
    def _calculate_overall_sentiment(self, news_sentiment: Dict, 
                                   social_sentiment: Dict, news_impact: Dict) -> Dict[str, Any]:
        """计算综合情感分析"""
        # 加权计算综合情感分数
        news_weight = 0.6
        social_weight = 0.3
        impact_weight = 0.1
        
        overall_score = (
            news_sentiment['sentiment_score'] * news_weight +
            social_sentiment['sentiment_score'] * social_weight +
            news_impact['impact_score'] * impact_weight
        )
        
        # 确定整体情感倾向
        if overall_score > 0.3:
            sentiment_label = '非常积极'
        elif overall_score > 0.1:
            sentiment_label = '积极'
        elif overall_score > -0.1:
            sentiment_label = '中性'
        elif overall_score > -0.3:
            sentiment_label = '消极'
        else:
            sentiment_label = '非常消极'
        
        # 计算置信度
        confidence = min(abs(overall_score) * 2, 1.0)
        
        return {
            'sentiment_score': round(overall_score, 3),
            'sentiment_label': sentiment_label,
            'confidence': round(confidence, 3),
            'news_weight': news_weight,
            'social_weight': social_weight
        }
    
    def _generate_sentiment_recommendation(self, overall_sentiment: Dict) -> Dict[str, Any]:
        """生成基于情感的建议"""
        score = overall_sentiment['sentiment_score']
        confidence = overall_sentiment['confidence']
        
        if score > 0.3:
            action = "积极关注"
            reasoning = "新闻和社交媒体情感非常积极，可能推动股价上涨"
        elif score > 0.1:
            action = "关注"
            reasoning = "整体情感偏积极，值得关注后续发展"
        elif score > -0.1:
            action = "观望"
            reasoning = "情感中性，建议观望等待更多信息"
        elif score > -0.3:
            action = "谨慎"
            reasoning = "负面情感较多，需要谨慎对待"
        else:
            action = "警惕"
            reasoning = "负面情感强烈，可能对股价产生不利影响"
        
        return {
            'action': action,
            'confidence': confidence,
            'reasoning': reasoning,
            'sentiment_impact': 'high' if abs(score) > 0.3 else 'medium' if abs(score) > 0.1 else 'low'
        }