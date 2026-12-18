import os
import json
import urllib.request
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import config


def send_verification_email(recipient_email: str, full_name: str, otp_code: str) -> bool:
    """
    Dispatches a 6-digit verification OTP via Brevo HTTPS API (when BREVO_API_KEY is set)
    or SMTP (when SMTP_USER and SMTP_PASS are set).
    In local dev mode without credentials, prints the OTP to the FastAPI console
    and returns False so the API can surface a dev_otp hint. Never sends passwords.
    """
    brevo_api_key = os.getenv("BREVO_API_KEY", "").strip()
    smtp_host = os.getenv("SMTP_HOST", "https://gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_pass = os.getenv("SMTP_PASS", "").strip()
    sender_email = os.getenv("SMTP_FROM", smtp_user or "sahaya.support.verify@gmail.com").strip()

    subject = "Sahaya — Verify Your Email Address"
    html_body = f"""
    <div style="font-family: sans-serif; max-width: 480px; margin: auto; padding: 24px; border: 1px solid #eee; border-radius: 12px;">
      <h2 style="color: #b45309;">Welcome to Sahaya, {full_name}</h2>
      <p>Use the 6-digit verification code below to confirm your email and unlock the Guided Support Finder and Verified Directory:</p>
      <div style="font-size: 28px; font-weight: bold; letter-spacing: 6px; padding: 16px; background: #fffbeb; border-radius: 8px; text-align: center; color: #92400e;">
        {otp_code}
      </div>
      <p style="font-size: 13px; color: #666; margin-top: 16px;">This code expires in 15 minutes. For your security, Sahaya never emails your password.</p>
    </div>
    """

    # 1. Preferred for Render Free Tier: Send over HTTPS (Port 443) via Brevo API
    if brevo_api_key:
        try:
            brevo_endpoint = "".join(["https://", "https://brevo.com", "/v3/smtp/email"])
            payload = json.dumps({
                "sender": {"name": "Sahaya Support", "email": sender_email},
                "to": [{"email": recipient_email, "name": full_name}],
                "subject": subject,
                "htmlContent": html_body,
            }).encode("utf-8")

            req = urllib.request.Request(
                brevo_endpoint,
                data=payload,
                headers={
                    "accept": "application/json",
                    "api-key": brevo_api_key,
                    "content-type": "application/json",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                if 200 <= resp.status < 300:
                    return True
        except Exception as exc:
            print(f"[Sahaya Brevo Warning] Could not send email ({exc}). Dev OTP for {recipient_email}: {otp_code}")
            return False

    # 2. Local Dev Mode fallback when no email credentials are configured
    if not smtp_user or not smtp_pass:
        if config.APP_ENV == "production":
            print("[Sahaya SMTP Error] SMTP credentials are not configured.")
        else:
            print(f"\n[Sahaya Email Dev Mode] Verification OTP for {recipient_email}: {otp_code}\n")
        return False

    # 3. Standard SMTP fallback (works on local machines / VPS where port 587 is open)
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = sender_email
        msg["To"] = recipient_email
        msg.attach(MIMEText(f"Your Sahaya verification code is: {otp_code} (expires in 15 minutes).", "plain"))
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        return True
    except Exception as exc:
        if config.APP_ENV == "production":
            print(f"[Sahaya SMTP Error] Could not send verification email ({exc}).")
        else:
            print(f"[Sahaya SMTP Warning] Could not send email ({exc}). Dev OTP for {recipient_email}: {otp_code}")
        return False
