const translations = {
    en: {
        // Navbar & General
        "app-title": "AI Investment Platform",
        "set-api": "Set API",
        "dashboard": "Dashboard",
        "ai-analysis-nav": "AI Analysis",
        "portfolio": "Portfolio",
        "market-status": "Market Status",
        "market-status-desc": "Updating in real-time...",
        "language-switcher": "Language",
        "save": "Save",
        "close": "Close",

        // API Modal
        "api-settings": "API Settings",
        "api-key-label": "OpenAI API Key",
        "api-key-placeholder": "Enter your OpenAI API key",
        "base-url-label": "Base URL",
        "base-url-placeholder": "e.g., https://api.openai.com/v1",
        "model-name-label": "Model Name",
        "model-name-placeholder": "e.g., gpt-3.5-turbo",

        // Main Content
        "intelligent-analysis": "Intelligent Analysis",
        "ai-powered": "AI-Powered",
        "select-market": "Select Market",
        "select-symbol": "Select Symbol",
        "market-us": "US Stocks (NASDAQ/NYSE)",
        "market-sg": "Singapore Stocks (SGX)",
        "market-hk": "Hong Kong Stocks (HKEX)",
        "market-ca": "Canada Stocks (TSX)",
        "market-lse": "London Stocks (LSE)",
        "market-sg-fund": "Singapore Funds",
        "market-crypto": "Crypto",
        "market-forex": "Forex",
        "symbol-label": "Stock/Fund Symbol",
        "symbol-placeholder": "e.g., AAPL, TSLA, 0700.HK",
        "start-analysis": "Start AI Analysis",
        "loading-message": "AI is analyzing, please wait...",

        // Results
        "stock-info": "Stock Info",
        "current-price": "Current Price",
        "ai-summary": "AI Summary",
        "ai-prediction": "AI Prediction",
        "risk-rating": "Risk Rating",
        "price-trend-chart": "Price Trend Chart",
        "technical-indicators": "Technical Indicators",
        "ai-analysis-report": "AI Analysis Report",
        "trend-prediction-tab": "Trend Prediction",
        "investment-advice-tab": "Investment Advice",
        "risk-assessment-tab": "Risk Assessment",
        "pe-ratio": "PE ratio (P/E)",
        "pb-ratio": "PB ratio (P/B)",
        "market-cap": "Market Cap",
        "rsi-indicator": "RSI indicator",
        "macd-indicator": "MACD",
        "macd-indicators": "MACD Indicators",
        "kdj-indicators": "KDJ Indicators",

        // Footer
        "copyright": "Copyright © 2024 - AI Investment Analysis Platform | For reference only, investment is risky",
        
        // 🆕 添加财务报表翻译
        "financial-statements": "Financial Statements",
        "balance-sheet": "Balance Sheet",
        "income-statement": "Income Statement", 
        "cash-flow": "Cash Flow Statement",
        "financial-item": "Item",
        "no-financial-data": "No data available",
        "financial-data-info": "Showing first 10 items, total {count} items",
        "financial-error": "Error loading financial data"
    },
    zh: {
        // Navbar & General
        "app-title": "AI 投资分析平台",
        "set-api": "设置API",
        "dashboard": "仪表盘",
        "ai-analysis-nav": "AI分析",
        "portfolio": "投资组合",
        "market-status": "市场状态",
        "market-status-desc": "实时更新中...",
        "language-switcher": "语言",
        "save": "保存",
        "close": "关闭",

        // API Modal
        "api-settings": "API 设置",
        "api-key-label": "OpenAI API 密钥",
        "api-key-placeholder": "输入您的 OpenAI API 密钥",
        "base-url-label": "基础 URL",
        "base-url-placeholder": "例如 https://api.openai.com/v1",
        "model-name-label": "模型名称",
        "model-name-placeholder": "例如 gpt-3.5-turbo",

        // Main Content
        "intelligent-analysis": "智能分析",
        "ai-powered": "AI驱动",
        "select-market": "选择市场",
        "select-symbol": "选择品种",
        "market-us": "美国股票 (纳斯达克/纽约证券交易所)",
        "market-sg": "新加坡股票 (SGX)",
        "market-hk": "香港股票 (HKEX)",
        "market-ca": "加拿大股票 (TSX)",
        "market-lse": "伦敦股票 (LSE)",
        "market-sg-fund": "新加坡基金",
        "market-crypto": "数字货币",
        "market-forex": "外汇",
        "symbol-label": "股票/基金代码",
        "symbol-placeholder": "例如 AAPL, TSLA, 0700.HK",
        "start-analysis": "开始AI分析",
        "loading-message": "AI正在分析中，请稍候...",

        // Results
        "stock-info": "股票信息",
        "current-price": "当前价格",
        "ai-summary": "AI摘要",
        "ai-prediction": "AI预测",
        "risk-rating": "风险评级",
        "price-trend-chart": "价格趋势图",
        "technical-indicators": "技术指标",
        "ai-analysis-report": "AI分析报告",
        "trend-prediction-tab": "趋势预测",
        "investment-advice-tab": "投资建议",
        "risk-assessment-tab": "风险评估",
        "pe-ratio": "市盈率 (P/E)",
        "pb-ratio": "市净率 (P/B)",
        "market-cap": "市值",
        "rsi-indicator": "RSI 指标",
        "macd-indicator": "MACD",
        "macd-indicators": "MACD 指标",
        "kdj-indicators": "KDJ 指标",

        // Footer
        "copyright": "版权所有 © 2024 - AI 投资分析平台 | 仅供参考，投资有风险",
        "latest-news": "最新资讯",
        
        // 🆕 添加财务报表翻译
        "financial-statements": "财务报表",
        "balance-sheet": "资产负债表",
        "income-statement": "利润表", 
        "cash-flow": "现金流量表",
        "financial-item": "项目",
        "no-financial-data": "暂无数据",
        "financial-data-info": "显示前10项，共{count}项数据",
        "financial-error": "财务数据加载错误"
    }
};

// 在文件末尾添加
window.translations = translations;