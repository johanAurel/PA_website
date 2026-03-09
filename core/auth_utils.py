"""
Authentication utilities: password hashing, 2FA code generation/validation.
"""
import hashlib
import secrets
import string
from datetime import datetime, timedelta
from django.conf import settings
from django.core.mail import send_mail

def hash_password(raw: str) -> str:
    """SHA-256 hash with app secret salt. Use bcrypt/argon2 in production."""
    salted = raw + settings.SECRET_KEY
    return hashlib.sha256(salted.encode()).hexdigest()

def check_password(raw: str, hashed: str) -> bool:
    return hash_password(raw) == hashed

def generate_2fa_code(length: int = 10) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))

def get_2fa_expiry() -> str:
    return (datetime.utcnow() + timedelta(seconds=settings.TWO_FA_EXPIRY_SECONDS)).isoformat()

def validate_2fa_code(stored_code: str, stored_expiry: str, submitted_code: str) -> bool:
    if not stored_code or not stored_expiry:
        return False
    if datetime.utcnow() > datetime.fromisoformat(stored_expiry):
        return False
    return secrets.compare_digest(stored_code, submitted_code)

def send_2fa_email(to_email: str, code: str, firm_name: str):
    send_mail(
        subject=f"{firm_name} – Your Authentication Code",
        message=(
            f"Your one-time authentication code is:\n\n"
            f"    {code}\n\n"
            f"This code expires in 5 minutes and is invalidated if the page is refreshed.\n\n"
            f"If you did not request this, please contact us immediately."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[to_email],
        fail_silently=False,
    )
