from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from datetime import datetime
import smtplib
import ssl
from email.mime.text import MIMEText
from email.utils import formataddr

# 创建路由实例
router = APIRouter()

# ================= 配置 =================
YOUR_EMAIL = "2437899276@qq.com"
YOUR_PASSWORD = "xerudxhxvisneagc"  # QQ邮箱16位授权码
SMTP_SERVER = "smtp.qq.com"
SMTP_PORT = 587
# =======================================

def send_email_to_me(form_data):
    try:
        # 创建SSL上下文，解决SSL版本错误
        context = ssl.create_default_context()
        # 587端口+STARTTLS加密连接
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(YOUR_EMAIL, YOUR_PASSWORD)

        # 构建邮件HTML内容
        html_content = f"""
        <h3>📩 新表单咨询</h3>
        <p><strong>提交时间：</strong>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        <hr>
        <p>姓名：{form_data.get('name')}</p>
        <p>邮箱：{form_data.get('email')}</p>
        <p>公司：{form_data.get('company')}</p>
        <p>电话：{form_data.get('phone')}</p>
        <p>咨询主题：{form_data.get('subject')}</p>
        <p>详细需求：{form_data.get('demand', '无')}</p>
        """

        msg = MIMEText(html_content, 'html', 'utf-8')
        msg['From'] = formataddr(("表单提交", YOUR_EMAIL))
        msg['To'] = YOUR_EMAIL
        msg['Subject'] = f"【表单】{form_data.get('name')} - {form_data.get('subject')}"

        # 发送邮件
        server.sendmail(YOUR_EMAIL, [YOUR_EMAIL], msg.as_string())
        server.quit()
        return True, ""
    except Exception as e:
        return False, str(e)

# 定义接口路由（和原Flask接口保持一致）
@router.post("/api/submit-form")
async def submit_form(request: Request):
    try:
        # 兼容JSON和FormData两种提交方式
        if request.headers.get("content-type") == "application/json":
            data = await request.json()
        else:
            data = await request.form()
            data = dict(data)

        # 校验必填字段
        required = ["name", "email", "company", "phone", "subject"]
        for f in required:
            if not data.get(f):
                return JSONResponse(
                    status_code=400,
                    content={"code": 400, "msg": f"{f}不能为空"}
                )

        # 发送邮件
        ok, err = send_email_to_me(data)
        if ok:
            return JSONResponse(
                status_code=200,
                content={"code": 200, "msg": "提交成功！已发送到邮箱"}
            )
        else:
            print("邮件错误：", err)
            return JSONResponse(
                status_code=500,
                content={"code": 500, "msg": f"发送失败：{err}"}
            )

    except Exception as e:
        print("服务器错误：", str(e))
        return JSONResponse(
            status_code=500,
            content={"code": 500, "msg": f"服务器错误：{str(e)}"}
        )