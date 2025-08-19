import logging
import yfinance as yf
import finnhub
import datetime
from fastapi import HTTPException
import pandas as pd
from alpha_vantage.timeseries import TimeSeries
from .config import FINNHUB_API_KEY, ALPHA_VANTAGE_API_KEY, ITICK_API_TOKEN, ITICK_BASE_URL
from typing import Tuple, Dict, Any, List
import requests
import os

logger = logging.getLogger(__name__)

class BaseDataProvider:
    """数据提供者基类"""
    
    def get_stock_data(self, symbol: str, market: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """获取股票数据和历史价格"""
        raise NotImplementedError

class FinnhubDataProvider(BaseDataProvider):
    """Finnhub数据提供者"""
    
    def __init__(self):
        self.client = finnhub.Client(api_key=FINNHUB_API_KEY)
    
    def get_stock_data(self, symbol: str, market: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        try:
            # 获取公司基本信息
            profile = self.client.company_profile2(symbol=symbol)
            if not profile:
                raise HTTPException(status_code=404, detail=f"Cannot fetch profile for symbol {symbol}")

            # 获取股票报价
            quote = self.client.quote(symbol)
            if not quote or 'c' not in quote:
                raise HTTPException(status_code=404, detail=f"Cannot fetch quote for symbol {symbol}")

            # 获取历史数据
            end_time = int(datetime.datetime.now().timestamp())
            start_time = end_time - (365 * 24 * 60 * 60)  # 一年前
            hist_data = self.client.stock_candles(symbol, 'D', start_time, end_time)
            if not hist_data or 'c' not in hist_data:
                raise HTTPException(status_code=404, detail=f"Cannot fetch history for symbol {symbol}")

            price_history = [
                {
                    "date": datetime.datetime.fromtimestamp(hist_data['t'][i]).strftime('%Y-%m-%d'),
                    "open": hist_data['o'][i],
                    "high": hist_data['h'][i],
                    "low": hist_data['l'][i],
                    "close": hist_data['c'][i]
                }
                for i in range(len(hist_data['t']))
            ]

            current_price = quote['c']
            previous_close = quote['pc']
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100 if previous_close else 0

            stock_data = {
                "name": profile.get('name', symbol),
                "symbol": symbol,
                "price": current_price,
                "change": round(change, 2),
                "change_percent": f"{change_percent:.2f}%"
            }

            return stock_data, price_history

        except finnhub.FinnhubAPIException as e:
            logger.error(f"Finnhub API exception for {symbol}: {e}")
            raise HTTPException(status_code=403, detail=f"Finnhub API Error: {e}")
        except Exception as e:
            logger.error(f"Error fetching data from Finnhub for {symbol}: {e}")
            raise HTTPException(status_code=503, detail="Error fetching data from Finnhub.")

class AlphaVantageDataProvider(BaseDataProvider):
    """Alpha Vantage数据提供者"""
    
    def __init__(self):
        self.ts = TimeSeries(key=ALPHA_VANTAGE_API_KEY, output_format='pandas')
    
    def _get_ticker_symbol(self, symbol: str, market: str) -> str:
        """根据市场调整股票代码"""
        if market.upper() == 'CN':
            if symbol.startswith('6'):
                return f"{symbol}.SHG"
            else:
                return f"{symbol}.SHE"
        return symbol
    
    def get_stock_data(self, symbol: str, market: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        try:
            ticker_symbol = self._get_ticker_symbol(symbol, market)
            data, meta_data = self.ts.get_daily(symbol=ticker_symbol, outputsize='full')

            if data.empty:
                raise HTTPException(status_code=404, detail=f"Cannot fetch data for symbol {symbol} from Alpha Vantage")

            # 数据处理
            data = data.sort_index(ascending=True)
            price_history = []
            if not data.empty:
                data.reset_index(inplace=True)
                price_history = [
                    {
                        "date": row['date'].strftime('%Y-%m-%d'),
                        "open": row['1. open'],
                        "high": row['2. high'],
                        "low": row['3. low'],
                        "close": row['4. close']
                    }
                    for index, row in data.iterrows()
                ]

            latest_data = data.iloc[-1]
            previous_data = data.iloc[-2]

            current_price = latest_data['4. close']
            previous_close = previous_data['4. close']
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100 if previous_close else 0

            stock_data = {
                "name": meta_data.get('2. Symbol', symbol),
                "symbol": symbol,
                "price": current_price,
                "change": round(change, 2),
                "change_percent": f"{change_percent:.2f}%"
            }

            return stock_data, price_history

        except Exception as e:
            logger.error(f"Error fetching data from Alpha Vantage for {symbol}: {e}")
            raise HTTPException(status_code=503, detail="Error fetching data from Alpha Vantage.")

class YFinanceDataProvider(BaseDataProvider):
    """Yahoo Finance数据提供者"""
    
    def _get_ticker_symbol(self, symbol: str, market: str) -> str:
        """根据市场调整股票代码"""
        market_upper = market.upper()
        if market_upper == 'US':
            return symbol
        elif market_upper == 'CN':
            if symbol.startswith('6'):
                ticker_symbol = f"{symbol}.SS"
            else:
                ticker_symbol = f"{symbol}.SZ"
            # A股北交所
            if symbol.startswith('4') or symbol.startswith('8'):
                ticker_symbol += '.BJ'
            return ticker_symbol
        elif market_upper == 'HK':
            return f"{int(symbol):04d}.HK"
        elif market_upper == 'SG':
            return f"{symbol}.SI"
        elif market_upper == 'CA':
            return f"{symbol}.TO"
        elif market_upper == 'LSE':
            return f"{symbol}.L"
        else:
            return symbol
    
    def get_stock_data(self, symbol: str, market: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        ticker_symbol = self._get_ticker_symbol(symbol, market)
        try:
            stock = yf.Ticker(ticker_symbol)
            info = stock.info
            
            # 检查股票是否存在 - 如果info为空或者只有很少的信息，说明股票不存在
            if not info or len(info) <= 2 or info.get('regularMarketPrice') is None:
                hist_day_data = stock.history(period="1d")
                if hist_day_data.empty:
                    raise HTTPException(status_code=404, detail=f"Stock symbol '{symbol}' not found or delisted")
                else:
                    info['currentPrice'] = hist_day_data['Close'].iloc[-1]
            
            hist_year_data = stock.history(period="1y")
            if hist_year_data.empty:
                raise HTTPException(status_code=404, detail=f"No historical data found for symbol '{symbol}'")
                
            # 如果没有currentPrice，尝试从历史数据获取
            if 'currentPrice' not in info:
                hist_day_data = stock.history(period="1d")
                if not hist_day_data.empty:
                    info['currentPrice'] = hist_day_data['Close'].iloc[-1]
                else:
                    # 没有单日数据，尝试从年数据获取
                    if not hist_year_data.empty:
                        info['currentPrice'] = hist_year_data['Close'].iloc[-1]
                    else:
                        raise HTTPException(status_code=404, detail=f"No historical data found for symbol '{symbol}'")
                        
            
            price_history = []
            hist_year_data.reset_index(inplace=True)
            price_history = [
                {
                    "date": row['Date'].strftime('%Y-%m-%d'),
                    "open": row['Open'],
                    "high": row['High'],
                    "low": row['Low'],
                    "close": row['Close']
                }
                for index, row in hist_year_data.iterrows()
            ]

            current_price = info.get('currentPrice') or info.get('regularMarketPrice')
            previous_close = info.get('previousClose', current_price)
            
            if current_price is None:
                raise HTTPException(status_code=404, detail=f"No price data available for symbol '{symbol}'")
                
            change = current_price - previous_close if previous_close else 0
            change_percent = (change / previous_close) * 100 if previous_close else 0

            stock_data = {
                "name": info.get('longName') or info.get('shortName') or symbol,
                "symbol": symbol,
                "price": current_price,
                "change": round(change, 2),
                "change_percent": f"{change_percent:.2f}%"
            }

            return stock_data, price_history

        except HTTPException:
            # 重新抛出HTTPException
            raise
        except Exception as e:
            error_msg = str(e).lower()
            # 检查是否是股票不存在的错误
            if any(keyword in error_msg for keyword in ['delisted', 'no data found', 'symbol may be delisted', 'not found']):
                logger.error(f"Stock symbol '{symbol}' not found or delisted: {e}")
                raise HTTPException(status_code=404, detail=f"Stock symbol '{symbol}' not found or delisted")
            else:
                logger.error(f"Error fetching data from yfinance for {ticker_symbol}: {e}")
                raise HTTPException(status_code=503, detail="Error fetching data from yfinance.")

    def get_financial_statements(self, symbol: str) -> Dict[str, Any]:
        """获取财务报表数据"""
        try:
            stock = yf.Ticker(symbol)
            
            # 获取财务报表数据
            balance_sheet = stock.balance_sheet
            income_stmt = stock.financials
            cash_flow = stock.cashflow
            
            print(f"\n=== 财务报表数据获取成功 for {symbol} ===")
            print(f"资产负债表数据量: {len(balance_sheet) if balance_sheet is not None and not balance_sheet.empty else 0}")
            print(f"利润表数据量: {len(income_stmt) if income_stmt is not None and not income_stmt.empty else 0}")
            print(f"现金流量表数据量: {len(cash_flow) if cash_flow is not None and not cash_flow.empty else 0}")
            
            # 格式化数据
            financial_data = {
                "balance_sheet": self._format_financial_data(balance_sheet, "资产负债表"),
                "income_statement": self._format_financial_data(income_stmt, "利润表"),
                "cash_flow": self._format_financial_data(cash_flow, "现金流量表")
            }
            
            print(f"财务报表格式化完成，返回数据结构: {list(financial_data.keys())}")
            return financial_data
            
        except Exception as e:
            print(f"❌ 获取财务报表失败 for {symbol}: {e}")
            logger.error(f"Error fetching financial statements for {symbol}: {e}")
            return {
                "balance_sheet": {"title": "资产负债表", "data": [], "error": "数据获取失败"},
                "income_statement": {"title": "利润表", "data": [], "error": "数据获取失败"},
                "cash_flow": {"title": "现金流量表", "data": [], "error": "数据获取失败"}
            }
    
    def _format_financial_data(self, df, title: str) -> Dict[str, Any]:
        """格式化财务数据"""
        if df is None or df.empty:
            print(f"⚠️  {title} 数据为空")
            return {"title": title, "data": [], "error": "暂无数据"}
        
        try:
            print(f"📊 正在格式化 {title}，原始数据形状: {df.shape}")
            # 转换为字典格式
            data = []
            for index, row in df.iterrows():
                row_data = {"item": str(index)}
                for col in df.columns:
                    if pd.notna(row[col]):
                        # 格式化数值
                        if isinstance(row[col], (int, float)):
                            if abs(row[col]) >= 1e9:
                                formatted_value = f"{row[col]/1e9:.2f}B"
                            elif abs(row[col]) >= 1e6:
                                formatted_value = f"{row[col]/1e6:.2f}M"
                            elif abs(row[col]) >= 1e3:
                                formatted_value = f"{row[col]/1e3:.2f}K"
                            else:
                                formatted_value = f"{row[col]:.2f}"
                        else:
                            formatted_value = str(row[col])
                        row_data[str(col.date())] = formatted_value
                    else:
                        row_data[str(col.date())] = "N/A"
                data.append(row_data)
            
            print(f"✅ {title} 格式化完成，包含 {len(data)} 行数据")
            return {"title": title, "data": data}
            
        except Exception as e:
            print(f"❌ {title} 格式化失败: {e}")
            logger.error(f"Error formatting financial data: {e}")
            return {"title": title, "data": [], "error": "数据格式化失败"}

class YFinanceForexDataProvider(BaseDataProvider):
    """使用yfinance获取外汇数据"""

    def get_stock_data(self, symbol: str, market: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        try:
            # yfinance外汇对格式通常为"EURUSD=X"等
            ticker_symbol = f"{symbol}=X"
            stock = yf.Ticker(ticker_symbol)
            info = stock.info

            # 检查是否有当前价格
            if not info or 'regularMarketPrice' not in info or info['regularMarketPrice'] is None:
                hist = stock.history(period="1d")
                if hist.empty:
                    raise HTTPException(status_code=404, detail=f"Forex symbol '{symbol}' not found or delisted")
                else:
                    info['currentPrice'] = hist['Close'].iloc[-1]

            if 'currentPrice' not in info:
                hist = stock.history(period="1d")
                if not hist.empty:
                    info['currentPrice'] = hist['Close'].iloc[-1]
                else:
                    raise HTTPException(status_code=404, detail=f"Forex symbol '{symbol}' not found or delisted")

            hist_data = stock.history(period="1y")
            if hist_data.empty:
                raise HTTPException(status_code=404, detail=f"No historical data found for forex symbol '{symbol}'")

            hist_data.reset_index(inplace=True)
            price_history = [
                {
                    "date": row['Date'].strftime('%Y-%m-%d'),
                    "open": row['Open'],
                    "high": row['High'],
                    "low": row['Low'],
                    "close": row['Close']
                }
                for index, row in hist_data.iterrows()
            ]

            current_price = info.get('currentPrice') or info.get('regularMarketPrice')
            previous_close = info.get('previousClose', current_price)

            if current_price is None:
                raise HTTPException(status_code=404, detail=f"No price data available for forex symbol '{symbol}'")

            change = current_price - previous_close if previous_close else 0
            change_percent = (change / previous_close) * 100 if previous_close else 0

            forex_data = {
                "name": symbol,
                "symbol": symbol,
                "price": current_price,
                "change": round(change, 4),  # 外汇通常需要更高精度
                "change_percent": f"{change_percent:.2f}%"
            }

            return forex_data, price_history

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error fetching forex data from yfinance for {symbol}: {e}")
            raise HTTPException(status_code=503, detail="Error fetching forex data from yfinance.")

class ITickForexDataProvider(BaseDataProvider):
    """iTick外汇数据提供者"""
    
    def __init__(self):
        self.api_token = ITICK_API_TOKEN
        self.base_url = ITICK_BASE_URL
        self.session = requests.Session()
        
        # 设置代理（如果配置了的话）
        from .config import PROXY_CONFIG
        if PROXY_CONFIG.get('http') or PROXY_CONFIG.get('https'):
            self.session.proxies.update(PROXY_CONFIG)
    
    def get_stock_data(self, symbol: str, market: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """获取外汇数据和历史价格"""
        try:
            # 获取历史K线数据
            price_history = self._get_forex_kline_data(symbol)
            
            if not price_history:
                raise HTTPException(status_code=404, detail=f"No forex data found for symbol '{symbol}'")
            
            # 获取最新价格信息
            latest_data = price_history[-1]
            previous_data = price_history[-2] if len(price_history) > 1 else latest_data
            
            current_price = latest_data['close']
            previous_close = previous_data['close']
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100 if previous_close else 0
            
            # 构造外汇数据格式，与股票数据格式保持一致
            forex_data = {
                "name": self._get_forex_name(symbol),
                "symbol": symbol,
                "price": current_price,
                "change": round(change, 4),  # 外汇通常需要更高精度
                "change_percent": f"{change_percent:.2f}%"
            }
            
            return forex_data, price_history
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error fetching forex data from iTick for {symbol}: {e}")
            raise HTTPException(status_code=503, detail="Error fetching forex data from iTick.")
    
    def _get_forex_kline_data(self, symbol: str) -> List[Dict[str, Any]]:
        """获取外汇K线数据"""
        try:
            # 构造请求URL
            url = f"{self.base_url}/forex/kline"
            
            # 计算查询截止时间（当前时间的毫秒时间戳）
            end_time = int(datetime.datetime.now().timestamp() * 1000)
            
            params = {
                'region': 'gb',  # 市场代码
                'code': symbol,  # 外汇代码
                'kType': '8',    # 日K线
                'et': str(end_time),
                'limit': '365'   # 获取一年的数据
            }
            
            headers = {
                'accept': 'application/json',
                'token': self.api_token
            }
            
            response = self.session.get(url, params=params, headers=headers, timeout=30)
            
            if response.status_code != 200:
                logger.error(f"iTick API returned status {response.status_code}: {response.text}")
                raise HTTPException(status_code=503, detail=f"iTick API error: {response.status_code}")
            
            data = response.json()
            
            # 检查API响应
            if 'message' in data and 'Missing API key' in data['message']:
                raise HTTPException(status_code=403, detail="iTick API key is missing or invalid")
            
            if 'data' not in data or not data['data']:
                raise HTTPException(status_code=404, detail=f"No forex data found for symbol '{symbol}'")
            
            # 转换数据格式
            price_history = []
            for item in data['data']:
                # iTick返回的时间戳是毫秒，需要转换为秒
                timestamp = item['t'] / 1000 if item['t'] > 1000000000000 else item['t']
                date_str = datetime.datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d')
                
                price_history.append({
                    "date": date_str,
                    "open": float(item['o']),
                    "high": float(item['h']),
                    "low": float(item['l']),
                    "close": float(item['c'])
                })
            
            # 按日期排序
            price_history.sort(key=lambda x: x['date'])
            
            return price_history
            
        except requests.RequestException as e:
            logger.error(f"Network error when fetching forex data: {e}")
            raise HTTPException(status_code=503, detail="Network error when fetching forex data")
        except Exception as e:
            logger.error(f"Error parsing forex data: {e}")
            raise HTTPException(status_code=503, detail="Error parsing forex data")
    
    def _get_forex_name(self, symbol: str) -> str:
        """获取外汇对的显示名称"""
        forex_names = {
            'EURUSD': 'EUR/USD',
            'GBPUSD': 'GBP/USD', 
            'USDJPY': 'USD/JPY',
            'USDCHF': 'USD/CHF',
            'AUDUSD': 'AUD/USD',
            'USDCAD': 'USD/CAD',
            'NZDUSD': 'NZD/USD',
            'EURGBP': 'EUR/GBP',
            'EURJPY': 'EUR/JPY',
            'GBPJPY': 'GBP/JPY',
            'USDCNY': 'USD/CNY',
            'USDSGD': 'USD/SGD',
            'SGDUSD': 'SGD/USD',
            'CNYUSD': 'CNY/USD',
            'CADCNY': 'CAD/CNY',
            'GBPCNY': 'GBP/CNY',
            'JPYCNY': 'JPY/CNY',
            'SGDCNY': 'SGD/CNY'
        }
        return forex_names.get(symbol.upper(), symbol)