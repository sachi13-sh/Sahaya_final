import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app import config

def send_verification_email(recipient_email: str, full_name: str, otp_code: str) -> bool:
    """
    Dispatches a 6-digit verification OTP via SMTP when SMTP_USER and SMTP_PASS are set.
    In local dev mode without SMTP credentials, prints the OTP to the FastAPI console
    and returns False so the API can surface a dev_otp hint. Never sends passwords.
    """
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_pass = os.getenv("SMTP_PASS", "").strip()
    sender_email = os.getenv("SMTP_FROM", smtp_user or "noreply@Sahaya.org")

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

    if not smtp_user or not smtp_pass:
        if config.APP_ENV == "production":
            print("[Sahaya SMTP Error] SMTP credentials are not configured.")
        else:
            print(f"\n[Sahaya Email Dev Mode] Verification OTP for {recipient_email}: {otp_code}\n")
        return False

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
