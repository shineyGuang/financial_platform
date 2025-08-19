from typing import Dict, Any, List, Optional, Union, cast, Callable, Dict

import logging
from datetime import datetime
from abc import ABC, abstractmethod

# 导入原始的数据提供者
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

from core.data_providers import (
    BaseDataProvider, FinnhubDataProvider, AlphaVantageDataProvider, 
    YFinanceDataProvider, ITickForexDataProvider, YFinanceForexDataProvider
)
from config import (
    DATA_SOURCE, FOREX_DATA_SOURCE
)
from core.technical_indicators import TechnicalIndicatorCalculator
from core.google_search import get_news_from_google

logger = logging.getLogger(__name__)

class DataCache:
    """数据缓存类"""
    
    def __init__(self, ttl_seconds: int = 300):
        self.cache = {}
        self.ttl = ttl_seconds
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存数据"""
        if key in self.cache:
            data, timestamp = self.cache[key]
            if (datetime.now() - timestamp).seconds < self.ttl:
                return data
            else:
                del self.cache[key]
        return None
    
    def set(self, key: str, value: Any) -> None:
        """设置缓存数据"""
        self.cache[key] = (value, datetime.now())
    
    def clear(self) -> None:
        """清空缓存"""
        self.cache.clear()

class DataManager:
    """统一数据管理器 - 基于原始backend代码"""
    
    def __init__(self):
        self.cache = DataCache()
        self.indicator_calculator = TechnicalIndicatorCalculator()
        
        # 初始化数据提供者（使用原始代码）
        self.stock_providers = {
            'finnhub': FinnhubDataProvider(),
            'alpha_vantage': AlphaVantageDataProvider(),
            'yfinance': YFinanceDataProvider()
        }
        
        self.forex_providers = {
            'itick': ITickForexDataProvider(),
            'yfinance': YFinanceForexDataProvider()
        }
        
        logger.info(f"DataManager initialized with stock source: {DATA_SOURCE}, forex source: {FOREX_DATA_SOURCE}")
    
    def get_stock_provider(self) -> BaseDataProvider:
        """获取股票数据提供者"""
        return self.stock_providers.get(DATA_SOURCE, self.stock_providers['yfinance'])
    
    def get_forex_provider(self) -> BaseDataProvider:
        """获取外汇数据提供者"""
        return self.forex_providers.get(FOREX_DATA_SOURCE, self.forex_providers['yfinance'])
    
    async def get_stock_data(self, symbol: str, market: str) -> Dict[str, Any]:
        """获取股票基础数据"""
        cache_key = f"stock_data_{symbol}_{market}"
        cached_data = self.cache.get(cache_key)
        if cached_data:
            return cached_data
        
        try:
            if market.upper() == 'FOREX':
                provider = self.get_forex_provider()
            else:
                provider = self.get_stock_provider()
            
            stock_data, price_history = provider.get_stock_data(symbol, market)
            
            result = {
                'stock_data': stock_data,
                'price_history': price_history
            }
            
            self.cache.set(cache_key, result)
            return result
            
        except Exception as e:
            logger.error(f"Error getting stock data for {symbol}: {e}")
            raise
    
    async def get_technical_indicators(self, symbol: str, market: str) -> Dict[str, Any]:
        """获取技术指标数据"""
        cache_key = f"technical_{symbol}_{market}"
        cached_data = self.cache.get(cache_key)
        if cached_data:
            return cached_data
        
        try:
            stock_data_result = await self.get_stock_data(symbol, market)
            price_history = stock_data_result['price_history']
            
            # 使用原始的技术指标计算器
            technical_indicators = self.indicator_calculator.calculate_indicators(price_history)
            
            self.cache.set(cache_key, technical_indicators)
            return technical_indicators
            
        except Exception as e:
            logger.error(f"Error calculating technical indicators for {symbol}: {e}")
            raise
    
    async def get_financial_statements(self, symbol: str) -> Optional[Dict[str, Any]]:
        """获取财务报表数据"""
        cache_key = f"financial_{symbol}"
        cached_data = self.cache.get(cache_key)
        if cached_data:
            return cached_data
        
        try:
            provider = self.get_stock_provider()
            # 使用getattr获取属性，如果不存在则返回None
            method = getattr(provider, 'get_financial_statements', None)
            if callable(method):  # 检查获取到的是否为可调用方法
                func = cast(Callable[[str], Optional[Dict[str, Any]]], method)
                financial_data = func(symbol)
                self.cache.set(cache_key, financial_data)
                return financial_data
            return None
            
        except Exception as e:
            logger.error(f"Error getting financial statements for {symbol}: {e}")
            return None
    
    async def get_news_data(self, symbol: str, market: str, num_results: int = 10) -> List[Dict[str, Any]]:
        """获取新闻数据"""
        cache_key = f"news_{symbol}_{market}_{num_results}"
        cached_data = self.cache.get(cache_key)
        if cached_data:
            return cached_data
        
        try:
            # 使用原始的Google搜索功能
            query = f"{symbol} stock news" if market.upper() != 'FOREX' else f"{symbol} forex news"
            news_data = get_news_from_google(query, num_results)
            
            self.cache.set(cache_key, news_data)
            return news_data
            
        except Exception as e:
            logger.error(f"Error getting news data for {symbol}: {e}")
            return []
    
    def clear_cache(self) -> None:
        """清空所有缓存"""
        self.cache.clear()
        logger.info("Data cache cleared")