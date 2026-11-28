"""Email notification for inquiries."""
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from urllib.parse import quote

from flask import current_app


def send_inquiry_email(inquiry) -> bool:
    """Send an email notification about a new inquiry. Returns True if sent."""
    server = current_app.config.get("MAIL_SERVER")
    if not server:
        current_app.logger.info("Mail not configured; skipping email notification.")
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"New inquiry from {inquiry.full_name}"
        msg["From"] = current_app.config.get("MAIL_DEFAULT_SENDER") or "noreply@localhost"
        msg["To"] = current_app.config.get("MAIL_USERNAME") or "admin@localhost"

        body = f"""Hello,

You have a new inquiry:

Name: {inquiry.full_name}
Email: {inquiry.email}
Phone: {inquiry.phone or "—"}
Service: {inquiry.service}
Budget: {inquiry.budget or "—"}

Description:
{inquiry.description}

Reply on WhatsApp: https://wa.me/919117429345?text={quote(f"Hello, I'm following up on your inquiry about {inquiry.service}. Can we discuss?")}
"""
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(server, int(current_app.config.get("MAIL_PORT", 587))) as smtp:
            if current_app.config.get("MAIL_USE_TLS"):
                smtp.starttls()
            username = current_app.config.get("MAIL_USERNAME")
            password = current_app.config.get("MAIL_PASSWORD")
            if username and password:
                smtp.login(username, password)
            smtp.send_message(msg)
        current_app.logger.info(f"Email notification sent for inquiry {inquiry.id}")
        return True
    except Exception as e:
        current_app.logger.error(f"Failed to send inquiry email: {e}")
        return False