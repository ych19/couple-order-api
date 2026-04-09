from fastapi import APIRouter, FastAPI
from pydantic import BaseModel
from datetime import datetime
import smtplib
import ssl
from email.mime.text import MIMEText
from email.utils import formataddr

# ===================== 配置信息 =====================
YOUR_EMAIL = "2437899276@qq.com"
YOUR_PASSWORD = "xerudxhxvisneagc"  # QQ邮箱授权码
SMTP_SERVER = "smtp.qq.com"
SMTP_PORT = 587

# ===================== FastAPI 应用 =====================
app = FastAPI(title="小程序点餐后台", version="1.0")
order_router = APIRouter(prefix="/api", tags=["订单管理"])

# ===================== 商品数据 =====================
goods = [
    {"id": "g_1", "categoryId": "c_1", "name": "宝宝的小吃街", "price": 18, "image": "", "monthlySales": 0,
     "specs": []},
    {"id": "g_2", "categoryId": "c_2", "name": "完美小烤肉", "price": 39, "image": "", "monthlySales": 0, "specs": []},
    {"id": "g_3", "categoryId": "c_2", "name": "超级麦当劳", "price": 29, "image": "", "monthlySales": 0,
     "specs": [{"id": "s_1", "name": "可乐"}, {"id": "s_2", "name": "雪碧"}, {"id": "s_3", "name": "无糖可乐"}]},
    {"id": "g_4", "categoryId": "c_3", "name": "香喷喷烤鱼", "price": 58, "image": "", "monthlySales": 0, "specs": []},
    {"id": "g_5", "categoryId": "c_4", "name": "神奇套餐", "price": 25, "image": "", "monthlySales": 0, "specs": []},
    {"id": "g_6", "categoryId": "c_4", "name": "好吃的火锅", "price": 88, "image": "", "monthlySales": 0, "specs": []}
]

orders = []
order_id = 1


# ===================== 请求模型（支持一次性多菜品） =====================

# 单项商品
class OrderItem(BaseModel):
    good_id: str
    count: int = 1


# 一次提交多个商品
class OrderCreate(BaseModel):
    items: list[OrderItem]  # 关键：数组，支持多菜


# ===================== 邮件发送函数 =====================
def send_email_to_me(content: str):
    try:
        context = ssl.create_default_context()
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(YOUR_EMAIL, YOUR_PASSWORD)

            msg = MIMEText(content, 'plain', 'utf-8')
            msg['From'] = formataddr(("宝贝点单通知", YOUR_EMAIL))
            msg['To'] = YOUR_EMAIL
            msg['Subject'] = "🍔 新订单来啦！"
            server.sendmail(YOUR_EMAIL, [YOUR_EMAIL], msg.as_string())

        return True, "发送成功"
    except Exception as e:
        return False, str(e)

WEBHOOK_URL = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=你的机器人key"
# ===================== 合并订单发邮件 =====================
def push_email_order(order):
    try:
        # 拼接所有菜品
        items_text = ""
        for idx, item in enumerate(order["items"], 1):
            items_text += f"{idx}. {item['good_name']} × {item['count']} 份 → ￥{item['total']}\n"

        content = f"""
🍲 宝宝点单啦！
=====================
📝 订单编号：{order['order_id']}
⏰ 下单时间：{order['create_time']}

🛒 点单商品：
{items_text}
=====================
💰 订单总计：¥{order['total_price']}
💘 快去给宝宝安排！
        """
        success, msg = send_email_to_me(content)
        if success:
            return {"code": 200, "msg": "邮件推送成功"}
        else:
            return {"code": 500, "msg": f"邮件推送失败：{msg}"}
    except Exception as e:
        return {"code": 500, "msg": f"推送异常：{str(e)}"}


# ===================== 订单接口 =====================

# 1. 获取商品列表
@order_router.get("/goods", summary="获取商品列表")
def get_goods():
    return {"code": 200, "msg": "获取成功", "data": goods}


# 2. 创建订单（支持多菜品）
@order_router.post("/order/create", summary="创建订单（支持多菜品）")
def create_order(order: OrderCreate):
    global order_id

    # 校验商品 + 计算总价
    order_items = []
    total_price = 0

    for item in order.items:
        good = next((g for g in goods if g["id"] == item.good_id), None)
        if not good:
            return {"code": 400, "msg": f"商品 {item.good_id} 不存在"}

        item_total = good["price"] * item.count
        order_items.append({
            "good_name": good["name"],
            "price": good["price"],
            "count": item.count,
            "total": item_total
        })
        total_price += item_total

    # 生成订单
    new_order = {
        "order_id": order_id,
        "items": order_items,
        "total_price": total_price,
        "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "待完成"
    }
    orders.append(new_order)
    order_id += 1

    # 发送一封合并邮件
    push_email_order(new_order)

    return {"code": 200, "msg": "点单成功", "data": new_order}


# 3. 获取订单列表
@order_router.get("/order/list", summary="获取订单列表")
def get_orders():
    return {"code": 200, "msg": "获取成功", "data": orders}


# 4. 取消订单
@order_router.post("/order/cancel", summary="取消订单")
def cancel_order(order_id: int):
    for o in orders:
        if o["order_id"] == order_id:
            o["status"] = "已取消"
            return {"code": 200, "msg": "取消成功"}
    return {"code": 400, "msg": "订单不存在"}


# 挂载路由
app.include_router(order_router)

# ===================== 启动 =====================
if __name__ == '__main__':
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)