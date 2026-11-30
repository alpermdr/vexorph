import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from typing import List, Optional
from logging_config import logger

class EmailService:
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.smtp_from_email = os.getenv("SMTP_FROM_EMAIL", "")

    def send_email(
        self, 
        to_email: str, 
        subject: str, 
        body_text: str, 
        body_html: Optional[str] = None
    ) -> bool:
        if not self.smtp_user or not self.smtp_password:
            logger.warning("SMTP credentials not set. Skipping email delivery.")
            return False

        try:
            # Root message is 'related' to allow inline images (CID)
            msg_root = MIMEMultipart("related")
            msg_root["From"] = self.smtp_from_email
            msg_root["To"] = to_email
            msg_root["Subject"] = subject

            # Alternative part for text/html
            msg_alternative = MIMEMultipart("alternative")
            msg_root.attach(msg_alternative)

            # Attach plain text version
            msg_alternative.attach(MIMEText(body_text, "plain"))

            # Attach HTML version if provided
            if body_html:
                msg_alternative.attach(MIMEText(body_html, "html"))

            # Embed Logo as CID (Inline)
            logo_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../frontend/src/assets/logo_icon.png"))
            if os.path.exists(logo_path):
                with open(logo_path, "rb") as f:
                    img_data = f.read()
                img = MIMEImage(img_data)
                img.add_header("Content-ID", "<logo>")
                img.add_header("Content-Disposition", "inline", filename="logo_icon.png")
                msg_root.attach(img)

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg_root)
            
            logger.info(f"✅ Email successfully sent to {to_email}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to send email to {to_email}: {e}")
            return False

    def send_key_email(self, to_email: str, key: str, tier: str) -> bool:
        subject = "Welcome to Vexorph - Your Access Key is Here!"
        
        # Simple plain text fallback
        text_content = f"Hello,\n\nThank you for choosing Vexorph!\n\nYour {tier.capitalize()} tier access key is: {key}\n\nYou can start using the platform immediately.\n\nBest regards,\nThe Vexorph Team"
        
        # Professional HTML template (Blue & Black Theme)
        html_content = f"""
        <html>
            <body style="font-family: 'Inter', 'Segoe UI', sans-serif; background-color: #050505; color: #ffffff; padding: 40px; text-align: center; margin: 0;">
                <div style="max-width: 600px; margin: 0 auto; background: #0a0a0a; border: 1px solid #1a1a1a; border-radius: 24px; padding: 50px; box-shadow: 0 20px 50px rgba(0,0,0,0.8);">
                    <div style="margin-bottom: 40px; display: flex; align-items: center; justify-content: center; gap: 12px;">
                        <img src="cid:logo" alt="Vexorph Logo" style="height: 32px; width: auto;">
                        <span style="font-size: 26px; font-weight: 900; letter-spacing: 6px; color: #ffffff; text-transform: uppercase; margin-left: 10px;">VEXORPH</span>
                    </div>
                    
                    <h1 style="color: #ffffff; font-size: 32px; margin-bottom: 20px; font-weight: 800; letter-spacing: -0.02em;">Welcome!</h1>
                    <p style="color: #9ca3af; font-size: 16px; line-height: 1.6; max-width: 480px; margin: 0 auto;">Your <strong>{tier.capitalize()}</strong> access key is now active and ready for deployment.</p>
                    
                    <div style="background: #111111; border: 1px solid #222; border-radius: 20px; padding: 30px; margin: 40px 0; position: relative; overflow: hidden;">
                        <div style="position: absolute; top: 0; left: 0; width: 100%; height: 2px; background: linear-gradient(90deg, transparent, #2660ff, transparent);"></div>
                        <p style="color: #4b5563; font-size: 11px; text-transform: uppercase; letter-spacing: 3px; margin-bottom: 15px; font-weight: 700;">PRIVATE ENCRYPTION KEY</p>
                        <code style="color: #2660ff; font-size: 22px; font-family: 'JetBrains Mono', 'Courier New', monospace; word-break: break-all; font-weight: 800; text-shadow: 0 0 15px rgba(38, 96, 255, 0.3);">{key}</code>
                    </div>
                    
                    <div style="margin-top: 60px; padding-top: 30px; border-top: 1px solid #1a1a1a;">
                        <p style="color: #374151; font-size: 11px; margin-top: 25px; letter-spacing: 1.5px; font-weight: 500;">
                            © 2026 VEXORPH
                        </p>
                    </div>
                </div>
            </body>
        </html>
        """
        
        return self.send_email(to_email, subject, text_content, html_content)

email_service = EmailService()
