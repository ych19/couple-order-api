from fastapi import APIRouter, FastAPI
from pydantic import BaseModel
from datetime import datetime
import requests

# ===================== 情侣微信推送（PushPlus 免费稳定版） =====================
# 正确官网：https://www.pushplus.plus 微信扫码登录获取 token
PUSHPLUS_TOKEN = "这里替换成你在官网复制的token"

# ===================== FastAPI 应用 =====================
app = FastAPI(title="情侣点餐系统", version="2.0")
order_router = APIRouter(prefix="/api", tags=["订单管理"])

# ===================== 商品数据 =====================
goods = [
    {"id": "g_1", "categoryId": "c_1", "name": "宝宝的小吃街", "price": 18, "image": "", "monthlySales": 0, "specs": []},
    {"id": "g_2", "categoryId": "c_2", "name": "完美小烤肉", "price": 39, "image": "", "monthlySales": 0, "specs": []},
    {"id": "g_3", "categoryId": "c_2", "name": "超级麦当劳", "price": 29, "image": "", "monthlySales": 0,
     "specs": [{"id": "s_1", "name": "可乐"}, {"id": "s_2", "name": "雪碧"}, {"id": "s_3", "name": "无糖可乐"}]},
    {"id": "g_4", "categoryId": "c_3", "name": "香喷喷烤鱼", "price": 58, "image": "", "monthlySales": 0, "specs": []},
    {"id": "g_5", "categoryId": "c_4", "name": "神奇套餐", "price": 25, "image": "", "monthlySales": 0, "specs": []},
    {"id": "g_6", "categoryId": "c_4", "name": "好吃的火锅", "price": 88, "image": "", "monthlySales": 0, "specs": []}
]

orders = []
order_id = 1

# ===================== 请求模型 =====================
class OrderItem(BaseModel):
    good_id: str
    count: int = 1

class OrderCreate(BaseModel):
    items: list[OrderItem]

# ===================== 情侣专属微信推送（修正版） =====================
def send_wechat_message(order):
    try:
        SERVER_KEY = "SCT335260TqU5KWI7js2wAnS2w7Lxx2kqg"
        items_text = "\n".join(
            [f"{idx}. {item['good_name']} × {item['count']}份" for idx, item in enumerate(order["items"], 1)])

        content = f"""
❤️ 宝贝点单啦！
订单编号：{order['order_id']}
下单时间：{order['create_time']}

{items_text}
总计：¥{order['total_price']}

😘 爱你哟
        """

        res = requests.post(
            f"https://sctapi.ftqq.com/{SERVER_KEY}.send",
            data={
                "title": f"❤️ 情侣点餐·新订单 {order['order_id']}",
                "desp": content.strip()
            },
            timeout=10
        )
        print(f"✅ Server酱推送成功：{res.text}")
    except Exception as e:
        print(f"❌ 推送失败：{str(e)}")
# ===================== 订单接口 =====================
@order_router.get("/goods", summary="获取商品列表")
def get_goods():
    return {"code": 200, "msg": "获取成功", "data": goods}

@order_router.post("/order/create", summary="创建订单（情侣专属）")
def create_order(order: OrderCreate):
    global order_id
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

    new_order = {
        "order_id": order_id,
        "items": order_items,
        "total_price": total_price,
        "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "待完成"
    }
    orders.append(new_order)
    order_id += 1

    send_wechat_message(new_order)
    return {"code": 200, "msg": "点单成功", "data": new_order}

@order_router.get("/order/list", summary="订单列表")
def get_orders():
    return {"code": 200, "msg": "成功", "data": orders}

@order_router.post("/order/cancel", summary="取消订单")
def cancel_order(order_id: int):
    for o in orders:
        if o["order_id"] == order_id:
            o["status"] = "已取消"
            return {"code": 200, "msg": "取消成功"}
    return {"code": 400, "msg": "订单不存在"}

# 挂载路由
app.include_router(order_router)

# 启动
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)