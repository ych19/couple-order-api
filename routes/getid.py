from flask import Flask, request, jsonify
from datetime import datetime
import requests

app = Flask(__name__)

# ===================== 【你只需要改这4个信息】 =====================
APP_ID = "wxdf5cef6c29e582f3"  # 你刚刚查到的小程序ID
APP_SECRET = "85b4fba38c06e28d49b7241b938ac55b"  # 你的小程序密钥
YOUR_OPENID = "这里等会儿替换成你的OpenID"
TEMPLATE_ID = "这里等会儿替换成模板ID"

# ===================== 数据存储 =====================
goods = [
    {"id": 1, "name": "珍珠奶茶", "price": 12},
    {"id": 2, "name": "炸鸡", "price": 18},
    {"id": 3, "name": "汉堡套餐", "price": 25},
    {"id": 4, "name": "可乐", "price": 5}
]
orders = []
order_id = 1


# ===================== 1. 获取商品 =====================
@app.route('/api/goods', methods=['GET'])
def get_goods():
    return jsonify({"code": 200, "msg": "成功", "data": goods})


# ===================== 2. 创建订单 =====================
@app.route('/api/order/create', methods=['POST'])
def create_order():
    global order_id
    data = request.get_json()
    good_id = data.get("good_id")
    count = data.get("count", 1)

    good = next((g for g in goods if g["id"] == good_id), None)
    if not good:
        return jsonify({"code": 400, "msg": "商品不存在"}), 400

    new_order = {
        "order_id": order_id,
        "good_name": good["name"],
        "price": good["price"],
        "count": count,
        "total": good["price"] * count,
        "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "待完成"
    }
    orders.append(new_order)
    order_id += 1

    # 下单后自动推送给你
    push_order(new_order)

    return jsonify({"code": 200, "msg": "点单成功", "data": new_order})


# ===================== 3. 获取订单 =====================
@app.route('/api/order/list', methods=['GET'])
def get_orders():
    return jsonify({"code": 200, "msg": "成功", "data": orders})


# ===================== 4. 取消订单 =====================
@app.route('/api/order/cancel', methods=['POST'])
def cancel_order():
    data = request.get_json()
    oid = data.get("order_id")
    for o in orders:
        if o["order_id"] == oid:
            o["status"] = "已取消"
            return jsonify({"code": 200, "msg": "已取消"})
    return jsonify({"code": 400, "msg": "订单不存在"})


# ===================== 5. 获取 OpenID（你要用） =====================
@app.route('/api/get_openid', methods=['GET'])
def api_get_openid():
    code = request.args.get("code")
    url = f"https://api.weixin.qq.com/sns/jscode2session?appid={APP_ID}&secret={APP_SECRET}&js_code={code}&grant_type=authorization_code"
    res = requests.get(url).json()
    return jsonify(res)


# ===================== 6. 推送消息给你（核心） =====================
def push_order(order):
    try:
        token_url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={APP_ID}&secret={APP_SECRET}"
        token = requests.get(token_url).json().get("access_token")

        push_url = f"https://api.weixin.qq.com/cgi-bin/message/subscribe/send?access_token={token}"
        data = {
            "touser": YOUR_OPENID,
            "template_id": TEMPLATE_ID,
            "data": {
                "thing1": {"value": order["good_name"]},
                "number2": {"value": str(order["count"])},
                "amount3": {"value": f"¥{order['total']}"},
                "time4": {"value": order["create_time"]}
            }
        }
        requests.post(push_url, json=data)
    except:
        pass


# ===================== 启动 =====================
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)