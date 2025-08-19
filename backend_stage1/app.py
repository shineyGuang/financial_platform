import os
from config import HTTP_PROXY, HTTPS_PROXY

# 在应用启动时设置代理环境变量
if HTTP_PROXY:
    os.environ['HTTP_PROXY'] = HTTP_PROXY
if HTTPS_PROXY:
    os.environ['HTTPS_PROXY'] = HTTPS_PROXY

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from api.analysis_endpoints import analysis_router
from api.data_endpoints import data_router

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def create_app():
    """创建FastAPI应用"""
    app = FastAPI(
        title="AI Investment Platform API",
        description="AI投资平台后端API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # 启用CORS支持
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 注册路由
    app.include_router(analysis_router)
    app.include_router(data_router)
    
    # 健康检查端点
    @app.get("/")
    async def health_check():
        return {
            'status': 'running',
            'message': 'AI Investment Platform Backend is running',
            'version': '1.0.0'
        }
    
    # API信息端点
    @app.get("/api")
    async def api_info():
        return {
            'name': 'AI Investment Platform API',
            'version': '1.0.0',
            'endpoints': {
                'analysis': {
                    'start': '/api/analysis/start',
                    'progress': '/api/analysis/progress/{task_id}',
                    'result': '/api/analysis/result/{task_id}'
                },
                'data': {
                    'stock': '/api/data/stock/{symbol}',
                    'history': '/api/data/history/{symbol}',
                    'news': '/api/data/news/{symbol}'
                }
            }
        }
        
    return app

app = create_app()

if __name__ == '__main__':
    import uvicorn
    print("🚀 启动AI投资平台后端服务...")
    print("📊 API文档地址: http://localhost:8000/docs")
    print("🔍 健康检查: http://localhost:8000/")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)