# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# 导入你原有的路由
from routes.user import router as user_router
from routes.emilSend import router as email_router
# 导入新的订单路由
from routes.order import router as order_router
# 导入配置
from config import APP_CONFIG

# 初始化FastAPI应用
app = FastAPI(title="点单小程序后端API")

# ===================== 跨域支持（必须保留，解决小程序跨域问题） =====================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===================== 统一注册所有路由 =====================
app.include_router(user_router)       # 你原有的用户路由
app.include_router(email_router)      # 你原有的邮件路由
app.include_router(order_router)       # 新增的订单路由（含推送）

# ===================== 启动服务 =====================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=APP_CONFIG["host"],
        port=APP_CONFIG["port"],
        reload=APP_CONFIG["debug"]
    )