"""
email_service.py
─────────────────
Sends transactional emails via Resend SMTP.
"""
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from logging_config import logger


def _send(to: str, subject: str, html: str) -> bool:
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = os.getenv("SMTP_FROM_EMAIL", "noreply@example.com")
        msg["To"]      = to
        msg.attach(MIMEText(html, "html"))

        with smtplib.SMTP(os.getenv("SMTP_SERVER", ""),
                          int(os.getenv("SMTP_PORT", 587))) as s:
            s.ehlo()
            s.starttls()
            s.login(os.getenv("SMTP_USER", ""),
                    os.getenv("SMTP_PASSWORD", ""))
            s.sendmail(msg["From"], [to], msg.as_string())
        logger.info(f"📧 Email sent to {to}: {subject}")
        return True
    except Exception as e:
        logger.error(f"❌ Email send failed to {to}: {e}")
        return False


# ── Templates ──────────────────────────────────────────────────────────────────

def send_welcome_email(to: str, name: str, temp_password: str, plan: str) -> bool:
    subject = "🎉 Welcome to Vexorph — Your Account is Ready"
    html = f"""
    <div style="font-family: 'Segoe UI', sans-serif; max-width: 560px; margin: 0 auto; background: #0e0e0e; color: #e0e0e0; border-radius: 16px; overflow: hidden;">
      <div style="background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); padding: 40px 32px; text-align: center; border-bottom: 1px solid rgba(255,255,255,0.05);">
        <h1 style="margin: 0; font-size: 28px; font-weight: 900; letter-spacing: 4px; color: #fff;">VEXORPH</h1>
        <p style="margin: 8px 0 0; color: rgba(255,255,255,0.5); font-size: 13px; letter-spacing: 2px;">INTELLIGENT AI ORCHESTRATION</p>
      </div>
      <div style="padding: 40px 32px;">
        <h2 style="margin: 0 0 16px; color: #fff; font-size: 22px;">Welcome, {name}! 👋</h2>
        
        <div style="background: rgba(99,102,241,0.08); border: 1px solid rgba(99,102,241,0.2); border-radius: 12px; padding: 24px; margin: 28px 0;">
          <p style="margin: 0 0 8px; font-size: 12px; letter-spacing: 2px; color: rgba(255,255,255,0.4);">YOUR LOGIN CREDENTIALS</p>
          <p style="margin: 0 0 6px;"><span style="color: rgba(255,255,255,0.5);">Email:</span> <strong style="color: #fff;">{to}</strong></p>
          <p style="margin: 0;"><span style="color: rgba(255,255,255,0.5);">Temp Password:</span> <strong style="color: #6366f1; font-family: monospace; font-size: 18px;">{temp_password}</strong></p>
        </div>

        <div style="background: rgba(245,158,11,0.08); border: 1px solid rgba(245,158,11,0.2); border-radius: 8px; padding: 16px; margin-bottom: 28px;">
          <p style="margin: 0; color: rgba(245,158,11,0.9); font-size: 13px;">⚠️ Please change your password after your first login for security.</p>
        </div>
      </div>
      <div style="padding: 24px 32px; border-top: 1px solid rgba(255,255,255,0.05); text-align: center;">
        <p style="margin: 0; color: rgba(255,255,255,0.25); font-size: 12px;">© 2026 VEXORPH</p>
      </div>
    </div>
    """
    return _send(to, subject, html)


def send_plan_upgrade_email(to: str, name: str, old_plan: str, new_plan: str) -> bool:
    subject = f"🚀 Your Vexorph Plan Has Been Upgraded to {new_plan.title()}"
    html = f"""
    <div style="font-family: 'Segoe UI', sans-serif; max-width: 560px; margin: 0 auto; background: #0e0e0e; color: #e0e0e0; border-radius: 16px; overflow: hidden;">
      <div style="background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); padding: 40px 32px; text-align: center; border-bottom: 1px solid rgba(255,255,255,0.05);">
        <h1 style="margin: 0; font-size: 28px; font-weight: 900; letter-spacing: 4px; color: #fff;">VEXORPH</h1>
      </div>
      <div style="padding: 40px 32px;">
        <h2 style="margin: 0 0 16px; color: #fff;">Plan Upgraded! 🎉</h2>
        <p style="color: rgba(255,255,255,0.6); line-height: 1.7;">Hey {name}, your account has been upgraded from <strong>{old_plan.title()}</strong> to <strong style="color: #6366f1;">{new_plan.title()}</strong>.</p>
        <a href="https://vexorph.com.tr/login" style="display: inline-block; background: #6366f1; color: #fff; text-decoration: none; padding: 14px 32px; border-radius: 10px; font-weight: 700; font-size: 15px;">OPEN DASHBOARD →</a>
      </div>
    </div>
    """
    return _send(to, subject, html)
