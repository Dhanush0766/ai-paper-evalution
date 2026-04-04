import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from config import Config


def send_otp_email(recipient_email: str, otp: str, recipient_name: str = "User") -> bool:
    """Send a styled OTP email to the recipient. Returns True on success."""
    subject = "Your FAT System OTP Verification Code"
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #0f0f1a; color: #e0e0e0; margin: 0; padding: 0; }}
        .container {{ max-width: 520px; margin: 40px auto; background: #1a1a2e; border-radius: 16px; overflow: hidden; box-shadow: 0 8px 32px rgba(0,0,0,0.4); }}
        .header {{ background: linear-gradient(135deg, #6c63ff, #3ecfcf); padding: 32px 24px; text-align: center; }}
        .header h1 {{ margin: 0; font-size: 22px; color: #fff; letter-spacing: 1px; }}
        .body {{ padding: 36px 32px; }}
        .otp-box {{ background: #0f0f1a; border: 2px solid #6c63ff; border-radius: 12px; text-align: center; padding: 24px; margin: 24px 0; }}
        .otp-code {{ font-size: 48px; font-weight: 700; letter-spacing: 12px; color: #3ecfcf; }}
        .note {{ font-size: 13px; color: #888; margin-top: 8px; }}
        .footer {{ background: #0f0f1a; text-align: center; padding: 18px; font-size: 12px; color: #555; }}
      </style>
    </head>
    <body>
      <div class="container">
        <div class="header"><h1>🎓 FAT Exam System — Verification</h1></div>
        <div class="body">
          <p>Hello <strong>{recipient_name}</strong>,</p>
          <p>Use the OTP below to complete your login. It is valid for <strong>{Config.OTP_EXPIRY_MINUTES} minutes</strong>.</p>
          <div class="otp-box">
            <div class="otp-code">{otp}</div>
            <div class="note">Do not share this code with anyone.</div>
          </div>
          <p>If you did not request this, please ignore this email.</p>
        </div>
        <div class="footer">FAT Exam Correction System &copy; 2025</div>
      </div>
    </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = Config.SMTP_USER
    msg["To"] = recipient_email
    msg.attach(MIMEText(html_body, "html"))

    # Bypass SMTP for our fake sample users so the demo works smoothly
    if recipient_email.endswith("@fatexam.edu"):
        print(f"\n──────────────────────────────────────────────────")
        print(f"🔑 [DEV MODE] OTP for {recipient_email}")
        print(f"▶▶ {otp} ◀◀")
        print(f"──────────────────────────────────────────────────\n")
        return True

    try:
        with smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(Config.SMTP_USER, Config.SMTP_PASS)
            server.sendmail(Config.SMTP_USER, recipient_email, msg.as_string())
        print(f"[EMAIL] OTP sent to {recipient_email}")
        return True
    except Exception as e:
        print(f"[EMAIL] Failed to send OTP: {e}")
        return False
