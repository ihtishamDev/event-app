import aiosmtplib
import random
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import settings

def generate_otp() -> str:
    return str(random.randint(100000, 999999))

async def send_otp_email(to_email: str, otp: str):
    
    subject = "Your Password Reset Code"
    
    body = f"""
    <html>
      <body style="font-family: Arial, sans-serif; padding: 20px;">
        <h2>Password Reset Request</h2>
        <p>Use the code below to reset your password:</p>
        <div style="background:#f4f4f4; padding:20px; text-align:center; 
                    font-size:32px; font-weight:bold; letter-spacing:8px; 
                    border-radius:8px; margin:20px 0;">
          {otp}
        </div>
        <p>This code expires in <strong>10 minutes</strong>.</p>
        <p>If you didn't request this, ignore this email.</p>
      </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = to_email
    msg.attach(MIMEText(body, "html"))

    # ✅ aiosmtplib works perfectly with async/await
    await aiosmtplib.send(
    msg,
    hostname="smtp.gmail.com",
    port=587,
    username=settings.EMAIL_FROM,
    password=settings.EMAIL_PASSWORD,
    start_tls=True,     # ✅ correct for port 587
    use_tls=False,
)