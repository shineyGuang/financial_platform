"""数据服务"""

from core.data_manager import DataManager


class DataService:
    """数据获取服务"""
    
    def __init__(self):
        self.data_manager = DataManager()
    
    async def get_stock_basic_data(self, symbol, market='US'):
        """获取股票基础数据"""
        return await self.data_manager.get_stock_data(symbol, market)
    
    async def get_historical_data(self, symbol, period='1y', market='US'):
        """获取历史数据"""
        # 先获取股票数据，然后提取历史数据
        stock_data = await self.data_manager.get_stock_data(symbol, market)
        return stock_data.get('price_history', [])
    
    async def get_news_data(self, symbol, limit=10, market='US'):
        """获取新闻数据"""
        return await self.data_manager.get_news_data(symbol, market, limit)
    
    async def get_financial_data(self, symbol, market='US'):
        """获取财务数据"""
        return await self.data_manager.get_financial_statements(symbol)
    
    async def get_technical_indicators(self, symbol, indicators=None, market='US'):
        """获取技术指标"""
        if indicators is None:
            indicators = ['sma', 'rsi', 'macd']
        return await self.data_manager.get_technical_indicators(symbol, market)