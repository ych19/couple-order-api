from fastapi import APIRouter, FastAPI, BackgroundTasks
from pydantic import BaseModel
from datetime import datetime
import requests
import time
import json

# ===================== 小程序配置 =====================
APP_ID = "wxdf5cef6c29e582f3"
APP_SECRET = "76fe4c9939b3b1711a731ee9dad13200"
TEMPLATE_ID = "ldrCOxyKKVYzAdw63dp4SyTbDHHbEbcGKfmB4Y6zEGE"

# openid 之间不要加空格
TO_OPENID = "oq8ot40eut2ZyQo73dbbhVr7-vWw"

# 昵称映射
NICKNAME_MAP = {
    "oq8ot40eut2ZyQo73dbbhVr7-vWw": "宝宝"
}

# ===================== FastAPI 应用 =====================
app = FastAPI(title="❤️ 情侣专属点餐系统", version="3.0")
router = APIRouter(prefix="/api", tags=["订单"])

# ===================== 商品数据 =====================
goods = [
    {"id": "g_1", "categoryId": "c_1", "name": "番茄炒蛋", "price": 18, "image": "", "monthlySales": 188, "specs": []},
    {"id": "g_2", "categoryId": "c_1", "name": "青椒土豆丝", "price": 16, "image": "", "monthlySales": 166, "specs": []},
    {"id": "g_3", "categoryId": "c_1", "name": "鱼香茄子", "price": 22, "image": "", "monthlySales": 129, "specs": []},
    {"id": "g_4", "categoryId": "c_1", "name": "麻婆豆腐", "price": 18, "image": "", "monthlySales": 152, "specs": []},
    {"id": "g_5", "categoryId": "c_1", "name": "蒜蓉空心菜", "price": 16, "image": "", "monthlySales": 101, "specs": []},
    {"id": "g_6", "categoryId": "c_1", "name": "地三鲜", "price": 22, "image": "", "monthlySales": 97, "specs": []},
    {"id": "g_7", "categoryId": "c_2", "name": "宫保鸡丁", "price": 28, "image": "", "monthlySales": 143, "specs": [{"id": "s_1", "name": "微辣"}, {"id": "s_2", "name": "中辣"}, {"id": "s_3", "name": "重辣"}]},
    {"id": "g_8", "categoryId": "c_2", "name": "回锅肉", "price": 32, "image": "", "monthlySales": 121, "specs": []},
    {"id": "g_9", "categoryId": "c_2", "name": "红烧肉", "price": 38, "image": "", "monthlySales": 88, "specs": []},
    {"id": "g_10", "categoryId": "c_2", "name": "糖醋里脊", "price": 36, "image": "", "monthlySales": 94, "specs": []},
    {"id": "g_11", "categoryId": "c_2", "name": "黑椒牛柳", "price": 42, "image": "", "monthlySales": 76, "specs": []},
    {"id": "g_12", "categoryId": "c_2", "name": "辣子鸡", "price": 34, "image": "", "monthlySales": 66, "specs": [{"id": "s_4", "name": "微辣"}, {"id": "s_5", "name": "中辣"}, {"id": "s_6", "name": "重辣"}]},
    {"id": "g_13", "categoryId": "c_3", "name": "清蒸鲈鱼", "price": 58, "image": "", "monthlySales": 73, "specs": []},
    {"id": "g_14", "categoryId": "c_3", "name": "酸菜鱼", "price": 68, "image": "", "monthlySales": 112, "specs": [{"id": "s_7", "name": "小份"}, {"id": "s_8", "name": "大份"}]},
    {"id": "g_15", "categoryId": "c_3", "name": "红烧鱼块", "price": 48, "image": "", "monthlySales": 69, "specs": []},
    {"id": "g_16", "categoryId": "c_3", "name": "香煎带鱼", "price": 42, "image": "", "monthlySales": 57, "specs": []},
    {"id": "g_17", "categoryId": "c_3", "name": "椒盐虾", "price": 56, "image": "", "monthlySales": 61, "specs": []},
    {"id": "g_18", "categoryId": "c_4", "name": "米饭", "price": 2, "image": "", "monthlySales": 999, "specs": []},
    {"id": "g_19", "categoryId": "c_4", "name": "蛋炒饭", "price": 18, "image": "", "monthlySales": 214, "specs": []},
    {"id": "g_20", "categoryId": "c_4", "name": "扬州炒饭", "price": 22, "image": "", "monthlySales": 137, "specs": []},
    {"id": "g_21", "categoryId": "c_4", "name": "炸酱面", "price": 24, "image": "", "monthlySales": 119, "specs": []},
    {"id": "g_22", "categoryId": "c_4", "name": "西红柿鸡蛋面", "price": 22, "image": "", "monthlySales": 103, "specs": []},
    {"id": "g_23", "categoryId": "c_5", "name": "紫菜蛋花汤", "price": 12, "image": "", "monthlySales": 201, "specs": []},
    {"id": "g_24", "categoryId": "c_5", "name": "玉米排骨汤", "price": 28, "image": "", "monthlySales": 91, "specs": []},
    {"id": "g_25", "categoryId": "c_5", "name": "冬瓜排骨汤", "price": 26, "image": "", "monthlySales": 84, "specs": []},
    {"id": "g_26", "categoryId": "c_5", "name": "番茄牛腩汤", "price": 32, "image": "", "monthlySales": 77, "specs": []},
    {"id": "g_27", "categoryId": "c_5", "name": "酸辣汤", "price": 16, "image": "", "monthlySales": 128, "specs": []},
    {"id": "g_28", "categoryId": "c_6", "name": "西瓜（切盒）", "price": 12, "image": "", "monthlySales": 168, "specs": []},
    {"id": "g_29", "categoryId": "c_6", "name": "苹果（1个）", "price": 6, "image": "", "monthlySales": 142, "specs": []},
    {"id": "g_30", "categoryId": "c_6", "name": "香蕉（2根）", "price": 8, "image": "", "monthlySales": 133, "specs": []},
    {"id": "g_31", "categoryId": "c_6", "name": "橙子（1个）", "price": 6, "image": "", "monthlySales": 97, "specs": []},
    {"id": "g_32", "categoryId": "c_6", "name": "葡萄（小盒）", "price": 15, "image": "", "monthlySales": 86, "specs": []},
    {"id": "g_33", "categoryId": "c_7", "name": "柠檬蜂蜜水", "price": 12, "image": "", "monthlySales": 165, "specs": [{"id": "s_9", "name": "少冰"}, {"id": "s_10", "name": "正常冰"}]},
    {"id": "g_34", "categoryId": "c_7", "name": "冰红茶", "price": 8, "image": "", "monthlySales": 206, "specs": []},
    {"id": "g_35", "categoryId": "c_7", "name": "可乐", "price": 8, "image": "", "monthlySales": 231, "specs": []},
    {"id": "g_36", "categoryId": "c_7", "name": "奶茶", "price": 16, "image": "", "monthlySales": 173, "specs": [{"id": "s_11", "name": "全糖"}, {"id": "s_12", "name": "半糖"}, {"id": "s_13", "name": "无糖"}]},
    {"id": "g_37", "categoryId": "c_7", "name": "热豆浆", "price": 8, "image": "", "monthlySales": 119, "specs": []}
]

orders = []
order_id = 1

# ===================== 请求模型 =====================
class OrderItem(BaseModel):
    good_id: str
    count: int = 1

class OrderCreate(BaseModel):
    items: list[OrderItem]

# ===================== 微信小程序工具 =====================
access_token_cache = {"token": None, "expire_time": 0}

def get_access_token():
    global access_token_cache
    if access_token_cache["token"] and time.time() < access_token_cache["expire_time"]:
        return access_token_cache["token"]

    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={APP_ID}&secret={APP_SECRET}"
    try:
        res = requests.get(url, timeout=10).json()
        if "access_token" in res:
            access_token_cache["token"] = res["access_token"]
            access_token_cache["expire_time"] = time.time() + res["expires_in"] - 300
            return access_token_cache["token"]
        raise Exception(f"获取token失败: {res}")
    except Exception as e:
        print(f"❌ 获取access_token异常: {e}")
        return None

# ===================== 发送小程序订阅消息（终极完美版：所有字段100%补齐） =====================
# ===================== 发送小程序订阅消息（修复 47003 终极版） =====================
def send_miniprogram_order_msg(order):
    try:
        token = get_access_token()
        if not token:
            print("❌ 未获取到token，停止推送")
            return

        goods_text = "\n".join([
            f"{i+1}. {item['good_name']} ×{item['count']}"
            for i, item in enumerate(order["items"])
        ])

        send_url = f"https://api.weixin.qq.com/cgi-bin/message/subscribe/send?access_token={token}"

        for openid in TO_OPENID.split("|"):
            openid = openid.strip()
            if not openid:
                continue

            name = NICKNAME_MAP.get(openid, "宝贝")

            # ✅ 所有字段严格匹配微信格式：phrase/thing/date/time/amount 完全合规
            data = {
                "touser": openid,
                "template_id": TEMPLATE_ID,
                "page": "pages/order/list",
                "data": {
                    # thing 1-9 （文字，不限制）
                    "thing1": {"value": f"{name}的爱心订单"},
                    "thing2": {"value": "爱心点餐"},
                    "thing3": {"value": "已下单"},
                    "thing4": {"value": goods_text},
                    "thing5": {"value": "等待制作"},
                    "thing6": {"value": "无备注"},
                    "thing7": {"value": "正常配送"},
                    "thing8": {"value": "请耐心等待"},
                    "thing9": {"value": "订单已提交"},

                    # phrase 必须短！1-10个字
                    "phrase2": {"value": "待制作"},
                    "phrase5": {"value": "正常"},  # ✅ 修复这里！

                    # 时间格式必须严格：YYYY-MM-DD HH:mm:ss
                    "date3": {"value": order["create_time"]},
                    "time4": {"value": order["create_time"].split(" ")[1]},

                    # 金额必须带 ¥
                    "amount5": {"value": f"¥{order['total_price']}"}
                }
            }
            print({
                    # thing 1-9 （文字，不限制）
                    "thing1": {"value": f"{name}的爱心订单"},
                    "thing2": {"value": "爱心点餐"},
                    "thing3": {"value": "已下单"},
                    "thing4": {"value": goods_text},
                    "thing5": {"value": "等待制作"},
                    "thing6": {"value": "无备注"},
                    "thing7": {"value": "正常配送"},
                    "thing8": {"value": "请耐心等待"},
                    "thing9": {"value": "订单已提交"},

                    # phrase 必须短！1-10个字
                    "phrase2": {"value": "待制作"},
                    "phrase5": {"value": "正常"},  # ✅ 修复这里！

                    # 时间格式必须严格：YYYY-MM-DD HH:mm:ss
                    "date3": {"value": order["create_time"]},
                    "time4": {"value": order["create_time"].split(" ")[1]},

                    # 金额必须带 ¥
                    "amount5": {"value": f"¥{order['total_price']}"}
                })
            res = requests.post(send_url, json=data, timeout=10)
            result = res.json()

            if result.get("errcode") == 0:
                print(f"✅ 推送成功 → {name}")
            else:
                print(f"❌ 推送失败 → {name}，原因：{result}")

    except Exception as e:
        print(f"❌ 推送异常: {e}")

# ===================== 订单接口 =====================
@router.get("/goods", summary="获取商品列表")
def get_goods():
    return {"code": 200, "msg": "获取成功", "data": goods}

@router.post("/order/create", summary="创建订单")
def create_order(order: OrderCreate, background_tasks: BackgroundTasks):
    # print("-------------------------------")
    # print('order', json.dumps(order))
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
        "status": "待制作"
    }

    orders.append(new_order)
    order_id += 1

    background_tasks.add_task(send_miniprogram_order_msg, new_order)

    return {
        "code": 200,
        "msg": "❤️ 下单成功！宝贝马上收到通知～",
        "data": new_order
    }

@router.get("/order/list", summary="订单列表")
def get_orders():
    return {"code": 200, "msg": "成功", "data": orders}

@router.post("/order/cancel", summary="取消订单")
def cancel_order(order_id: int):
    for o in orders:
        if o["order_id"] == order_id:
            o["status"] = "已取消"
            return {"code": 200, "msg": "取消成功"}
    return {"code": 400, "msg": "订单不存在"}

app.include_router(router)

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)