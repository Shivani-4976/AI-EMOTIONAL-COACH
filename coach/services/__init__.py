import random
import string
import logging
from datetime import timedelta
from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.html import strip_tags
from twilio.rest import Client
from twilio.base.exceptions import TwilioException
from ..models import OTPVerification

logger = logging.getLogger(__name__)

class OTPService:
    @staticmethod
    def generate_otp(length=6):
        """Generate a random OTP of specified length"""
        return ''.join(random.choices(string.digits, k=length))

    @staticmethod
    def get_client_ip(request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    @staticmethod
    def create_otp_record(user, verification_type, contact_info, purpose='registration', request=None):
        """Create or update OTP record for user"""
        # Delete existing unverified OTPs for this user, type, and purpose
        OTPVerification.objects.filter(
            user=user,
            verification_type=verification_type,
            purpose=purpose,
            is_verified=False
        ).delete()

        # Generate new OTP
        otp_code = OTPService.generate_otp()
        
        # Create new OTP record
        otp_record = OTPVerification.objects.create(
            user=user,
            verification_type=verification_type,
            purpose=purpose,
            contact_info=contact_info,
            otp_code=otp_code,
            expires_at=timezone.now() + timedelta(seconds=settings.OTP_EXPIRE_TIME),
            ip_address=OTPService.get_client_ip(request) if request else None
        )
        
        return otp_record

    @staticmethod
    def send_email_otp(user, email, purpose='registration', request=None):
        """Send OTP via email"""
        try:
            otp_record = OTPService.create_otp_record(user, 'email', email, purpose, request)
            
            # Determine subject and template based on purpose
            subjects = {
                'registration': 'Verify Your Email - AI Emotional Coach',
                'login': 'Login Verification Code - AI Emotional Coach',
                'password_reset': 'Password Reset Code - AI Emotional Coach',
                'email_verification': 'Email Verification Code - AI Emotional Coach',
            }
            
            subject = subjects.get(purpose, 'Verification Code - AI Emotional Coach')
            
            # HTML email template
            html_message = render_to_string('registration/email_otp.html', {
                'user': user,
                'otp_code': otp_record.otp_code,
                'purpose': purpose,
                'expires_in': 5,  # minutes
            })
            
            # Plain text fallback
            plain_message = strip_tags(html_message)
            
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                html_message=html_message,
                fail_silently=False,
            )
            
            logger.info(f"Email OTP sent successfully to {email} for {purpose}")
            return True, f"OTP sent to your email successfully!"
            
        except Exception as e:
            logger.error(f"Failed to send email OTP to {email} for {purpose}: {str(e)}")
            return False, "Failed to send OTP. Please try again."

    @staticmethod
    def send_sms_otp(user, phone_number, purpose='registration', request=None):
        """Send OTP via SMS using Twilio"""
        try:
            if not all([settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN, settings.TWILIO_PHONE_NUMBER]):
                logger.error("Twilio credentials not configured")
                return False, "SMS service not configured"

            otp_record = OTPService.create_otp_record(user, 'phone', str(phone_number), purpose, request)
            
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            
            # Customize message based on purpose
            messages = {
                'registration': f"Welcome to AI Emotional Coach!\n\nYour verification code is: {otp_record.otp_code}\n\nExpires in 5 minutes.",
                'login': f"AI Emotional Coach Login\n\nYour login code is: {otp_record.otp_code}\n\nExpires in 5 minutes.",
                'password_reset': f"AI Emotional Coach\n\nPassword reset code: {otp_record.otp_code}\n\nExpires in 5 minutes.",
            }
            
            message_body = messages.get(purpose, f"AI Emotional Coach\n\nVerification code: {otp_record.otp_code}\n\nExpires in 5 minutes.")
            
            message = client.messages.create(
                body=message_body,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=str(phone_number)
            )
            
            logger.info(f"SMS OTP sent successfully to {phone_number} for {purpose}. SID: {message.sid}")
            return True, "OTP sent to your phone successfully!"
            
        except TwilioException as e:
            logger.error(f"Twilio error sending SMS to {phone_number} for {purpose}: {str(e)}")
            return False, f"Failed to send SMS: {str(e)}"
        except Exception as e:
            logger.error(f"Failed to send SMS OTP to {phone_number} for {purpose}: {str(e)}")
            return False, "Failed to send OTP. Please try again."

    @staticmethod
    def verify_otp(user, verification_type, otp_code, purpose='registration'):
        """Verify OTP code"""
        try:
            otp_record = OTPVerification.objects.filter(
                user=user,
                verification_type=verification_type,
                purpose=purpose,
                is_verified=False
            ).first()

            if not otp_record:
                return False, "No OTP found. Please request a new one."

            if otp_record.is_expired():
                return False, "OTP has expired. Please request a new one."

            if not otp_record.can_attempt():
                return False, "Maximum attempts exceeded. Please request a new OTP."

            # Increment attempts
            otp_record.attempts += 1
            otp_record.save()

            if otp_record.otp_code == otp_code:
                otp_record.is_verified = True
                otp_record.save()
                
                # Update user profile based on verification type and purpose
                if purpose in ['registration', 'email_verification'] and verification_type == 'email':
                    from ..models import UserProfile
                    profile, created = UserProfile.objects.get_or_create(user=user)
                    profile.is_email_verified = True
                    profile.save()
                    
                elif purpose in ['registration', 'phone_verification'] and verification_type == 'phone':
                    from ..models import UserProfile
                    profile, created = UserProfile.objects.get_or_create(user=user)
                    profile.is_phone_verified = True
                    if not profile.phone_number:
                        profile.phone_number = otp_record.contact_info
                    profile.save()
                
                logger.info(f"OTP verified successfully for {user.username} - {verification_type} ({purpose})")
                return True, "Verification successful!"
            else:
                remaining_attempts = otp_record.max_attempts - otp_record.attempts
                return False, f"Invalid OTP. {remaining_attempts} attempts remaining."

        except Exception as e:
            logger.error(f"Error verifying OTP for {user.username}: {str(e)}")
            return False, "Verification failed. Please try again."

    @staticmethod
    def resend_otp(user, verification_type, purpose='registration', request=None):
        """Resend OTP"""
        try:
            # Get the last OTP record
            last_otp = OTPVerification.objects.filter(
                user=user,
                verification_type=verification_type,
                purpose=purpose
            ).first()

            if not last_otp:
                return False, "No previous OTP found"

            contact_info = last_otp.contact_info

            if verification_type == 'email':
                return OTPService.send_email_otp(user, contact_info, purpose, request)
            elif verification_type == 'phone':
                return OTPService.send_sms_otp(user, contact_info, purpose, request)
            else:
                return False, "Invalid verification type"

        except Exception as e:
            logger.error(f"Error resending OTP for {user.username}: {str(e)}")
            return False, "Failed to resend OTP. Please try again."

    @staticmethod
    def cleanup_expired_otps():
        """Clean up expired OTP records"""
        try:
            expired_otps = OTPVerification.objects.filter(
                expires_at__lt=timezone.now(),
                is_verified=False
            )
            count = expired_otps.count()
            expired_otps.delete()
            logger.info(f"Cleaned up {count} expired OTP records")
            return count
        except Exception as e:
            logger.error(f"Error cleaning up expired OTPs: {str(e)}")
            return 0
