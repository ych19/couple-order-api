from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr

# -------------------------- 邮件配置（改成你自己的）--------------------------
# 发件人邮箱（用来给你发邮件的邮箱，比如你的QQ邮箱）
SENDER_EMAIL = "你的发件邮箱@qq.com"
# 发件人授权码（不是密码！QQ邮箱/163邮箱需要开启SMTP获取）
SENDER_AUTH_CODE = "你的邮箱授权码"
# 收件人邮箱（就是你自己的邮箱，用来接收表单信息）
RECEIVER_EMAIL = "你的收件邮箱@xxx.com"
# SMTP服务器配置（QQ邮箱用smtp.qq.com，163用smtp.163.com）
SMTP_SERVER = "smtp.qq.com"
SMTP_PORT = 465
# ---------------------------------------------------------------------------

app = FastAPI()

# 解决跨域问题（前端访问后端接口用）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境请替换为你的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 定义请求体结构（和前端表单字段对应）
class ConsultForm(BaseModel):
    name: str
    email: EmailStr
    company: str
    phone: str
    subject: str
    content: str = ""


# 发送邮件的核心函数
def send_email(form_data: ConsultForm):
    # 构造邮件正文（HTML格式，更美观）
    email_content = f"""
    <h2>新的咨询表单提交</h2>
    <table border="1" cellpadding="8" cellspacing="0" style="border-collapse: collapse; width: 100%;">
        <tr><td style="width: 20%; background: #f5f5f5;"><strong>姓名</strong></td><td>{form_data.name}</td></tr>
        <tr><td style="background: #f5f5f5;"><strong>邮箱</strong></td><td>{form_data.email}</td></tr>
        <tr><td style="background: #f5f5f5;"><strong>公司名称</strong></td><td>{form_data.company}</td></tr>
        <tr><td style="background: #f5f5f5;"><strong>联系电话</strong></td><td>{form_data.phone}</td></tr>
        <tr><td style="background: #f5f5f5;"><strong>咨询主题</strong></td><td>{form_data.subject}</td></tr>
        <tr><td style="background: #f5f5f5;"><strong>详细需求</strong></td><td>{form_data.content or '无'}</td></tr>
    </table>
    """

    # 构造邮件对象
    msg = MIMEMultipart()
    msg["From"] = formataddr(["咨询表单系统", SENDER_EMAIL])
    msg["To"] = formataddr(["管理员", RECEIVER_EMAIL])
    msg["Subject"] = f"【新咨询】{form_data.subject} - {form_data.name}"

    # 添加正文
    msg.attach(MIMEText(email_content, "html", "utf-8"))

    # 发送邮件
    try:
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
            server.login(SENDER_EMAIL, SENDER_AUTH_CODE)
            server.sendmail(SENDER_EMAIL, [RECEIVER_EMAIL], msg.as_string())
        return True
    except Exception as e:
        print(f"邮件发送失败: {str(e)}")
        return False


# 表单提交接口
@app.post("/api/submit-consult")
async def submit_consult(form: ConsultForm):
    # 发送邮件
    success = send_email(form)
    if not success:
        raise HTTPException(status_code=500, detail="邮件发送失败，请稍后重试")

    return {"code": 200, "msg": "提交成功", "data": None}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)