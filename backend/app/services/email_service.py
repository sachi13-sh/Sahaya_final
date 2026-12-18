import json
import os
import urllib.error
import urllib.request


def send_verification_email(to_email: str, full_name: str, otp_code: str) -> bool:
    """
    Sends a 6-digit OTP verification email via Brevo's HTTPS Transactional API.
    Falls back to console logging (Local Dev Mode) when BREVO_API_KEY is not set.
    """
    api_key = os.getenv("BREVO_API_KEY", "").strip()
    sender_email = os.getenv("SMTP_USER", "sahaya.support.verify@gmail.com").strip()
    recipient_name = (full_name or "User").strip()

    if not api_key:
        print(f"[LOCAL DEV MODE] Verification OTP for {to_email}: {otp_code}")
        return True

    url = "https://brevo.com"
    payload = {
        "sender": {"name": "Sahaya Support", "email": sender_email},
        "to": [{"email": to_email, "name": recipient_name}],
        "subject": f"{otp_code} is your Sahaya verification code",
        "htmlContent": f"""
        <div style="font-family: Arial, sans-serif; max-width: 480px; margin: 0 auto; padding: 24px; border: 1px solid #e5e7eb; border-radius: 12px;">
            <h2 style="color: #7c3aed; margin-top: 0;">Verify your Sahaya account</h2>
            <p style="color: #374151; font-size: 15px;">Hi {recipient_name},</p>
            <p style="color: #374151; font-size: 15px;">Use the 6-digit code below to complete your sign-up:</p>
            <div style="background: #f3f4f6; padding: 16px; text-align: center; border-radius: 8px; margin: 20px 0;">
                <span style="font-size: 28px; font-weight: bold; letter-spacing: 6px; color: #111827;">{otp_code}</span>
            </div>
            <p style="color: #6b7280; font-size: 13px;">This code expires in 15 minutes. If you did not request this, you can safely ignore this email.</p>
        </div>
        """,
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "accept": "application/json",
            "api-key": api_key,
            "content-type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            status = response.getcode()
            if 200 <= status < 300:
                print(f"[BREVO] OTP email sent successfully to {to_email} (HTTP {status})")
                return True
            print(f"[BREVO ERROR] Unexpected status {status} for {to_email}")
            return False
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="ignore")
        print(f"[BREVO HTTP ERROR] {e.code}: {error_body}")
        return False
    except Exception as e:
        print(f"[BREVO EXCEPTION] Failed to send email to {to_email}: {e}")
        return False
