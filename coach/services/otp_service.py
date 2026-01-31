# coach/services/otp_service.py
import random
import string
from datetime import datetime, timedelta

class OTPService:
    """
    Service to generate and validate OTP codes
    """

    def __init__(self, expiry_minutes=5):
        self.expiry_minutes = expiry_minutes

    def generate_otp(self, length=6):
        """Generate a numeric OTP"""
        otp = ''.join(random.choices(string.digits, k=length))
        expiry_time = datetime.now() + timedelta(minutes=self.expiry_minutes)
        return otp, expiry_time

    def validate_otp(self, otp, stored_otp, expiry_time):
        """Check if OTP is correct and not expired"""
        if otp != stored_otp:
            return False, "Invalid OTP"
        if datetime.now() > expiry_time:
            return False, "OTP expired"
        return True, "OTP valid"
