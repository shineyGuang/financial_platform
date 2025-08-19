/* global BackendAPIManager, ChartRenderer, translations, UIManager */

class AppController {
    constructor() {
        console.log('AppController constructor called');
        this.backendApi = new BackendAPIManager();
        this.chartRenderer = new ChartRenderer();
        this.uiManager = new UIManager();
        this.currentLang = localStorage.getItem('lang') || 'en';
        this.lastFinancialData = null; // 🆕 添加财务数据引用
        document.addEventListener('DOMContentLoaded', () => this.init());
        
        // 🆕 将实例设为全局可访问
        window.appController = this;
    }

    async init() {
        console.log('AppController init...');
        this.setupEventListeners();
        this.checkApiSettings();
        this.uiManager.hideAllSections();
        this.setLanguage(this.currentLang);
        this.uiManager.updateSymbolInput(document.getElementById('market_select').value);
    }

    setupEventListeners() {
        console.log('Setting up event listeners...');
        document.getElementById('start_analysis_btn')?.addEventListener('click', () => this.handleAnalyze());
        document.getElementById('symbol_input')?.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleAnalyze();
        });
        document.getElementById('api_settings_btn')?.addEventListener('click', () => this.uiManager.showApiModal());
        document.getElementById('save_api_settings_btn')?.addEventListener('click', () => this.saveApiSettings());
        document.getElementById('close_api_modal_btn')?.addEventListener('click', () => this.uiManager.closeApiModal());
        document.getElementById('market_select')?.addEventListener('change', (e) => this.uiManager.updateSymbolInput(e.target.value));
        document.querySelectorAll('.lang-switcher').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const lang = e.target.getAttribute('data-lang');
                this.setLanguage(lang);
            });
        });

        document.getElementById('analysis_tabs')?.addEventListener('click', (e) => {
            if (e.target.tagName === 'A') {
                this.uiManager.switchTab(e.target);
            }
        });
    }

    setLanguage(lang) {
        this.currentLang = lang;
        localStorage.setItem('lang', lang);
        document.documentElement.lang = lang;
        this.uiManager.updateUIText(this.currentLang, translations);
        
        // 🆕 重新渲染财务报表（如果存在的话）
        const financialSection = document.getElementById('financial-statements');
        if (financialSection && financialSection.style.display !== 'none') {
            // 获取当前显示的财务数据
            const currentFinancialData = this.lastFinancialData;
            if (currentFinancialData) {
                console.log('🔄 语言切换，重新渲染财务报表');
                this.uiManager.displayFinancialStatements(currentFinancialData);
            }
        }
    }

    checkApiSettings() {
        const apiKey = localStorage.getItem('openai_api_key');
        if (!apiKey) {
            console.log('API key not found, showing modal.');
            setTimeout(() => {
                this.uiManager.showApiModal();
            }, 1000);
        }
    }

    saveApiSettings() {
        console.log('Saving API settings');
        const apiKey = document.getElementById('api_key_input').value.trim();
        const baseURL = document.getElementById('base_url_input').value.trim();
        const model = document.getElementById('model_input').value.trim();

        if (!apiKey) {
            alert('Please enter a valid API key');
            return;
        }

        localStorage.setItem('openai_api_key', apiKey);
        localStorage.setItem('openai_base_url', baseURL);
        localStorage.setItem('openai_model', model);

        this.uiManager.closeApiModal();
        this.uiManager.showToast('API settings saved', 'success');
    }

    async handleAnalyze() {
        console.log('handleAnalyze triggered');
        const market = document.getElementById('market_select').value;
        let symbol;

        const symbolInputContainer = document.getElementById('symbol_input_container');
        if (!symbolInputContainer.classList.contains('hidden')) {
            symbol = document.getElementById('symbol_input').value.trim();
        } else {
            symbol = document.getElementById('symbol_select').value;
        }

        if (!symbol) {
            this.uiManager.showError('请输入股票或基金代码');
            return;
        }

        const apiKey = localStorage.getItem('openai_api_key');
        if (!apiKey) {
            this.uiManager.showError('请先设置OpenAI API密钥');
            this.uiManager.showApiModal();
            return;
        }

        // 隐藏所有区域，包括错误信息
        this.uiManager.hideAllSections();
        this.uiManager.showLoading(true);
        console.log('Loading shown');

        try {
            console.log(`Calling performAnalysis with: ${symbol}, ${market}, ${this.currentLang}`);
            const result = await this.performAnalysis(symbol, market, this.currentLang);
            console.log('performAnalysis completed, received result:', result);
            this.uiManager.updateUIWithAnalysisResults(result, this.chartRenderer, 'candlestick');
            console.log('UI updated with analysis results');
        } catch (error) {
            console.error('分析失败:', error);
            // 根据错误类型显示不同的提示信息
            let errorMessage = error.message || '分析失败，请重试';
            
            if (error.message && error.message.includes('股票/基金代码不存在')) {
                errorMessage = `股票/基金代码 "${symbol}" 不存在或已退市，请检查输入的代码是否正确`;
            } else if (error.message && error.message.includes('数据服务暂时不可用')) {
                errorMessage = '数据服务暂时不可用，请稍后重试';
            } else if (error.message && error.message.includes('请求参数错误')) {
                errorMessage = '请求参数错误，请检查输入的股票代码和市场选择';
            }
            
            this.uiManager.showError(errorMessage);
        } finally {
            this.uiManager.hideLoading();
            console.log('Loading hidden');
        }
    }

    async performAnalysis(symbol, market, lang) {
        console.log('performAnalysis started');
        try {
            console.log(`Calling backendApi.analyze with: ${symbol}, ${market}, ${lang}`);
            const result = await this.backendApi.analyze(symbol, market, lang);
            console.log('Received result from backendApi.analyze:', result);
            return result;
        } catch (error) {
            console.error('Error in performAnalysis:', error);
            throw error;
        }
    }
}

// Initialize the controller
const appController = new AppController();


// 在现有的 displayAnalysisResults 函数中添加财务报表显示
function displayAnalysisResults(data) {
    // ... existing code ...
    
    // 显示财务报表（如果有的话）
    if (data.financial_statements) {
        console.log('📊 显示财务报表数据:', data.financial_statements);
        displayFinancialStatements(data.financial_statements);
    } else {
        console.log('ℹ️  无财务报表数据');
        // 隐藏财务报表区域
        const financialSection = document.getElementById('financial-statements');
        if (financialSection) {
            financialSection.style.display = 'none';
        }
    }
}

// 新增财务报表显示函数
function displayFinancialStatements(financialData) {
    console.log('💰 开始渲染财务报表:', financialData);
    
    let financialSection = document.getElementById('financial-statements');
    if (!financialSection) {
        // 创建财务报表区域
        financialSection = document.createElement('div');
        financialSection.id = 'financial-statements';
        financialSection.className = 'analysis-section';
        
        // 插入到分析结果区域
        const analysisResults = document.getElementById('analysis-results');
        if (analysisResults) {
            analysisResults.appendChild(financialSection);
        }
    }
    
    financialSection.style.display = 'block';
    
    let html = '<h3>📊 财务报表</h3>';
    
    // 显示三个财务报表
    ['balance_sheet', 'income_statement', 'cash_flow'].forEach(statementType => {
        const statement = financialData[statementType];
        if (statement) {
            html += `<div class="financial-statement">`;
            html += `<h4>${statement.title}</h4>`;
            
            if (statement.error) {
                html += `<p class="error">❌ ${statement.error}</p>`;
            } else if (statement.data && statement.data.length > 0) {
                html += '<div class="financial-table-container">';
                html += '<table class="financial-table">';
                
                // 表头
                const firstRow = statement.data[0];
                if (firstRow) {
                    html += '<thead><tr>';
                    Object.keys(firstRow).forEach(key => {
                        html += `<th>${key === 'item' ? '项目' : key}</th>`;
                    });
                    html += '</tr></thead>';
                }
                
                // 表体（只显示前10行）
                html += '<tbody>';
                statement.data.slice(0, 10).forEach(row => {
                    html += '<tr>';
                    Object.values(row).forEach(value => {
                        html += `<td>${value}</td>`;
                    });
                    html += '</tr>';
                });
                html += '</tbody>';
                html += '</table>';
                
                if (statement.data.length > 10) {
                    html += `<p class="data-info">显示前10项，共${statement.data.length}项数据</p>`;
                }
                
                html += '</div>';
            } else {
                html += '<p class="no-data">📭 暂无数据</p>';
            }
            
            html += '</div>';
        }
    });
    
    financialSection.innerHTML = html;
    console.log('✅ 财务报表渲染完成');
}