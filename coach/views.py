"""
Enhanced Views for the AI Emotional Context Coach application
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.utils.decorators import method_decorator
from django.views.generic import View
from django.core.paginator import Paginator
from django.db.models import Q, Count, Avg
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
import json
import csv
from datetime import timedelta, date
import logging

# Import authentication views
from .forms import (
    EnhancedUserCreationForm, 
    OTPVerificationForm, 
    OTPLoginForm, 
    ContactInfoForm,
    CustomAuthenticationForm
)
from .services.otp_service import OTPService
from .models import (
    UserProfile, OTPVerification, UserProgress, LoginSession,
    TextAnalysis, CommunicationGoal, CommunityPost, 
    PostSuggestion, PostVote, UserBookmark
)
from ai_models.emotion_analyzer import EmotionAnalyzer
from ai_models.tone_analyzer import ToneAnalyzer  
from ai_models.suggestion_engine import SuggestionEngine

logger = logging.getLogger(__name__)

# Authentication Views
class RegistrationView(View):
    template_name = 'registration/register.html'
    form_class = EnhancedUserCreationForm

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('coach:dashboard')
        
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request.POST)
        
        if form.is_valid():
            # Save user (inactive)
            user = form.save()
            
            # Store user ID and verification method in session
            request.session['pending_user_id'] = user.id
            request.session['verification_method'] = form.cleaned_data['verification_method']
            
            # Send OTP
            verification_method = form.cleaned_data['verification_method']
            
            if verification_method == 'email':
                success, message = OTPService.send_email_otp(user, user.email, 'registration', request)
                contact_info = user.email
            else:
                profile = UserProfile.objects.get(user=user)
                success, message = OTPService.send_sms_otp(user, profile.phone_number, 'registration', request)
                contact_info = str(profile.phone_number)
            
            if success:
                request.session['contact_info'] = contact_info
                messages.success(request, message)
                return redirect('verify_otp')
            else:
                messages.error(request, message)
                user.delete()  # Clean up if OTP sending failed
        
        return render(request, self.template_name, {'form': form})


class CustomLoginView(View):
    template_name = 'registration/login.html'
    form_class = CustomAuthenticationForm

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('coach:dashboard')
        
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request, data=request.POST)
        
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                
                # Create login session record
                LoginSession.objects.create(
                    user=user,
                    session_key=request.session.session_key or 'no-session',
                    ip_address=OTPService.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
                    login_method='password'
                )
                
                messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
                next_url = request.GET.get('next', 'coach:dashboard')
                return redirect(next_url)
        
        return render(request, self.template_name, {'form': form})


class OTPLoginView(View):
    template_name = 'registration/login_otp.html'
    form_class = OTPLoginForm

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('coach:dashboard')
        
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request.POST)
        
        if form.is_valid():
            contact_info = form.cleaned_data['contact_info']
            
            # Find user
            user = None
            verification_type = 'email'
            
            if '@' in contact_info:
                try:
                    user = User.objects.get(email=contact_info)
                    verification_type = 'email'
                except User.DoesNotExist:
                    messages.error(request, 'No account found with this email address.')
                    return render(request, self.template_name, {'form': form})
            else:
                try:
                    profile = UserProfile.objects.get(phone_number=contact_info)
                    user = profile.user
                    verification_type = 'phone'
                except UserProfile.DoesNotExist:
                    messages.error(request, 'No account found with this phone number.')
                    return render(request, self.template_name, {'form': form})
            
            # Store in session
            request.session['otp_login_user_id'] = user.id
            request.session['otp_login_contact'] = contact_info
            request.session['otp_login_type'] = verification_type
            
            # Send OTP
            if verification_type == 'email':
                success, message = OTPService.send_email_otp(user, contact_info, 'login', request)
            else:
                success, message = OTPService.send_sms_otp(user, contact_info, 'login', request)
            
            if success:
                messages.success(request, message)
                return redirect('verify_login_otp')
            else:
                messages.error(request, message)
        
        return render(request, self.template_name, {'form': form})


class OTPVerificationView(View):
    template_name = 'registration/verify_otp.html'
    form_class = OTPVerificationForm

    def dispatch(self, request, *args, **kwargs):
        if not request.session.get('pending_user_id'):
            messages.error(request, 'Invalid verification session.')
            return redirect('register')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        form = self.form_class()
        context = {
            'form': form,
            'verification_method': request.session.get('verification_method', 'email'),
            'contact_info': request.session.get('contact_info', ''),
            'purpose': 'registration'
        }
        return render(request, self.template_name, context)

    def post(self, request):
        form = self.form_class(request.POST)
        
        if form.is_valid():
            user_id = request.session.get('pending_user_id')
            verification_method = request.session.get('verification_method')
            otp_code = form.cleaned_data['otp_code']
            
            try:
                user = User.objects.get(id=user_id)
                success, message = OTPService.verify_otp(user, verification_method, otp_code, 'registration')
                
                if success:
                    # Activate user and log them in
                    user.is_active = True
                    user.save()
                    
                    # Create user progress
                    UserProgress.objects.get_or_create(user=user)
                    
                    # Clear session
                    for key in ['pending_user_id', 'verification_method', 'contact_info']:
                        request.session.pop(key, None)
                    
                    # Log the user in
                    login(request, user)
                    
                    messages.success(request, 'Account verified successfully! Welcome to AI Emotional Coach.')
                    return redirect('coach:dashboard')
                else:
                    messages.error(request, message)
            
            except User.DoesNotExist:
                messages.error(request, 'Invalid verification session.')
                return redirect('register')
        
        context = {
            'form': form,
            'verification_method': request.session.get('verification_method', 'email'),
            'contact_info': request.session.get('contact_info', ''),
            'purpose': 'registration'
        }
        return render(request, self.template_name, context)


class LoginOTPVerificationView(View):
    template_name = 'registration/verify_otp.html'
    form_class = OTPVerificationForm

    def dispatch(self, request, *args, **kwargs):
        if not request.session.get('otp_login_user_id'):
            messages.error(request, 'Invalid login session.')
            return redirect('login_otp')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        form = self.form_class()
        context = {
            'form': form,
            'verification_method': request.session.get('otp_login_type', 'email'),
            'contact_info': request.session.get('otp_login_contact', ''),
            'purpose': 'login'
        }
        return render(request, self.template_name, context)

    def post(self, request):
        form = self.form_class(request.POST)
        
        if form.is_valid():
            user_id = request.session.get('otp_login_user_id')
            verification_type = request.session.get('otp_login_type')
            otp_code = form.cleaned_data['otp_code']
            
            try:
                user = User.objects.get(id=user_id)
                success, message = OTPService.verify_otp(user, verification_type, otp_code, 'login')
                
                if success:
                    # Clear session
                    for key in ['otp_login_user_id', 'otp_login_contact', 'otp_login_type']:
                        request.session.pop(key, None)
                    
                    # Log the user in
                    login(request, user)
                    
                    # Create login session record
                    LoginSession.objects.create(
                        user=user,
                        session_key=request.session.session_key or 'no-session',
                        ip_address=OTPService.get_client_ip(request),
                        user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
                        login_method=f'otp_{verification_type}'
                    )
                    
                    messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
                    return redirect('coach:dashboard')
                else:
                    messages.error(request, message)
            
            except User.DoesNotExist:
                messages.error(request, 'Invalid login session.')
                return redirect('login_otp')
        
        context = {
            'form': form,
            'verification_method': request.session.get('otp_login_type', 'email'),
            'contact_info': request.session.get('otp_login_contact', ''),
            'purpose': 'login'
        }
        return render(request, self.template_name, context)


def custom_logout_view(request):
    """Enhanced logout view"""
    if request.user.is_authenticated:
        # Mark login session as inactive
        try:
            login_session = LoginSession.objects.filter(
                user=request.user,
                session_key=request.session.session_key,
                is_active=True
            ).first()
            if login_session:
                login_session.mark_as_logged_out()
        except Exception:
            pass
        
        username = request.user.username
        logout(request)
        messages.success(request, f'Goodbye {username}! You have been successfully logged out.')
    
    return render(request, 'registration/logged_out.html')


# Main page views
def index(request):
    """Main landing page"""
    context = {
        'total_analyses': TextAnalysis.objects.count(),
        'total_users': UserProfile.objects.count(),
        'featured_posts': CommunityPost.objects.filter(status='featured')[:3],
        'user': request.user,
    }
    return render(request, 'coach/index.html', context)


@login_required
def dashboard(request):
    """Enhanced dashboard with authentication check"""
    # Ensure user profile exists
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    user_progress, created = UserProgress.objects.get_or_create(user=request.user)
    
    recent_analyses = TextAnalysis.objects.filter(
        user=request.user
    ).order_by('-created_at')[:5]
    
    # Calculate achievements
    achievements = _calculate_user_achievements(request.user)
    
    # Get communication goals
    communication_goals = CommunicationGoal.get_active_goals()
    
    context = {
        'user_profile': user_profile,
        'user_progress': user_progress,
        'recent_analyses': recent_analyses,
        'achievements': achievements,
        'communication_goals': communication_goals,
        'total_analyses': TextAnalysis.objects.filter(user=request.user).count(),
        'avg_confidence': TextAnalysis.objects.filter(user=request.user).aggregate(
            avg=Avg('confidence_score'))['avg'] or 0,
    }
    return render(request, 'coach/dashboard.html', context)


def analysis_view(request):
    """Text analysis interface"""
    context = {
        'communication_goals': CommunicationGoal.get_active_goals(),
        'user': request.user,
    }
    return render(request, 'coach/analysis.html', context)


@login_required
def progress_view(request):
    """User progress tracking page"""
    user_progress, _ = UserProgress.objects.get_or_create(user=request.user)
    progress_trend = user_progress.get_progress_trend(days=30)
    
    # Calculate statistics
    total_analyses = TextAnalysis.objects.filter(user=request.user).count()
    avg_confidence = TextAnalysis.objects.filter(
        user=request.user
    ).aggregate(avg_confidence=Avg('confidence_score'))['avg_confidence'] or 0
    
    # Get goal distribution
    goal_stats = TextAnalysis.objects.filter(
        user=request.user
    ).values(
        'communication_goal__name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')
    
    context = {
        'user_progress': user_progress,
        'progress_trend': progress_trend,
        'total_analyses': total_analyses,
        'avg_confidence': round(avg_confidence, 1),
        'goal_stats': goal_stats,
    }
    return render(request, 'coach/progress.html', context)


class CommunityView(View):
    """Community features view"""
    
    def get(self, request):
        posts = CommunityPost.objects.filter(status='active')[:10]
        categories = CommunityPost.CATEGORY_CHOICES
        
        context = {
            'posts': posts,
            'categories': categories,
        }
        return render(request, 'coach/community.html', context)


# API Views
@api_view(['POST'])
@permission_classes([AllowAny])
def analyze_text(request):
    """
    Enhanced API endpoint for analyzing text communication
    """
    try:
        # Parse request data
        if hasattr(request, 'data'):
            data = request.data
        else:
            data = json.loads(request.body.decode('utf-8'))
            
        text = data.get('text', '').strip()
        goal = data.get('goal', 'general')
        
        if not text:
            return JsonResponse({'error': 'Text is required'}, status=400)
        
        if len(text) < 5:
            return JsonResponse({'error': 'Text must be at least 5 characters long'}, status=400)
        
        # Initialize AI analyzers
        emotion_analyzer = EmotionAnalyzer()
        tone_analyzer = ToneAnalyzer()
        suggestion_engine = SuggestionEngine()
        
        # Record start time for performance tracking
        start_time = timezone.now()
        
        # Perform analysis
        emotion_scores = emotion_analyzer.analyze(text)
        tone_analysis = tone_analyzer.analyze(text, goal)
        suggestions = suggestion_engine.generate_suggestions(
            text, goal, emotion_scores, tone_analysis
        )
        improved_version = suggestion_engine.generate_improved_version(
            text, suggestions
        )
        
        # Calculate processing time
        processing_time = (timezone.now() - start_time).total_seconds() * 1000
        
        # Calculate overall confidence
        confidence_score = _calculate_confidence_score(
            emotion_scores, tone_analysis, text
        )
        
        # Save analysis if user is authenticated
        analysis_obj = None
        if request.user.is_authenticated:
            goal_obj, created = CommunicationGoal.objects.get_or_create(
                name=goal,
                defaults={'description': f'Communication goal: {goal}'}
            )
            
            analysis_obj = TextAnalysis.objects.create(
                user=request.user,
                original_text=text,
                communication_goal=goal_obj,
                emotion_scores=emotion_scores,
                tone_analysis=tone_analysis,
                suggestions=suggestions,
                improved_version=improved_version,
                confidence_score=confidence_score,
                processing_time_ms=int(processing_time),
                model_version="1.0"
            )
            
            # Update user progress
            _update_user_progress(request.user, analysis_obj)
        
        # Generate insights
        insights = _generate_contextual_insights(
            emotion_scores, tone_analysis, goal, text
        )
        
        response_data = {
            'analysis_id': analysis_obj.id if analysis_obj else None,
            'emotion_scores': emotion_scores,
            'tone_analysis': tone_analysis,
            'suggestions': suggestions,
            'improved_version': improved_version,
            'confidence_score': round(confidence_score, 2),
            'insights': insights,
            'processing_time_ms': int(processing_time),
            'word_count': len(text.split()),
            'character_count': len(text)
        }
        
        logger.info(f"Text analysis completed for user {request.user} in {processing_time:.2f}ms")
        return JsonResponse(response_data)
        
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}", exc_info=True)
        return JsonResponse({'error': 'Analysis failed. Please try again.'}, status=500)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_progress(request):
    """Get user progress and statistics"""
    progress, created = UserProgress.objects.get_or_create(user=request.user)
    
    # Get recent analyses for trend calculation
    recent_analyses = TextAnalysis.objects.filter(
        user=request.user
    ).order_by('-created_at')[:10]
    
    # Calculate trends
    analysis_trend = []
    for analysis in recent_analyses:
        analysis_trend.append({
            'date': analysis.created_at.strftime('%Y-%m-%d'),
            'confidence': analysis.confidence_score,
            'goal': analysis.communication_goal.name,
            'emotion_summary': analysis.get_emotion_summary()
        })
    
    # Calculate weekly improvement
    week_ago = timezone.now() - timedelta(days=7)
    recent_avg = TextAnalysis.objects.filter(
        user=request.user,
        created_at__gte=week_ago
    ).aggregate(avg=Avg('confidence_score'))['avg']
    
    older_avg = TextAnalysis.objects.filter(
        user=request.user,
        created_at__lt=week_ago
    ).aggregate(avg=Avg('confidence_score'))['avg']
    
    improvement = 0
    if recent_avg and older_avg:
        improvement = round(recent_avg - older_avg, 1)
    
    return Response({
        'overall_score': progress.overall_score,
        'empathy_level': progress.empathy_level,
        'clarity_score': progress.clarity_score,
        'assertiveness_score': progress.assertiveness_score,
        'diplomacy_score': progress.diplomacy_score,
        'analyses_completed': progress.analyses_completed,
        'goals_achieved': progress.goals_achieved,
        'streak_days': progress.streak_days,
        'longest_streak': progress.longest_streak,
        'analysis_trend': analysis_trend,
        'weekly_improvement': improvement,
        'improvement_areas': progress.improvement_areas,
        'strength_areas': progress.strength_areas
    })


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def community_posts(request):
    """Handle community posts listing and creation"""
    
    if request.method == 'GET':
        posts = CommunityPost.objects.filter(status='active')
        category = request.GET.get('category')
        search = request.GET.get('search')
        sort = request.GET.get('sort', 'recent')  # recent, popular, trending
        
        # Apply filters
        if category and category != 'all':
            posts = posts.filter(category=category)
        
        if search:
            posts = posts.filter(
                Q(title__icontains=search) | Q(content__icontains=search)
            )
        
        # Apply sorting
        if sort == 'popular':
            posts = posts.order_by('-upvotes', '-created_at')
        elif sort == 'trending':
            # Simple trending algorithm based on recent votes and views
            week_ago = timezone.now() - timedelta(days=7)
            posts = posts.filter(created_at__gte=week_ago).order_by(
                '-views', '-upvotes', '-created_at'
            )
        else:  # recent
            posts = posts.order_by('-created_at')
        
        # Paginate results
        paginator = Paginator(posts, 20)
        page_number = request.GET.get('page', 1)
        page_obj = paginator.get_page(page_number)
        
        posts_data = []
        for post in page_obj:
            posts_data.append({
                'id': post.id,
                'category': post.get_category_display(),
                'category_code': post.category,
                'title': post.title,
                'content': post.content[:200] + '...' if len(post.content) > 200 else post.content,
                'context': post.context[:100] + '...' if post.context and len(post.context) > 100 else post.context,
                'upvotes': post.upvotes,
                'downvotes': post.downvotes,
                'net_votes': post.net_votes,
                'views': post.views,
                'created_at': post.created_at.strftime('%Y-%m-%d %H:%M'),
                'suggestion_count': post.postsuggestion_set.count(),
                'is_anonymous': post.is_anonymous,
                'author': post.user.username if post.user and not post.is_anonymous else 'Anonymous'
            })
        
        return Response({
            'posts': posts_data,
            'total_pages': paginator.num_pages,
            'current_page': page_obj.number,
            'has_next': page_obj.has_next(),
            'has_previous': page_obj.has_previous(),
            'total_count': paginator.count
        })
    
    elif request.method == 'POST':
        data = request.data
        
        # Validate required fields
        if not data.get('title') or not data.get('content'):
            return Response(
                {'error': 'Title and content are required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        post = CommunityPost.objects.create(
            user=request.user if request.user.is_authenticated else None,
            category=data.get('category', 'personal'),
            title=data.get('title', ''),
            content=data.get('content', ''),
            context=data.get('context', ''),
            is_anonymous=data.get('is_anonymous', True)
        )
        
        return Response({
            'post_id': post.id, 
            'message': 'Post created successfully'
        })


# CSRF exempt for AJAX requests
@csrf_exempt
def resend_otp(request):
    """AJAX endpoint to resend OTP"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method'})
    
    # Check if it's registration or login OTP
    user_id = request.session.get('pending_user_id') or request.session.get('otp_login_user_id')
    verification_method = request.session.get('verification_method') or request.session.get('otp_login_type')
    purpose = 'registration' if request.session.get('pending_user_id') else 'login'
    
    if not user_id or not verification_method:
        return JsonResponse({'success': False, 'message': 'Invalid session'})
    
    try:
        user = User.objects.get(id=user_id)
        success, message = OTPService.resend_otp(user, verification_method, purpose, request)
        
        return JsonResponse({
            'success': success,
            'message': message
        })
    
    except User.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'User not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': 'An error occurred'})


# Helper functions
def _calculate_confidence_score(emotion_scores, tone_analysis, text):
    """Calculate overall confidence score for analysis"""
    text_length_factor = min(len(text.split()) / 20, 1.0)
    
    all_scores = list(emotion_scores.values()) + list(tone_analysis.values())
    score_variation = max(all_scores) - min(all_scores) if all_scores else 0
    consistency_factor = max(0, 1 - (score_variation / 100))
    
    base_confidence = 75
    confidence = base_confidence + (text_length_factor * 15) + (consistency_factor * 10)
    
    return min(max(confidence, 0), 100)


def _update_user_progress(user, analysis):
    """Update user progress based on new analysis"""
    progress, created = UserProgress.objects.get_or_create(user=user)
    
    progress.analyses_completed += 1
    progress.update_streak()
    
    # Calculate new scores based on recent analyses
    recent_analyses = TextAnalysis.objects.filter(
        user=user
    ).order_by('-created_at')[:10]
    
    if recent_analyses:
        avg_empathy = sum([
            max(a.emotion_scores.get('empathetic', 0), 0) 
            for a in recent_analyses
        ]) / len(recent_analyses)
        
        avg_clarity = sum([
            max(a.tone_analysis.get('direct', 0), 0) 
            for a in recent_analyses
        ]) / len(recent_analyses)
        
        avg_assertiveness = sum([
            max(a.tone_analysis.get('assertive', 0), 0) 
            for a in recent_analyses
        ]) / len(recent_analyses)
        
        # Update scores with weighted average
        progress.empathy_level = int(progress.empathy_level * 0.7 + avg_empathy * 0.3)
        progress.clarity_score = int(progress.clarity_score * 0.7 + avg_clarity * 0.3)
        progress.assertiveness_score = int(progress.assertiveness_score * 0.7 + avg_assertiveness * 0.3)
        
        progress.overall_score = int((
            progress.empathy_level + 
            progress.clarity_score + 
            progress.assertiveness_score
        ) / 3)
    
    progress.save()


def _generate_contextual_insights(emotion_scores, tone_analysis, goal, text):
    """Generate contextual insights based on analysis results"""
    insights = []
    
    dominant_emotion = max(emotion_scores.items(), key=lambda x: x[1])
    if dominant_emotion[1] > 70:
        insights.append(f"Your message has a strong {dominant_emotion[0]} tone ({dominant_emotion[1]:.1f}%)")
    
    goal_recommendations = {
        'negotiate': ['diplomatic', 'assertive', 'formal'],
        'comfort': ['empathetic', 'supportive', 'warm'],
        'instruct': ['direct', 'clear', 'assertive'],
        'motivate': ['positive', 'encouraging', 'empathetic']
    }
    
    if goal in goal_recommendations:
        recommended_tones = goal_recommendations[goal]
        missing_tones = []
        
        for tone in recommended_tones:
            if tone in tone_analysis and tone_analysis[tone] < 30:
                missing_tones.append(tone)
        
        if missing_tones:
            insights.append(
                f"For {goal} communications, consider being more {', '.join(missing_tones)}"
            )
    
    word_count = len(text.split())
    if word_count < 10:
        insights.append("Short messages may lack context. Consider adding more detail.")
    elif word_count > 100:
        insights.append("Long messages might lose reader attention. Consider being more concise.")
    
    return insights


def _calculate_user_achievements(user):
    """Calculate user achievements and badges"""
    achievements = []
    
    analyses_count = TextAnalysis.objects.filter(user=user).count()
    progress = UserProgress.objects.filter(user=user).first()
    
    # Analysis milestones
    milestones = [10, 25, 50, 100, 250, 500]
    for milestone in milestones:
        if analyses_count >= milestone:
            achievements.append({
                'name': f'Analysis Master {milestone}',
                'description': f'Completed {milestone} text analyses',
                'icon': 'fas fa-chart-bar',
                'earned': True,
                'date_earned': 'Recently'
            })
    
    # Streak achievements
    if progress:
        if progress.streak_days >= 7:
            achievements.append({
                'name': 'Week Warrior',
                'description': 'Used the platform for 7 consecutive days',
                'icon': 'fas fa-fire',
                'earned': True,
                'date_earned': 'Recently'
            })
        
        if progress.longest_streak >= 30:
            achievements.append({
                'name': 'Monthly Master',
                'description': 'Maintained a 30-day streak',
                'icon': 'fas fa-medal',
                'earned': True,
                'date_earned': 'Recently'
            })
    
    # Community achievements
    posts_count = CommunityPost.objects.filter(user=user).count()
    if posts_count >= 5:
        achievements.append({
            'name': 'Community Contributor',
            'description': 'Shared 5 communications with the community',
            'icon': 'fas fa-users',
            'earned': True,
            'date_earned': 'Recently'
        })
    
    return achievements[:10]
