// 图表渲染模块

/* global Chart */

class ChartRenderer {
    constructor() {
        this.charts = {};
        this.defaultOptions = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: 'bottom', // 改为底部
                    align: 'end', // 改为右对齐
                    labels: {
                        color: '#000000',
                        font: {
                            size: 10 // 减小字体大小
                        },
                        padding: 6, // 减小内边距
                        boxWidth: 12, // 减小图例框宽度
                        usePointStyle: true // 使用点样式，更紧凑
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#ffffff',
                    bodyColor: '#ffffff',
                    borderColor: '#3b82f6',
                    borderWidth: 1
                }
            },
            scales: {
                x: {
                    ticks: {
                        color: '#9ca3af'
                    },
                    grid: {
                        color: 'rgba(156, 163, 175, 0.2)'
                    }
                },
                y: {
                    ticks: {
                        color: '#9ca3af'
                    },
                    grid: {
                        color: 'rgba(156, 163, 175, 0.2)'
                    }
                }
            }
        };
    }

    // 修改现有的renderPriceChart方法，添加BOLL和MA7
    renderPriceChart(containerId, priceHistory, indicators, type = 'line') {
        const ctx = document.getElementById(containerId);
        if (!ctx) {
            console.error(`找不到图表容器: ${containerId}`);
            return;
        }

        // 销毁现有图表
        if (this.charts[containerId]) {
            this.charts[containerId].destroy();
        }

        let chartData;
        const options = { ...this.defaultOptions };

        if (type === 'candlestick') {
            chartData = this.prepareCandlestickDataWithIndicators(priceHistory, indicators);
            options.scales.x.type = 'time';
            options.scales.x.time = {
                unit: 'day'
            };
            options.scales.y.beginAtZero = false;
        } else {
            chartData = this.preparePriceDataWithIndicators(priceHistory, indicators);
        }

        this.charts[containerId] = new Chart(ctx, {
            type: type,
            data: chartData,
            options: options
        });
    }

    // 新增：准备K线数据并包含BOLL和MA7
    prepareCandlestickDataWithIndicators(priceHistory, indicators) {
        const data = priceHistory.map(p => ({
            x: new Date(p.date).getTime(),
            o: p.open,
            h: p.high,
            l: p.low,
            c: p.close
        }));

        const datasets = [{
            label: 'Price',
            data: data,
            borderColor: '#3b82f6',
            backgroundColor: 'rgba(59, 130, 246, 0.2)',
            color: {
                up: '#10B981',      // 绿色
                down: '#EF4444',    // 红色
                unchanged: '#9CA3AF' // 灰色
            }
        }];

        // 添加BOLL指标 - 转换为时间戳格式
        if (indicators && indicators.boll_upper) {
            const timeData = priceHistory.map((p, index) => ({
                x: new Date(p.date).getTime(),
                y: indicators.boll_upper[index]
            })).filter(item => item.y !== null && item.y !== undefined);
            
            const timeDataMiddle = priceHistory.map((p, index) => ({
                x: new Date(p.date).getTime(),
                y: indicators.boll_middle[index]
            })).filter(item => item.y !== null && item.y !== undefined);
            
            const timeDataLower = priceHistory.map((p, index) => ({
                x: new Date(p.date).getTime(),
                y: indicators.boll_lower[index]
            })).filter(item => item.y !== null && item.y !== undefined);

            datasets.push(
                {
                    label: 'BOLL Upper',
                    data: timeData,
                    borderColor: 'rgba(34, 197, 94, 1)',
                    backgroundColor: 'rgba(34, 197, 94, 0.1)',
                    type: 'line',
                    borderWidth: 1,
                    pointRadius: 0,
                    fill: false
                },
                {
                    label: 'BOLL Middle',
                    data: timeDataMiddle,
                    borderColor: 'rgba(168, 85, 247, 1)',
                    backgroundColor: 'rgba(168, 85, 247, 0.1)',
                    type: 'line',
                    borderWidth: 1,
                    pointRadius: 0,
                    fill: false
                },
                {
                    label: 'BOLL Lower',
                    data: timeDataLower,
                    borderColor: 'rgba(34, 197, 94, 1)',
                    backgroundColor: 'rgba(34, 197, 94, 0.1)',
                    type: 'line',
                    borderWidth: 1,
                    pointRadius: 0,
                    fill: false
                }
            );
        }

        // 添加MA7指标 - 转换为时间戳格式
        if (indicators && indicators.ma7) {
            const ma7TimeData = priceHistory.map((p, index) => ({
                x: new Date(p.date).getTime(),
                y: indicators.ma7[index]
            })).filter(item => item.y !== null && item.y !== undefined);

            datasets.push({
                label: 'MA7',
                data: ma7TimeData,
                borderColor: 'rgba(251, 146, 60, 1)',
                backgroundColor: 'rgba(251, 146, 60, 0.1)',
                type: 'line',
                borderWidth: 2,
                pointRadius: 0,
                fill: false
            });
        }

        return { datasets };
    }

    // 新增：准备线性图数据并包含指标
    preparePriceDataWithIndicators(priceHistory, indicators) {
        if (!priceHistory || !Array.isArray(priceHistory)) {
            console.error('Invalid price history data provided');
            return { labels: [], datasets: [] };
        }

        const labels = priceHistory.map(p => p.date);
        const prices = priceHistory.map(p => p.close);

        const datasets = [{
            label: 'Price',
            data: prices,
            borderColor: 'rgba(59, 130, 246, 1)',
            backgroundColor: 'rgba(59, 130, 246, 0.2)',
            borderWidth: 2,
            fill: true,
            tension: 0.1
        }];

        // 添加BOLL指标
        if (indicators && indicators.boll_upper) {
            datasets.push(
                {
                    label: 'BOLL Upper',
                    data: indicators.boll_upper,
                    borderColor: 'rgba(34, 197, 94, 1)',
                    backgroundColor: 'rgba(34, 197, 94, 0.1)',
                    borderWidth: 1,
                    pointRadius: 0,
                    fill: false
                },
                {
                    label: 'BOLL Middle',
                    data: indicators.boll_middle,
                    borderColor: 'rgba(168, 85, 247, 1)',
                    backgroundColor: 'rgba(168, 85, 247, 0.1)',
                    borderWidth: 1,
                    pointRadius: 0,
                    fill: false
                },
                {
                    label: 'BOLL Lower',
                    data: indicators.boll_lower,
                    borderColor: 'rgba(34, 197, 94, 1)',
                    backgroundColor: 'rgba(34, 197, 94, 0.1)',
                    borderWidth: 1,
                    pointRadius: 0,
                    fill: false
                }
            );
        }

        // 添加MA7指标
        if (indicators && indicators.ma7) {
            datasets.push({
                label: 'MA7',
                data: indicators.ma7,
                borderColor: 'rgba(251, 146, 60, 1)',
                backgroundColor: 'rgba(251, 146, 60, 0.1)',
                borderWidth: 2,
                pointRadius: 0,
                fill: false
            });
        }

        return { labels, datasets };
    }

    renderMACDChart(containerId, indicators) {
        const ctx = document.getElementById(containerId);
        if (!ctx) {
            console.error(`找不到图表容器: ${containerId}`);
            return;
        }

        // 销毁现有图表
        if (this.charts[containerId]) {
            this.charts[containerId].destroy();
        }

        const chartData = {
            labels: indicators.labels || [],
            datasets: [
                {
                    label: 'MACD',
                    data: indicators.macd_line,
                    borderColor: 'rgba(59, 130, 246, 1)',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    type: 'line',
                    borderWidth: 2,
                    pointRadius: 1,
                    pointHoverRadius: 3,
                    fill: false
                },
                {
                    label: 'MACD Signal',
                    data: indicators.macd_signal,
                    borderColor: 'rgba(245, 158, 11, 1)',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    type: 'line',
                    borderWidth: 2,
                    pointRadius: 1,
                    pointHoverRadius: 3,
                    fill: false
                },
                {
                    label: 'MACD Histogram',
                    data: indicators.macd_hist,
                    backgroundColor: indicators.macd_hist.map(val => val >= 0 ? 'rgba(16, 185, 129, 0.6)' : 'rgba(239, 68, 68, 0.6)'),
                    type: 'bar'
                }
            ]
        };

        const options = {
            ...this.defaultOptions,
            plugins: {
                ...this.defaultOptions.plugins,
                legend: {
                    display: true,
                    position: 'top'
                }
            }
        };

        this.charts[containerId] = new Chart(ctx, {
            type: 'bar',
            data: chartData,
            options: options
        });
    }

    renderKDJChart(containerId, indicators) {
        const ctx = document.getElementById(containerId);
        if (!ctx) {
            console.error(`找不到图表容器: ${containerId}`);
            return;
        }

        // 销毁现有图表
        if (this.charts[containerId]) {
            this.charts[containerId].destroy();
        }

        const chartData = {
            labels: indicators.labels || [],
            datasets: [
                {
                    label: 'KDJ-K',
                    data: indicators.kdj_k,
                    borderColor: 'rgba(16, 185, 129, 1)',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    type: 'line',
                    borderWidth: 2,
                    pointRadius: 1,
                    pointHoverRadius: 3,
                    fill: false
                },
                {
                    label: 'KDJ-D',
                    data: indicators.kdj_d,
                    borderColor: 'rgba(139, 92, 246, 1)',
                    backgroundColor: 'rgba(139, 92, 246, 0.1)',
                    type: 'line',
                    borderWidth: 2,
                    pointRadius: 1,
                    pointHoverRadius: 3,
                    fill: false
                },
                {
                    label: 'KDJ-J',
                    data: indicators.kdj_j,
                    borderColor: 'rgba(236, 72, 153, 1)',
                    backgroundColor: 'rgba(236, 72, 153, 0.1)',
                    type: 'line',
                    borderWidth: 2,
                    pointRadius: 1,
                    pointHoverRadius: 3,
                    fill: false
                }
            ]
        };

        const options = {
            ...this.defaultOptions,
            plugins: {
                ...this.defaultOptions.plugins,
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                ...this.defaultOptions.scales,
                y: {
                    ...this.defaultOptions.scales.y,
                    min: 0,
                    max: 100
                }
            }
        };

        this.charts[containerId] = new Chart(ctx, {
            type: 'line',
            data: chartData,
            options: options
        });
    }

    renderTechnicalChart(containerId, indicators) {
        const ctx = document.getElementById(containerId);
        if (!ctx) {
            console.error(`找不到图表容器: ${containerId}`);
            return;
        }

        // 销毁现有图表
        if (this.charts[containerId]) {
            this.charts[containerId].destroy();
        }

        const chartData = {
            labels: indicators.labels || [],
            datasets: [
                // MACD指标
                {
                    label: 'MACD',
                    data: indicators.macd_line,
                    borderColor: 'rgba(59, 130, 246, 1)',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    type: 'line',
                    yAxisID: 'y1',
                    borderWidth: 1,
                    pointRadius: 1,
                    pointHoverRadius: 3,
                    fill: false
                },
                {
                    label: 'MACD Singal',
                    data: indicators.macd_signal,
                    borderColor: 'rgba(245, 158, 11, 1)',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    type: 'line',
                    yAxisID: 'y1',
                    borderWidth: 1,
                    pointRadius: 1,
                    pointHoverRadius: 3,
                    fill: false
                },
                {
                    label: 'MACD Histogram',
                    data: indicators.macd_hist,
                    backgroundColor: 'rgba(239, 68, 68, 0.6)',
                    type: 'bar',
                    yAxisID: 'y1'
                },
                // KDJ指标
                {
                    label: 'KDJ-K',
                    data: indicators.kdj_k,
                    borderColor: 'rgba(16, 185, 129, 1)',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    type: 'line',
                    yAxisID: 'y2',
                    borderWidth: 1,
                    pointRadius: 1,
                    pointHoverRadius: 3,
                    fill: false,
                    hidden: true
                },
                {
                    label: 'KDJ-D',
                    data: indicators.kdj_d,
                    borderColor: 'rgba(139, 92, 246, 1)',
                    backgroundColor: 'rgba(139, 92, 246, 0.1)',
                    type: 'line',
                    yAxisID: 'y2',
                    borderWidth: 1,
                    pointRadius: 1,
                    pointHoverRadius: 3,
                    fill: false,
                    hidden: true
                },
                {
                    label: 'KDJ-J',
                    data: indicators.kdj_j,
                    borderColor: 'rgba(236, 72, 153, 1)',
                    backgroundColor: 'rgba(236, 72, 153, 0.1)',
                    type: 'line',
                    yAxisID: 'y2',
                    borderWidth: 1,
                    pointRadius: 1,
                    pointHoverRadius: 3,
                    fill: false,
                    hidden: true
                },
                // 布林带
                {
                    label: 'Boll Upper',
                    data: indicators.boll_upper,
                    borderColor: 'rgba(34, 197, 94, 1)',
                    backgroundColor: 'rgba(34, 197, 94, 0.1)',
                    type: 'line',
                    yAxisID: 'y3',
                    borderWidth: 1,
                    pointRadius: 1,
                    pointHoverRadius: 1,
                    fill: false,
                    hidden: true
                },
                {
                    label: 'Boll Middle',
                    data: indicators.boll_middle,
                    borderColor: 'rgba(168, 85, 247, 1)',
                    backgroundColor: 'rgba(168, 85, 247, 0.1)',
                    type: 'line',
                    yAxisID: 'y3',
                    borderWidth: 1,
                    pointRadius: 1,
                    pointHoverRadius: 1,
                    fill: false,
                    hidden: true
                },
                {
                    label: 'Boll Lower',
                    data: indicators.boll_lower,
                    borderColor: 'rgba(34, 197, 94, 1)',
                    backgroundColor: 'rgba(34, 197, 94, 0.1)',
                    type: 'line',
                    yAxisID: 'y3',
                    borderWidth: 1,
                    pointRadius: 1,
                    pointHoverRadius: 1,
                    fill: false,
                    hidden: true
                },
                // 七日均线
                {
                    label: 'MA7',
                    data: indicators.ma7,
                    borderColor: 'rgba(251, 146, 60, 1)',
                    backgroundColor: 'rgba(251, 146, 60, 0.1)',
                    type: 'line',
                    yAxisID: 'y3',
                    borderWidth: 1,
                    pointRadius: 1,
                    pointHoverRadius: 1,
                    fill: false,
                    hidden: true
                }
            ]
        };

        const options = {
            ...this.defaultOptions,
            plugins: {
                ...this.defaultOptions.plugins,
                legend: {
                    display: true,
                    position: 'bottom',
                    align: 'end',
                    labels: {
                        color: '#000000',  // 改为黑色，确保在白色背景下可见
                        font: {
                            size: 10
                        },
                        padding: 6,
                        boxWidth: 12,
                        usePointStyle: true
                    }
                }
            },
            scales: {
                x: {
                    ticks: {
                        color: '#9ca3af'
                    },
                    grid: {
                        color: 'rgba(156, 163, 175, 0.2)'
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'MACD',
                        color: '#9ca3af'
                    },
                    ticks: {
                        color: '#9ca3af'
                    }
                },
                y2: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'KDJ',
                        color: '#9ca3af'
                    },
                    grid: {
                        drawOnChartArea: false
                    },
                    ticks: {
                        color: '#9ca3af'
                    },
                    min: 0,
                    max: 100
                },
                y3: {
                    type: 'linear',
                    display: false, // 隐藏第三个Y轴，与价格相关的指标
                    position: 'right'
                }
            }
        };

        this.charts[containerId] = new Chart(ctx, {
            type: 'bar',
            data: chartData,
            options: options
        });
    }

    renderAnalysisChart(containerId, analysis) {
        const ctx = document.getElementById(containerId);
        if (!ctx) {
            console.error(`找不到图表容器: ${containerId}`);
            return;
        }

        // 销毁现有图表
        if (this.charts[containerId]) {
            this.charts[containerId].destroy();
        }

        const confidenceData = {
            labels: ['置信度', '风险水平', '推荐强度'],
            datasets: [{
                label: 'AI分析结果',
                data: [
                    analysis.confidence,
                    this.getRiskScore(analysis.riskLevel),
                    this.getRecommendationScore(analysis.recommendation)
                ],
                backgroundColor: [
                    'rgba(59, 130, 246, 0.6)',
                    'rgba(239, 68, 68, 0.6)',
                    'rgba(16, 185, 129, 0.6)'
                ],
                borderColor: [
                    'rgba(59, 130, 246, 1)',
                    'rgba(239, 68, 68, 1)',
                    'rgba(16, 185, 129, 1)'
                ],
                borderWidth: 2
            }]
        };

        const options = {
            ...this.defaultOptions,
            scales: {
                ...this.defaultOptions.scales,
                y: {
                    ...this.defaultOptions.scales.y,
                    beginAtZero: true,
                    max: 100
                }
            }
        };

        this.charts[containerId] = new Chart(ctx, {
            type: 'radar',
            data: confidenceData,
            options: options
        });
    }

    preparePriceData(priceHistory, type) {
        if (!priceHistory || !priceHistory.labels || !priceHistory.prices) {
            console.error('Invalid price history data provided');
            return { labels: [], datasets: [] };
        }

        return {
            labels: priceHistory.labels,
            datasets: [{
                label: 'Price',
                data: priceHistory.prices,
                borderColor: 'rgba(59, 130, 246, 1)',
                backgroundColor: 'rgba(59, 130, 246, 0.2)',
                borderWidth: 2,
                fill: true,
                tension: 0.1
            }]
        };
    }

    getRiskScore(riskLevel) {
        switch (riskLevel) {
            case 'low': return 25;
            case 'medium': return 50;
            case 'high': return 75;
            default: return 50;
        }
    }

    getRecommendationScore(recommendation) {
        if (recommendation.includes('买入') || recommendation.includes('Buy')) return 80;
        if (recommendation.includes('持有') || recommendation.includes('Hold')) return 50;
        if (recommendation.includes('卖出') || recommendation.includes('Sell')) return 20;
        return 50;
    }

    updateChart(containerId, newData) {
        const chart = this.charts[containerId];
        if (!chart) {
            console.error(`图表不存在: ${containerId}`);
            return;
        }

        // 更新数据
        if (Array.isArray(newData)) {
            chart.data.datasets[0].data = newData;
        } else if (typeof newData === 'object') {
            Object.keys(newData).forEach(key => {
                if (chart.data[key]) {
                    chart.data[key] = newData[key];
                }
            });
        }

        chart.update('active');
    }

    destroy(containerId) {
        if (this.charts[containerId]) {
            this.charts[containerId].destroy();
            delete this.charts[containerId];
        }
    }

    destroyAll() {
        Object.keys(this.charts).forEach(containerId => {
            this.destroy(containerId);
        });
    }

    // 创建迷你图表（用于卡片中的小图表）
    createMiniChart(containerId, data, color = '#3b82f6') {
        const ctx = document.getElementById(containerId);
        if (!ctx) return;

        const miniOptions = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: { enabled: false }
            },
            scales: {
                x: { display: false },
                y: { display: false }
            },
            elements: {
                point: { radius: 0 }
            }
        };

        this.charts[containerId] = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.map((_, i) => i),
                datasets: [{
                    data: data,
                    borderColor: color,
                    backgroundColor: `${color}20`,
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: miniOptions
        });
    }

    // 动画更新数值
    animateValue(elementId, start, end, duration = 1000) {
        const element = document.getElementById(elementId);
        if (!element) return;

        const range = end - start;
        const increment = range / (duration / 16);
        let current = start;

        const timer = setInterval(() => {
            current += increment;
            if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
                current = end;
                clearInterval(timer);
            }
            
            element.textContent = this.formatNumber(current);
            element.classList.add('updating');
            
            setTimeout(() => {
                element.classList.remove('updating');
            }, 100);
        }, 16);
    }

    formatNumber(num) {
        if (Math.abs(num) >= 1e9) {
            return (num / 1e9).toFixed(2) + 'B';
        }
        if (Math.abs(num) >= 1e6) {
            return (num / 1e6).toFixed(2) + 'M';
        }
        if (Math.abs(num) >= 1e3) {
            return (num / 1e3).toFixed(2) + 'K';
        }
        return num.toFixed(2);
    }
}

// 导出模块
window.ChartRenderer = ChartRenderer;