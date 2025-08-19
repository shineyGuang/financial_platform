class UIManager {
    constructor() {
        this.initializeUI();
    }

    initializeUI() {
        // Initial UI setup can go here
    }

    showLoading(show) {
        const loadingSection = document.getElementById('loading_section');
        if (show) {
            loadingSection.classList.remove('hidden');
        } else {
            loadingSection.classList.add('hidden');
        }
    }

    hideLoading() {
        this.showLoading(false);
    }

    showError(message) {
        const errorSection = document.getElementById('error_section');
        const errorMessage = document.getElementById('error_message');
        if (errorSection && errorMessage) {
            errorMessage.textContent = message;
            errorSection.classList.remove('hidden');
        }
        this.hideAllSections(true);
    }

    hideAllSections(keepError = false) {
        document.getElementById('loading_section').classList.add('hidden');
        document.getElementById('results_section').classList.add('hidden');
        if (!keepError) {
            const errorSection = document.getElementById('error_section');
            if(errorSection) errorSection.classList.add('hidden');
        }
    }

    showResults(show) {
        const resultsSection = document.getElementById('results_section');
        if (show) {
            resultsSection.classList.remove('hidden');
        } else {
            resultsSection.classList.add('hidden');
        }
    }

    showApiModal() {
        console.log('Showing API modal');
        document.getElementById('api_key_input').value = localStorage.getItem('openai_api_key') || '';
        document.getElementById('base_url_input').value = localStorage.getItem('openai_base_url') || 'https://api.openai.com/v1';
        document.getElementById('model_input').value = localStorage.getItem('openai_model') || 'gpt-3.5-turbo';
        
        const modal = document.getElementById('api_modal');
        if (modal) {
            modal.showModal();
        }
    }

    closeApiModal() {
        const modal = document.getElementById('api_modal');
        if (modal) {
            modal.close();
        }
    }

    updateUIText(lang, translations) {
        document.querySelectorAll('[data-i18n-key]').forEach(el => {
            const key = el.getAttribute('data-i18n-key');
            const translation = translations[lang][key];
            if (translation) {
                if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') {
                    if(el.placeholder) el.placeholder = translation;
                } else {
                    el.innerHTML = translation;
                }
            }
        });
    }

    updateSymbolInput(market) {
        const symbolInputContainer = document.getElementById('symbol_input_container');
        const symbolSelectContainer = document.getElementById('symbol_select_container');
        const symbolSelect = document.getElementById('symbol_select');
        const symbolInput = document.getElementById('symbol_input');

        // 定义不同市场的股票代码示例
        const marketExamples = {
            'US': {
                placeholder: 'e.g., AAPL, MSFT, JPM',
                examples: ['AAPL', 'MSFT', 'JPM']
            },
            'SG': {
                placeholder: 'e.g., C6L, D05, U11',
                examples: ['C6L', 'D05', 'U11']
            },
            'LSE': {
                placeholder: 'e.g., HSBA, ULVR, SHEL',
                examples: ['HSBA', 'ULVR', 'SHEL']
            },
            'CA': {
                placeholder: 'e.g., CNR, BMO, SHOP',
                examples: ['CNR', 'BMO', 'SHOP']
            },
            'HK': {
                placeholder: 'e.g., 0700, 0005, 0941',
                examples: ['0700', '0005', '0941']
            },
            'SG_FUND': {
                placeholder: 'e.g., Fund codes',
                examples: []
            }
        };

        const crypto = ['BTC-USD', 'ETH-USD'];
        const forex = {
            'SGDCNY': 'SGD/CNY',
            'SGDGBP': 'SGD/GBP',
            'SGDJPY': 'SGD/JPY',
            'SGDUSD': 'SGD/USD',
            'USDCAD': 'USD/CAD',
            'USDCNY': 'USD/CNY',
            'USDGBP': 'USD/GBP',
            'USDJPY': 'USD/JPY',
            'USDSGD': 'USD/SGD',
            'CADCNY': 'CAD/CNY',
            'CADGBP': 'CAD/GBP',
            'CADJPY': 'CAD/JPY',
            'CADSGD': 'CAD/SGD',
            'CADUSD': 'CAD/USD',
            'CNYCAD': 'CNY/CAD',
            'CNYGBP': 'CNY/GBP',
            'CNYJPY': 'CNY/JPY',
            'CNYUSD': 'CNY/USD',
            'GBPCAD': 'GBP/CAD',
            'GBPCNY': 'GBP/CNY',
            'GBPJPY': 'GBP/JPY',
            'GBPSGD': 'GBP/SGD',
            'GBPUSD': 'GBP/USD',
            'JPYCAD': 'JPY/CAD',
            'JPYCNY': 'JPY/CNY',
            'JPYGBP': 'JPY/GBP',
            'JPYUSD': 'JPY/USD'
        };

        // 新加坡基金列表
        const sgFunds = [
            { value: 'ES3.SI', text: 'SPDR Straits Times Index ETF (ES3.SI)' },
            { value: 'AJBU.SI', text: 'Keppel DC REIT (AJBU.SI)' },
            { value: 'GIC', text: 'Global Industrial Company (GIC)' },
            { value: 'O9P.SI', text: 'iShares USD Asia High Yield Bond ETF (O9P.SI)' },
            { value: 'O87.SI', text: 'SPDR Gold Shares (O87.SI)' },
            { value: 'G3B.SI', text: 'Nikko AM Singapore STI ETF (G3B.SI)' },
            { value: '0P00006ONO.SI', text: 'FSSA Dividend Advantage Fund (0P00006ONO.SI)' },
            { value: '0P0000V8HR.L', text: 'iShares Developed World Index Fund (IE) (0P0000V8HR.L)' },
            { value: 'VOO', text: 'Vanguard S&P 500 ETF (VOO)' }
        ];

        if (market === 'CRYPTO' || market === 'FOREX' || market === 'SG_FUND') {
            symbolInputContainer.classList.add('hidden');
            symbolSelectContainer.classList.remove('hidden');
            symbolSelect.innerHTML = ''; // Clear existing options

            let options;
            if (market === 'CRYPTO') {
                options = crypto.map(c => ({ value: c, text: c }));
            } else if (market === 'FOREX') {
                options = Object.entries(forex).map(([key, value]) => ({ value: key, text: value }));
            } else if (market === 'SG_FUND') {
                options = sgFunds;
            }

            if (options) {
                options.forEach(opt => {
                    const option = document.createElement('option');
                    option.value = opt.value;
                    option.textContent = opt.text;
                    symbolSelect.appendChild(option);
                });
            }
        } else {
            symbolInputContainer.classList.remove('hidden');
            symbolSelectContainer.classList.add('hidden');
            
            // 根据选择的市场更新输入框的占位符
            if (marketExamples[market]) {
                symbolInput.placeholder = marketExamples[market].placeholder;
                // 清空输入框的值，让用户看到新的提示
                symbolInput.value = '';
            } else {
                // 默认占位符
                symbolInput.placeholder = 'e.g., AAPL, TSLA, 0700.HK';
            }
        }
    }

    switchTab(tabElement) {
        const tabContainer = tabElement.parentElement;
        const contentContainer = document.getElementById('ai_analysis_content');

        // Deactivate all tabs
        tabContainer.querySelectorAll('.tab').forEach(tab => tab.classList.remove('tab-active'));
        // Hide all content
        contentContainer.querySelectorAll('[id$="-content"]').forEach(content => content.classList.add('hidden'));

        // Activate the clicked tab
        tabElement.classList.add('tab-active');
        // Show the corresponding content
        const tabName = tabElement.getAttribute('data-tab');
        document.getElementById(`${tabName}-content`).classList.remove('hidden');
    }

    updateUIWithAnalysisResults(data, chartRenderer, chartType = 'line') {
        console.log('Updating UI with analysis results:', data);
        this.hideLoading();
        this.showResults(true);

        const { stock_data, price_history, technical_indicators, analysis, news, financial_statements } = data;

        // Update stock basic info
        document.getElementById('stock_name').textContent = stock_data.name;
        document.getElementById('stock_symbol').textContent = stock_data.symbol;
        document.getElementById('stock_price').textContent = stock_data.price;
        document.getElementById('stock_change').textContent = stock_data.change;
        document.getElementById('stock_change_percent').textContent = stock_data.change_percent;
        
        // 🆕 显示AI摘要而不是趋势预测
        const aiSummary = analysis.ai_summary || analysis.trend_prediction;
        document.getElementById('ai_prediction').textContent = aiSummary;

        // 渲染三个独立的图表
        chartRenderer.renderPriceChart('price_chart', price_history, technical_indicators, chartType);
        chartRenderer.renderMACDChart('macd_chart', technical_indicators);
        chartRenderer.renderKDJChart('kdj_chart', technical_indicators);

        // Update analysis content in tabs
        document.getElementById('trend-prediction-content').innerHTML = analysis.trend_prediction.replace(/\n/g, '<br>');
        document.getElementById('investment-advice-content').innerHTML = analysis.investment_advice.replace(/\n/g, '<br>');
        document.getElementById('risk-assessment-content').innerHTML = analysis.risk_assessment.replace(/\n/g, '<br>');

        // Update news if available
        if (news && news.length > 0) {
            console.log('Updating news with', news.length, 'items');
            this.updateNews(news);
        } else {
            console.log('No news data available');
        }

        // Reset to the first tab
        this.switchTab(document.querySelector('#analysis_tabs .tab'));
        
        // 🆕 添加财务报表显示，只对股票市场显示
        const currentMarket = document.getElementById('market_select').value;
        const shouldShowFinancialStatements = ['US', 'SG', 'HK', 'CA', 'LSE'].includes(currentMarket); // 改为大写
        
        if (financial_statements && shouldShowFinancialStatements) {
            console.log('📊 显示财务报表数据:', financial_statements);
            // 保存财务数据引用，供语言切换时使用
            window.appController.lastFinancialData = financial_statements;
            this.displayFinancialStatements(financial_statements);
        } else {
            if (!shouldShowFinancialStatements) {
                console.log('ℹ️  当前市场类型不支持财务报表显示:', currentMarket);
            } else {
                console.log('ℹ️  无财务报表数据');
            }
            // 清除财务数据引用
            window.appController.lastFinancialData = null;
            // 隐藏财务报表区域
            const financialSection = document.getElementById('financial-statements');
            if (financialSection) {
                financialSection.style.display = 'none';
            }
        }
    }

    // 🆕 添加财务报表显示方法
    // 修改 displayFinancialStatements 方法
    displayFinancialStatements(financialData) {
        console.log('💰 开始渲染财务报表:', financialData);
        
        // 🔧 安全获取当前语言和翻译
        const currentLang = localStorage.getItem('lang') || 'en';
        const t = window.translations && window.translations[currentLang] ? window.translations[currentLang] : {
            'financial-statements': currentLang === 'zh' ? '财务报表' : 'Financial Statements',
            'balance-sheet': currentLang === 'zh' ? '资产负债表' : 'Balance Sheet',
            'income-statement': currentLang === 'zh' ? '利润表' : 'Income Statement',
            'cash-flow': currentLang === 'zh' ? '现金流量表' : 'Cash Flow Statement',
            'financial-item': currentLang === 'zh' ? '项目' : 'Item',
            'no-financial-data': currentLang === 'zh' ? '暂无数据' : 'No data available',
            'financial-data-info': currentLang === 'zh' ? '显示前10项，共{count}项数据' : 'Showing first 10 items, total {count} items',
            'financial-error': currentLang === 'zh' ? '财务数据加载错误' : 'Error loading financial data'
        };
        
        let financialSection = document.getElementById('financial-statements');
        if (!financialSection) {
            // 创建财务报表区域
            financialSection = document.createElement('div');
            financialSection.id = 'financial-statements';
            financialSection.className = 'card bg-base-100 shadow-xl mb-6';
            
            // 插入到 results_section
            const resultsSection = document.getElementById('results_section');
            if (resultsSection) {
                resultsSection.appendChild(financialSection);
            }
        }
        
        financialSection.style.display = 'block';
        
        let html = '<div class="card-body">';
        html += '<h3 class="card-title text-primary mb-4">';
        html += '<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">';
        html += '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path>';
        html += '</svg>';
        html += `<span>📊 ${t['financial-statements']}</span>`;
        html += '</h3>';
        
        // 财务报表标题映射
        const statementTitles = {
            'balance_sheet': t['balance-sheet'],
            'income_statement': t['income-statement'], 
            'cash_flow': t['cash-flow']
        };
        
        // 显示三个财务报表
        ['balance_sheet', 'income_statement', 'cash_flow'].forEach(statementType => {
            const statement = financialData[statementType];
            if (statement) {
                html += `<div class="mb-6">`;
                html += `<h4 class="text-lg font-semibold mb-3">${statementTitles[statementType]}</h4>`;
                
                if (statement.error) {
                    html += `<div class="alert alert-error"><span>❌ ${t['financial-error']}: ${statement.error}</span></div>`;
                } else if (statement.data && statement.data.length > 0) {
                    html += '<div class="overflow-x-auto">';
                    html += '<table class="table table-zebra table-compact w-full">';
                    
                    // 表头
                    const firstRow = statement.data[0];
                    if (firstRow) {
                        html += '<thead><tr>';
                        Object.keys(firstRow).forEach(key => {
                            const headerText = key === 'item' ? t['financial-item'] : key;
                            html += `<th class="text-center">${headerText}</th>`;
                        });
                        html += '</tr></thead>';
                    }
                    
                    // 表体（只显示前10行）
                    html += '<tbody>';
                    statement.data.slice(0, 10).forEach(row => {
                        html += '<tr>';
                        Object.values(row).forEach(value => {
                            html += `<td class="text-center">${value}</td>`;
                        });
                        html += '</tr>';
                    });
                    html += '</tbody>';
                    html += '</table>';
                    
                    if (statement.data.length > 10) {
                        // 🔧 安全的字符串替换
                        const dataInfoTemplate = t['financial-data-info'] || 'Showing first 10 items, total {count} items';
                        const dataInfo = dataInfoTemplate.replace('{count}', statement.data.length);
                        html += `<div class="text-sm text-gray-500 mt-2 text-center">${dataInfo}</div>`;
                    }
                    
                    html += '</div>';
                } else {
                    html += `<div class="alert alert-info"><span>📭 ${t['no-financial-data']}</span></div>`;
                }
                
                html += '</div>';
            }
        });
        
        html += '</div>'; // 关闭 card-body
        
        financialSection.innerHTML = html;
        console.log('✅ 财务报表渲染完成');
    }

    showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `toast toast-top toast-end`;
        toast.innerHTML = `<div class="alert alert-${type}"><span>${message}</span></div>`;
        document.body.appendChild(toast);
        setTimeout(() => {
            toast.remove();
        }, 3000);
    }

    updateNews(newsData) {
        const newsContainer = document.getElementById('news_container');
        if (!newsContainer || !newsData || newsData.length === 0) {
            return;
        }
        
        // Clear existing content
        newsContainer.innerHTML = '';
        
        // Create news items
        newsData.forEach(item => {
            const newsItem = document.createElement('div');
            newsItem.className = 'news-item';
            newsItem.innerHTML = `
                <a href="${item.link}" target="_blank" class="news-link">
                    ${item.title}
                </a>
            `;
            newsContainer.appendChild(newsItem);
        });
        
        // Add separator between news items
        const separator = document.createElement('div');
        separator.className = 'news-separator';
        separator.textContent = ' • ';
        newsContainer.appendChild(separator);
    }
}

window.UIManager = UIManager;