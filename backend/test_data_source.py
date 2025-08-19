import sys
import os
import pprint

# 将项目根目录添加到 sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api import config
# 直接导入数据获取函数
from api.analysis import get_yfinance_data, get_finnhub_data, get_alpha_vantage_data

# --- 在测试开始前设置代理 ---
if config.HTTP_PROXY and config.HTTPS_PROXY:
    os.environ['HTTP_PROXY'] = config.HTTP_PROXY
    os.environ['HTTPS_PROXY'] = config.HTTPS_PROXY
    print(f"Using HTTP Proxy: {os.environ.get('HTTP_PROXY')}")
    print(f"Using HTTPS Proxy: {os.environ.get('HTTPS_PROXY')}")
else:
    print("Proxies not configured. Running without proxy.")
# ---------------------------

def test_data_source(source_name, test_cases):
    """通用测试函数"""
    print(f"\n--- Testing {source_name} Data Source ---")

    if source_name == 'Finnhub' and (not config.FINNHUB_API_KEY or config.FINNHUB_API_KEY == "your_finnhub_api_key_here"):
        print("Finnhub API key not configured. Skipping tests.")
        return

    if source_name == 'Alpha Vantage' and (not config.ALPHA_VANTAGE_API_KEY or config.ALPHA_VANTAGE_API_KEY == "your_alpha_vantage_api_key_here"):
        print("Alpha Vantage API key not configured. Skipping tests.")
        return

    for symbol, market in test_cases:
        try:
            print(f"Testing {market} stock ({symbol})...")
            if source_name == 'yfinance':
                stock_data, price_history = get_yfinance_data(symbol, market)
            elif source_name == 'Finnhub':
                stock_data, price_history = get_finnhub_data(symbol, market)
            elif source_name == 'Alpha Vantage':
                stock_data, price_history = get_alpha_vantage_data(symbol, market)
            
            if stock_data and price_history:
                print(f"  [SUCCESS] {source_name} ({symbol}) test passed.")
                print("  Stock Data Example:")
                pprint.pprint(stock_data, indent=4)
                # 为了简洁，只打印价格历史记录的键和前几个值
                print("  Price History Example (first 5):")
                print(f"    Labels: {price_history['labels'][:5]}")
                print(f"    Prices: {price_history['prices'][:5]}")
            else:
                print(f"  [FAILED] {source_name} ({symbol}) test failed: No data returned.")
        except Exception as e:
            print(f"  [FAILED] {source_name} ({symbol}) test failed with an exception: {e}")

if __name__ == "__main__":
    # 定义每个数据源的测试用例
    yfinance_tests = [
        ('AAPL', 'US'),         # 美国 (Apple Inc.)
        ('600519', 'CN'),       # 中国 (贵州茅台)
        ('D05', 'SG'),          # 新加坡 (DBS Group Holdings)
        ('RY', 'CA'),           # 加拿大 (Royal Bank of Canada)
        ('BARC', 'LSE'),        # 伦敦 (Barclays PLC)
        ('0005', 'HK')          # 香港 (HSBC Holdings)
    ]
    finnhub_tests = [('AAPL', 'US'), ('600519', 'CN')]
    alpha_vantage_tests = [('IBM', 'US')] # Alpha Vantage对中国市场支持不佳

    # 一次性测试所有数据源
    print("--- Running tests for all data sources ---")
    test_data_source('yfinance', yfinance_tests)
    # test_data_source('Finnhub', finnhub_tests)
    # test_data_source('Alpha Vantage', alpha_vantage_tests)