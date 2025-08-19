# backend/api/config.py

# 在此处填入您的代理服务器地址和端口
# 例如: "http://127.0.0.1:7890"
HTTP_PROXY = "http://127.0.0.1:7890"
HTTPS_PROXY = "http://127.0.0.1:7890"

# 如果您的代理需要用户名和密码，请在此处填写
# 例如: "http://user:password@host:port"
# PROXY_CONFIG = {
#     'http': 'http://user:password@host:port',
#     'https': 'https://user:password@host:port',
# }
PROXY_CONFIG = {
    'http': HTTP_PROXY,
    'https': HTTPS_PROXY,
}

# 数据源配置: 'yfinance', 'finnhub', 或 'alpha_vantage'
DATA_SOURCE = 'yfinance' # 默认为 yfinance

# Finnhub API Key, 请在此处填入您的API Key
FINNHUB_API_KEY = "d1ufn59r01qpci1cdjlgd1ufn59r01qpci1cdjm0"

# Alpha Vantage API Key
ALPHA_VANTAGE_API_KEY = "J5VQPTU4Z751DYUV"

# iTick API配置
ITICK_API_TOKEN = "cbc830f58166401aadd278af77a3575681a0ff0d96fe4d47a4539fc14ebdcb00"
ITICK_BASE_URL = "https://api.itick.org"

# 外汇数据源配置: 'yfinance' 或 'itick'
FOREX_DATA_SOURCE = 'yfinance'  # 默认为 yfinance

# 🆕 大模型API配置
# 智谱AI配置
ZHIPU_API_KEY = "897fd5bd5d99980a57e4c62e00592c53.Uz5xSqkcuTKwRLGv"  # 请替换为您的智谱AI API Key
ZHIPU_BASE_URL = "https://open.bigmodel.cn/api/paas/v4/"
ZHIPU_MODEL = "glm-4-flash-250414"

# 或者使用OpenAI配置
OPENAI_API_KEY = "your openai api key"  # 请替换为您的OpenAI API Key
OPENAI_BASE_URL = "https://api.openai.com/v1"
OPENAI_MODEL = "gpt-3.5-turbo"

# 选择使用的大模型提供商: 'zhipu' 或 'openai'
LLM_PROVIDER = 'zhipu'  # 默认使用智谱AI