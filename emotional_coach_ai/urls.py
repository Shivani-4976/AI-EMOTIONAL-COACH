from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from coach.views import (
    RegistrationView, 
    OTPVerificationView, 
    LoginOTPVerificationView,
    OTPLoginView,
    CustomLoginView,
    custom_logout_view,
    resend_otp
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('coach.urls')),
    
    # Authentication URLs
    path('accounts/login/', CustomLoginView.as_view(), name='login'),
    path('accounts/login/otp/', OTPLoginView.as_view(), name='login_otp'),
    path('accounts/verify-login-otp/', LoginOTPVerificationView.as_view(), name='verify_login_otp'),
    path('accounts/logout/', custom_logout_view, name='logout'),
    path('accounts/register/', RegistrationView.as_view(), name='register'),
    path('accounts/verify-otp/', OTPVerificationView.as_view(), name='verify_otp'),
    path('accounts/resend-otp/', resend_otp, name='resend_otp'),
    
    # Password reset URLs
    path('accounts/password_reset/', 
         auth_views.PasswordResetView.as_view(
             template_name='registration/password_reset_form.html',
             email_template_name='registration/password_reset_email.html',
             subject_template_name='registration/password_reset_subject.txt'
         ), 
         name='password_reset'),
    path('accounts/password_reset/done/', 
         auth_views.PasswordResetDoneView.as_view(
             template_name='registration/password_reset_done.html'
         ), 
         name='password_reset_done'),
    path('accounts/reset/<uidb64>/<token>/', 
         auth_views.PasswordResetConfirmView.as_view(
             template_name='registration/password_reset_confirm.html'
         ), 
         name='password_reset_confirm'),
    path('accounts/reset/done/', 
         auth_views.PasswordResetCompleteView.as_view(
             template_name='registration/password_reset_complete.html'
         ), 
         name='password_reset_complete'),
]
