"""
Database models for the AI Emotional Context Coach application
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from phonenumber_field.modelfields import PhoneNumberField
from django.apps import apps
from datetime import timedelta, date
import json
import random
import string


class UserProfile(models.Model):
    """
    Extended user profile with additional authentication and preference data
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = PhoneNumberField(blank=True, null=True)
    is_phone_verified = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    
    # Profile information
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    bio = models.TextField(blank=True, max_length=500)
    
    # Preferences
    email_notifications = models.BooleanField(default=True)
    analysis_reminders = models.BooleanField(default=True)
    community_updates = models.BooleanField(default=False)
    preferred_goals = models.JSONField(default=list)
    theme_preference = models.CharField(
        max_length=10,
        choices=[('light', 'Light'), ('dark', 'Dark')],
        default='light'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"

    def __str__(self):
        return f"{self.user.username}'s Profile"

    def get_display_name(self):
        if self.user.first_name and self.user.last_name:
            return f"{self.user.first_name} {self.user.last_name}"
        return self.user.username

    def get_verification_status(self):
        """Get overall verification status"""
        if self.is_email_verified and self.is_phone_verified:
            return "fully_verified"
        elif self.is_email_verified or self.is_phone_verified:
            return "partially_verified"
        return "unverified"


class OTPVerification(models.Model):
    """
    OTP verification for authentication and security
    """
    VERIFICATION_TYPES = [
        ('email', 'Email'),
        ('phone', 'Phone'),
        ('login', 'Login'),
    ]
    
    PURPOSE_CHOICES = [
        ('registration', 'Registration'),
        ('login', 'Login'),
        ('password_reset', 'Password Reset'),
        ('phone_verification', 'Phone Verification'),
        ('email_verification', 'Email Verification'),
        ('account_security', 'Account Security'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    verification_type = models.CharField(max_length=10, choices=VERIFICATION_TYPES)
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES, default='registration')
    contact_info = models.CharField(max_length=255)  # Email or phone number
    otp_code = models.CharField(max_length=6)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    attempts = models.IntegerField(default=0)
    max_attempts = models.IntegerField(default=3)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "OTP Verification"
        verbose_name_plural = "OTP Verifications"
        indexes = [
            models.Index(fields=['user', 'verification_type', 'purpose']),
            models.Index(fields=['otp_code', 'is_verified']),
            models.Index(fields=['expires_at']),
        ]

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(seconds=300)  # 5 minutes
        super().save(*args, **kwargs)

    def is_expired(self):
        return timezone.now() > self.expires_at

    def can_attempt(self):
        return self.attempts < self.max_attempts and not self.is_expired()

    @staticmethod
    def generate_otp():
        return ''.join(random.choices(string.digits, k=6))

    def __str__(self):
        return f"OTP for {self.user.username} - {self.verification_type} ({self.purpose})"


class LoginSession(models.Model):
    """
    Track user login sessions for security
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session_key = models.CharField(max_length=40)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    device_info = models.JSONField(default=dict, blank=True)
    location_info = models.JSONField(default=dict, blank=True)
    
    # Session status
    is_active = models.BooleanField(default=True)
    login_method = models.CharField(
        max_length=20,
        choices=[
            ('password', 'Password'),
            ('otp_email', 'OTP Email'),
            ('otp_sms', 'OTP SMS'),
        ],
        default='password'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    logged_out_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Login Session"
        verbose_name_plural = "Login Sessions"
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['session_key']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.ip_address} ({self.created_at})"

    def mark_as_logged_out(self):
        """Mark session as logged out"""
        self.is_active = False
        self.logged_out_at = timezone.now()
        self.save(update_fields=['is_active', 'logged_out_at'])

    @property
    def duration(self):
        """Get session duration"""
        end_time = self.logged_out_at or timezone.now()
        return end_time - self.created_at


class CommunicationGoal(models.Model):
    """
    Defines different communication goals/intentions
    """
    GOAL_CHOICES = [
        ('negotiate', 'Negotiate'),
        ('comfort', 'Comfort'),
        ('instruct', 'Instruct'),
        ('motivate', 'Motivate'),
        ('apologize', 'Apologize'),
        ('request', 'Request'),
        ('feedback', 'Provide Feedback'),
        ('conflict', 'Resolve Conflict'),
    ]
    
    name = models.CharField(
        max_length=50, 
        choices=GOAL_CHOICES, 
        unique=True,
        help_text="The communication goal identifier"
    )
    description = models.TextField(
        help_text="Detailed description of this communication goal"
    )
    icon = models.CharField(
        max_length=50, 
        blank=True,
        help_text="Font Awesome icon class for UI display"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this goal is available for selection"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Communication Goal"
        verbose_name_plural = "Communication Goals"
    
    def __str__(self):
        return self.get_name_display()
    
    @classmethod
    def get_active_goals(cls):
        """Get all active communication goals"""
        return cls.objects.filter(is_active=True)


class UserProgress(models.Model):
    """
    Tracks user communication improvement over time
    """
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE,
        help_text="User whose progress is being tracked"
    )
    
    # Core communication skills scores (0-100)
    overall_score = models.IntegerField(
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Overall communication effectiveness score"
    )
    empathy_level = models.IntegerField(
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Empathy and emotional intelligence score"
    )
    clarity_score = models.IntegerField(
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Clarity and comprehension score"
    )
    assertiveness_score = models.IntegerField(
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Assertiveness and confidence score"
    )
    diplomacy_score = models.IntegerField(
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Diplomatic and tactful communication score"
    )
    
    # Activity and engagement metrics
    analyses_completed = models.IntegerField(
        default=0,
        help_text="Total number of text analyses completed"
    )
    goals_achieved = models.IntegerField(
        default=0,
        help_text="Number of communication goals successfully achieved"
    )
    streak_days = models.IntegerField(
        default=0,
        help_text="Current consecutive days of platform usage"
    )
    longest_streak = models.IntegerField(
        default=0,
        help_text="Longest consecutive days streak achieved"
    )
    
    # Progress tracking
    improvement_areas = models.JSONField(
        default=list,
        help_text="Areas identified for improvement"
    )
    strength_areas = models.JSONField(
        default=list,
        help_text="Areas identified as user strengths"
    )
    recent_goals = models.JSONField(
        default=list,
        help_text="Recently used communication goals"
    )
    
    # Timestamps
    last_activity = models.DateTimeField(
        auto_now=True,
        help_text="Last time user was active on platform"
    )
    last_streak_date = models.DateField(
        null=True,
        blank=True,
        help_text="Last date counted for streak calculation"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "User Progress"
        verbose_name_plural = "User Progress Records"
        indexes = [
            models.Index(fields=['overall_score']),
            models.Index(fields=['last_activity']),
            models.Index(fields=['analyses_completed']),
        ]
    
    def __str__(self):
        return f"Progress for {self.user.username}"
    
    def update_streak(self):
        """Update user's activity streak"""
        today = date.today()
        
        if self.last_streak_date is None:
            self.streak_days = 1
            self.last_streak_date = today
        elif self.last_streak_date == today:
            pass
        elif self.last_streak_date == today - timedelta(days=1):
            self.streak_days += 1
            self.last_streak_date = today
            self.longest_streak = max(self.longest_streak, self.streak_days)
        else:
            self.streak_days = 1
            self.last_streak_date = today
        
        self.save()
    
    def get_progress_trend(self, days=30):
        """Get progress trend over specified days"""
        from datetime import timedelta
        from django.utils import timezone

        cutoff_date = timezone.now() - timedelta(days=days)
        TextAnalysis = apps.get_model('yourappname', 'TextAnalysis')  # ✅ Fix circular ref

        analyses = TextAnalysis.objects.filter(
            user=self.user,
            created_at__gte=cutoff_date
        ).order_by('created_at')
        
        trend_data = []
        for analysis in analyses:
            trend_data.append({
                'date': analysis.created_at.date(),
                'confidence': analysis.confidence_score,
                'goal': analysis.communication_goal.name
            })
        
        return trend_data
    
    def get_weekly_summary(self):
        """Get weekly progress summary"""
        from datetime import timedelta
        week_ago = timezone.now() - timedelta(days=7)
        TextAnalysis = apps.get_model('yourappname', 'TextAnalysis')  # ✅ Fix circular ref

        recent_analyses = TextAnalysis.objects.filter(
            user=self.user,
            created_at__gte=week_ago
        )
        
        if not recent_analyses:
            return {
                'analyses_count': 0,
                'avg_confidence': 0,
                'most_used_goal': None,
                'improvement_trend': 'no_data'
            }
        
        analyses_count = recent_analyses.count()
        avg_confidence = sum(a.confidence_score for a in recent_analyses) / analyses_count
        
        goal_counts = {}
        for analysis in recent_analyses:
            goal = analysis.communication_goal.name
            goal_counts[goal] = goal_counts.get(goal, 0) + 1
        
        most_used_goal = max(goal_counts.items(), key=lambda x: x[1])[0] if goal_counts else None
        
        if analyses_count >= 3:
            first_half = recent_analyses[:analyses_count//2]
            second_half = recent_analyses[analyses_count//2:]
            
            first_avg = sum(a.confidence_score for a in first_half) / len(first_half)
            second_avg = sum(a.confidence_score for a in second_half) / len(second_half)
            
            if second_avg > first_avg + 5:
                improvement_trend = 'improving'
            elif second_avg < first_avg - 5:
                improvement_trend = 'declining'
            else:
                improvement_trend = 'stable'
        else:
            improvement_trend = 'insufficient_data'
        
        return {
            'analyses_count': analyses_count,
            'avg_confidence': round(avg_confidence, 1),
            'most_used_goal': most_used_goal,
            'improvement_trend': improvement_trend
        }

    def get_achievement_progress(self):
        """Get progress towards achievements"""
        achievements = []
        
        milestones = [10, 25, 50, 100, 250, 500, 1000]
        for milestone in milestones:
            progress = (self.analyses_completed / milestone) * 100
            achievements.append({
                'name': f'Complete {milestone} Analyses',
                'progress': min(progress, 100),
                'completed': self.analyses_completed >= milestone,
                'current': self.analyses_completed,
                'target': milestone
            })
        
        streak_targets = [7, 30, 60, 100, 365]
        for target in streak_targets:
            progress = (self.longest_streak / target) * 100
            achievements.append({
                'name': f'Maintain {target}-Day Streak',
                'progress': min(progress, 100),
                'completed': self.longest_streak >= target,
                'current': self.longest_streak,
                'target': target
            })
        
        return achievements


class TextAnalysis(models.Model):
    """
    Stores text analysis results and AI feedback
    """
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        help_text="User who requested the analysis (null for anonymous)"
    )
    original_text = models.TextField(
        help_text="The original text that was analyzed"
    )
    communication_goal = models.ForeignKey(
        CommunicationGoal, 
        on_delete=models.CASCADE,
        help_text="The intended communication goal"
    )
    
    emotion_scores = models.JSONField(
        default=dict,
        help_text="Emotional analysis scores (e.g., {'positive': 75, 'negative': 25})"
    )
    tone_analysis = models.JSONField(
        default=dict,
        help_text="Tone analysis results (e.g., {'formal': 80, 'casual': 20})"
    )
    suggestions = models.JSONField(
        default=list,
        help_text="List of improvement suggestions from AI"
    )
    improved_version = models.TextField(
        blank=True,
        help_text="AI-generated improved version of the text"
    )
    
    confidence_score = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text="AI confidence in the analysis (0-100)"
    )
    processing_time_ms = models.IntegerField(
        default=0,
        help_text="Time taken to process the analysis in milliseconds"
    )
    model_version = models.CharField(
        max_length=50,
        default="1.0",
        help_text="Version of AI model used for analysis"
    )
    
    user_rating = models.IntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="User rating of analysis quality (1-5 stars)"
    )
    user_feedback = models.TextField(
        blank=True,
        help_text="User feedback on the analysis"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Text Analysis"
        verbose_name_plural = "Text Analyses"
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['communication_goal', '-created_at']),
            models.Index(fields=['confidence_score']),
        ]
    
    def __str__(self):
        return f"Analysis for {self.user or 'Anonymous'} - {self.created_at.date()}"
    
    def get_emotion_summary(self):
        if not self.emotion_scores:
            return "No emotion data"
        
        sorted_emotions = sorted(
            self.emotion_scores.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        return ", ".join([f"{emotion}: {score:.1f}%" for emotion, score in sorted_emotions[:3]])
    
    def get_tone_summary(self):
        if not self.tone_analysis:
            return "No tone data"
        
        sorted_tones = sorted(
            self.tone_analysis.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        return ", ".join([f"{tone}: {score:.1f}%" for tone, score in sorted_tones[:2]])
    
    @property
    def word_count(self):
        return len(self.original_text.split())
    
    @property
    def character_count(self):
        return len(self.original_text)


class CommunityPost(models.Model):
    """
    Community posts for sharing communication examples and getting feedback
    """
    CATEGORY_CHOICES = [
        ('business', 'Business Communication'),
        ('personal', 'Personal Relationships'),
        ('academic', 'Academic/Professional'),
        ('creative', 'Creative Writing'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('featured', 'Featured'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    category = models.CharField(
        max_length=20, 
        choices=CATEGORY_CHOICES,
        default='other'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )   # 👈 added field
    
    analysis = models.OneToOneField(
        TextAnalysis,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Optional link to text analysis"
    )
    
    # Engagement metrics
    views = models.IntegerField(default=0)
    upvotes = models.IntegerField(default=0)
    downvotes = models.IntegerField(default=0)

    # Post visibility
    is_anonymous = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Community Post"
        verbose_name_plural = "Community Posts"
        indexes = [
            models.Index(fields=['category', '-created_at']),
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.title} by {self.user.username}"

    def get_vote_count(self):
        return self.upvotes - self.downvotes

    def increment_views(self):
        self.views = models.F('views') + 1
        self.save(update_fields=['views'])


class PostComment(models.Model):
    """
    Comments on community posts
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE)
    content = models.TextField()
    parent = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='replies'
    )
    is_deleted = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = "Post Comment"
        verbose_name_plural = "Post Comments"
        indexes = [
            models.Index(fields=['post', 'created_at']),
            models.Index(fields=['user', 'created_at']),
        ]

    def __str__(self):
        return f"Comment by {self.user.username} on {self.post.title}"

    def soft_delete(self):
        self.is_deleted = True
        self.save(update_fields=['is_deleted'])


class PostVote(models.Model):
    """
    Votes (upvote/downvote) on community posts
    """
    VOTE_CHOICES = [
        ('up', 'Upvote'),
        ('down', 'Downvote'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE)
    vote_type = models.CharField(max_length=4, choices=VOTE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'post'], name='unique_user_post_vote')
        ]
        verbose_name = "Post Vote"
        verbose_name_plural = "Post Votes"
        indexes = [
            models.Index(fields=['post', 'vote_type']),
        ]

    def __str__(self):
        return f"{self.user.username} voted {self.vote_type} on {self.post.title}"


class UserBookmark(models.Model):
    """
    Bookmarked community posts by users
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'post'], name='unique_user_post_bookmark')
        ]
        verbose_name = "User Bookmark"
        verbose_name_plural = "User Bookmarks"

    def __str__(self):
        return f"{self.user.username} bookmarked {self.post.title}"
class PostSuggestion(models.Model):
    """
    Suggestions (AI or user-generated) linked to CommunityPosts
    """
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE, related_name="suggestions")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    suggestion_text = models.TextField()
    helpful_votes = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Suggestion for {self.post.title} by {self.user.username if self.user else 'AI'}"
