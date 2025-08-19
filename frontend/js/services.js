/**
 * @file API Management and Data Services Module
 * @author afac.io
 * @version 1.0.0
 */

class APIManager {
    constructor() { 
        this.apiKey = localStorage.getItem('openai_api_key') || '';
        this.baseURL = localStorage.getItem('openai_base_url') || 'https://api.openai.com/v1';
        this.model = localStorage.getItem('openai_model') || 'gpt-3.5-turbo';
    }

    setApiKey(key) {
        this.apiKey = key;
        localStorage.setItem('openai_api_key', key);
    }

    setBaseURL(url) {
        this.baseURL = url;
        localStorage.setItem('openai_base_url', url);
    }

    setModel(model) {
        this.model = model;
        localStorage.setItem('openai_model', model);
    }

    getApiKey() {
        return this.apiKey;
    }

    getBaseURL() {
        return this.baseURL;
    }

    getModel() {
        return this.model;
    }

    async getStockData(symbol, market) { // Added market parameter
        // In a real environment, this would be an API call
        // Here we use mock data
        const basePrice = Math.random() * 200 + 50;
        const change = (Math.random() - 0.5) * 10;
        const changePercent = (change / basePrice) * 100;

        return {
            symbol: symbol,
            name: `${symbol} Company`,
            price: basePrice,
            change: change,
            changePercent: changePercent,
            volume: Math.floor(Math.random() * 10000000),
            marketCap: Math.floor(Math.random() * 100000000000),
            pe: Math.random() * 30 + 5,
            pb: Math.random() * 5 + 0.5,
            timestamp: new Date().toISOString(),
            market: market
        };
    }

    async getAIAnalysis(data) {
        if (!this.apiKey) {
            throw new Error('Please set your OpenAI API key first');
        }

        const prompt = this.constructPrompt(data);
        const endpoint = `${this.baseURL}/chat/completions`;

        try {
            const response = await fetch(endpoint, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${this.apiKey}`
                },
                body: JSON.stringify({
                    model: this.model,
                    messages: [{ role: "user", content: prompt }],
                    temperature: 0.5,
                    max_tokens: 1000,
                    top_p: 1.0,
                    frequency_penalty: 0.0,
                    presence_penalty: 0.0,
                }),
            });

            if (!response.ok) {
                throw new Error(`API call failed: ${response.statusText}`);
            }

            const result = await response.json();
            return result.choices[0].message.content;
        } catch (error) {
            console.error('AI analysis call failed:', error);
            throw error;
        }
    }

    constructPrompt(data) {
        const prompt = `
Please analyze the following stock/fund data and provide investment advice. The output must be in JSON format.
Data: ${JSON.stringify(data, null, 2)}

JSON output format:
{
  "technicalAnalysis": "Summary of technical indicators (RSI, MACD, etc.).",
  "fundamentalAnalysis": "Summary of fundamental data (P/E ratio, EPS, etc.).",
  "investmentAdvice": "Specific investment advice (e.g., Buy/Hold/Sell).",
  "riskAssessment": "Potential risk factors.",
  "targetPrice": "Predicted target price range for the next 3-6 months.",
  "rationale": "Rationale for the advice and risk warnings."
}
`;
        return prompt;
    }
}

class DataProcessor {
    constructor() {}

    parseAIResponse(responseText) {
        try {
            // Try to parse the JSON directly
            return JSON.parse(responseText);
        } catch (e) {
            // If parsing fails, try to extract from markdown code block
            const match = responseText.match(/```json\n([\s\S]*?)\n```/);
            if (match && match[1]) {
                try {
                    return JSON.parse(match[1]);
                } catch (e2) {
                    console.error("Failed to parse JSON from markdown block:", e2);
                }
            }
        }
        // If everything fails, return a structured error
        return {
            technicalAnalysis: "More data analysis needed",
            fundamentalAnalysis: "More data analysis needed",
            investmentAdvice: "Analysis failed, please try again",
            riskAssessment: "AI analysis service is temporarily unavailable",
            targetPrice: "N/A",
            rationale: "Could not parse AI response."
        };
    }

    formatPriceData(apiData) {
        console.log("Data Formatting...");
        // In a real application, you would format the data from the API here
        return apiData;
    }

    formatMockPriceData(days = 30) {
        console.log("Mock Data Formatting...");
        const data = [];
        let price = Math.random() * 200 + 50;
        for (let i = 0; i < days; i++) {
            const date = new Date();
            date.setDate(date.getDate() - (days - i));
            price += (Math.random() - 0.5) * 5;
            if (price < 10) price = 10;
            data.push({
                date: date.toISOString().split('T')[0],
                price: price,
                volume: Math.floor(Math.random() * 10000000) + 1000000
            });
        }
        return data;
    }

    calculateIndicators(data) {
        console.log("Calculating Technical Indicators...");
        const rsi = this.calculateRSI(data.map(d => d.price));
        const macd = this.calculateMACD(data.map(d => d.price));
        return { rsi, macd };
    }

    calculateRSI(data, period = 14) {
    }

    calculateMACD(data, shortPeriod = 12, longPeriod = 26, signalPeriod = 9) {
    }
}

/**
 * @file Backend API Service Module
 * @author afac.io
 * @version 2.0.0
 */

class BackendAPIManager {
    constructor(backendUrl = 'http://127.0.0.1:8000') {
        this.backendUrl = backendUrl;
    }

    async _get(endpoint, params) {
        const url = new URL(`${this.backendUrl}${endpoint}`);
        if (params) {
            Object.keys(params).forEach(key => url.searchParams.append(key, params[key]));
        }

        try {
            const response = await fetch(url, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json',
                },
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                const errorDetail = errorData.detail || '';
                
                if (response.status === 404) {
                    throw new Error(`股票/基金代码不存在: ${errorDetail}`);
                } else if (response.status === 400) {
                    throw new Error(`请求参数错误: ${errorDetail}`);
                } else if (response.status === 503) {
                    // 检查503错误中是否包含股票不存在的信息
                    if (errorDetail.includes('delisted') || errorDetail.includes('not found') || errorDetail.includes('No data found')) {
                        throw new Error(`股票/基金代码不存在: 该代码可能已退市或不存在`);
                    } else {
                        throw new Error(`数据服务暂时不可用: ${errorDetail}`);
                    }
                } else {
                    throw new Error(`API调用失败: ${errorDetail || response.statusText}`);
                }
            }
            return await response.json();
        } catch (error) {
            console.error(`Error calling ${url}:`, error);
            throw error;
        }
    }

    async _post(endpoint, body) {
        const url = `${this.backendUrl}${endpoint}`;
        try {
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(body),
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                if (response.status === 404) {
                    throw new Error(`股票/基金代码不存在: ${errorData.detail || '请检查输入的代码是否正确'}`);
                } else if (response.status === 400) {
                    throw new Error(`请求参数错误: ${errorData.detail || '请检查输入参数'}`);
                } else if (response.status === 503) {
                    throw new Error(`数据服务暂时不可用: ${errorData.detail || '请稍后重试'}`);
                } else {
                    throw new Error(`API调用失败: ${errorData.detail || response.statusText}`);
                }
            }
            return await response.json();
        } catch (error) {
            console.error(`Error calling ${url}:`, error);
            throw error;
        }
    }

    /**
     * Fetches stock analysis from the backend.
     * @param {string} symbol - The stock symbol.
     * @param {string} market - The market code (e.g., US, CN, HK).
     * @param {string} lang - The language for the analysis.
     * @returns {Promise<Object>} - The analysis data.
     */
    async analyze(symbol, market, lang = 'en') {
        const endpoint = '/api/analysis';
        const params = { symbol, market, lang };
        console.log(`Sending analysis request to backend with params:`, params);
        return await this._get(endpoint, params);
    }
}

// 导出模块
window.BackendAPIManager = BackendAPIManager;
// Remove old classes from window scope if they were there
delete window.APIManager;
delete window.DataProcessor;