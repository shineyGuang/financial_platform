
# AI 投资分析平台 - 学习指南

欢迎来到AI投资分析平台项目！这是一个基于HTML、CSS和原生JavaScript构建的前端应用，旨在通过调用AI模型来分析股票和基金数据，并以图表和报告的形式为用户提供投资建议。

这个项目非常适合熟悉 `JavaScript` 和 `DOM` 操作并希望进一步实践以下技能的开发者：

*   **模块化JavaScript**：通过类（Class）来组织代码。
*   **API交互**：使用 `fetch` 与第三方API通信。
*   **数据可视化**：使用 `Chart.js` 库动态生成图表。
*   **前端应用架构**：了解如何将UI、数据服务和图表渲染分离。

---

## 项目结构

项目的结构非常清晰，主要文件和目录如下：

.
├── backend/         # FastAPI 后端
│   ├── api/           # API 路由
│   ├── services/      # 业务逻辑服务
│   ├── main.py        # FastAPI 应用入口
│   └── requirements.txt # Python 依赖
├── frontend/        # 前端应用
│   ├── css/           # 样式文件
│   ├── js/            # JavaScript 文件
│   ├── images/        # 图片资源
│   └── index.html     # 主页面
└── README.md        # 项目说明

## 技术栈

-   **前端**: HTML, CSS, JavaScript (无框架)
-   **后端**: Python, FastAPI
-   **数据可视化**: Chart.js
-   **AI 集成**: 通过API调用大语言模型 (例如 OpenAI GPT系列)

## 如何运行

### 1. 后端设置

首先，确保你已经安装了 Python 3.7+。

- **进入后端目录**

```bash
cd backend
```


- 启动后端服务

```bash
uvicorn main:app --reload --port 8000
```

  后端服务将在 http://127.0.0.1:8000 上运行。
### 2. 前端设置
前端是纯静态文件，你可以直接在浏览器中打开 frontend/index.html 文件进行访问。

为了获得最佳体验，建议使用一个简单的HTTP服务器来托管前端文件，以避免潜在的CORS问题。

- 使用 Python 启动一个简单的HTTP服务器 (可选)
  
  在项目根目录 ai_investment_platform 下运行:
  
  然后，在浏览器中打开 http://localhost:8080/frontend/ 。
### 3. API 配置
首次打开应用时，会弹出一个对话框要求您输入API密钥、Base URL和模型名称。这些信息将保存在浏览器的 localStorage 中。

- API Key : 您的 OpenAI API 密钥。
- Base URL : 您使用的API服务地址 (例如 https://api.openai.com/v1 )。
- Model : 您希望使用的模型 (例如 gpt-4 , gpt-3.5-turbo )。
## 核心工作流程
1. 用户输入 : 用户在前端界面输入股票/基金代码。
2. API 请求 : 前端向FastAPI后端发送请求。
3. 数据处理 : 后端获取模拟的市场数据，计算技术指标 (如RSI, MACD)。
4. AI 分析 : 后端将处理后的数据构建成一个Prompt，发送给大语言模型进行分析。
5. 返回结果 : AI模型返回JSON格式的分析报告。
6. 前端展示 : 前端接收到所有数据和分析结果，并将其以图表和文本的形式友好地展示给用户。


