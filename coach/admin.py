"""
Admin interface configuration for the coach app
"""
from django.contrib import admin
from .models import (
    CommunicationGoal, TextAnalysis, UserProgress, 
    CommunityPost, PostVote, PostSuggestion
)

@admin.register(CommunicationGoal)
class CommunicationGoalAdmin(admin.ModelAdmin):
    """Admin interface for CommunicationGoal model"""
    list_display = ['name', 'description', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at']
    
    def get_readonly_fields(self, request, obj=None):
        if obj:  # Editing an existing object
            return self.readonly_fields + ['name']
        return self.readonly_fields

@admin.register(TextAnalysis)
class TextAnalysisAdmin(admin.ModelAdmin):
    """Admin interface for TextAnalysis model"""
    list_display = [
        'user', 'communication_goal', 'confidence_score', 
        'created_at', 'get_emotion_summary'
    ]
    list_filter = ['communication_goal', 'created_at']
    search_fields = ['user__username', 'original_text']
    readonly_fields = [
        'emotion_scores', 'tone_analysis', 'suggestions', 
        'confidence_score', 'created_at'
    ]
    date_hierarchy = 'created_at'
    
    def get_emotion_summary(self, obj):
        """Display a summary of emotion scores"""
        if not obj.emotion_scores:
            return "No data"
        
        top_emotions = sorted(
            obj.emotion_scores.items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:2]
        
        return ", ".join([f"{emotion}: {score:.1f}" for emotion, score in top_emotions])
    
    get_emotion_summary.short_description = "Top Emotions"
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'communication_goal', 'original_text')
        }),
        ('Analysis Results', {
            'fields': ('emotion_scores', 'tone_analysis', 'confidence_score'),
            'classes': ('collapse',)
        }),
        ('Suggestions', {
            'fields': ('suggestions', 'improved_version'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    """Admin interface for UserProgress model"""
    list_display = [
        'user', 'overall_score', 'empathy_level', 
        'clarity_score', 'assertiveness_score',
        'analyses_completed', 'goals_achieved', 'last_activity'
    ]
    list_filter = ['last_activity', 'created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'last_activity']
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Progress Scores', {
            'fields': (
                'overall_score', 'empathy_level', 
                'clarity_score', 'assertiveness_score'
            )
        }),
        ('Activity Metrics', {
            'fields': ('analyses_completed', 'goals_achieved', 'streak_days')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'last_activity'),
            'classes': ('collapse',)
        }),
    )

@admin.register(CommunityPost)
class CommunityPostAdmin(admin.ModelAdmin):
    """Admin interface for CommunityPost model"""
    list_display = [
        'title', 'category', 'user', 'is_anonymous',
        'upvotes', 'downvotes', 'views', 'created_at'
    ]
    list_filter = ['category', 'is_anonymous', 'created_at']
    search_fields = ['title', 'content', 'user__username']
    readonly_fields = ['created_at', 'updated_at', 'views']
    date_hierarchy = 'created_at'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')
    
    fieldsets = (
        ('Post Information', {
            'fields': ('user', 'title', 'category', 'content', 'is_anonymous')
        }),
        ('Engagement', {
            'fields': ('upvotes', 'downvotes', 'views')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(PostVote)
class PostVoteAdmin(admin.ModelAdmin):
    """Admin interface for PostVote model"""
    list_display = ['user', 'post', 'vote_type', 'created_at']
    list_filter = ['vote_type', 'created_at']
    search_fields = ['user__username', 'post__title']
    readonly_fields = ['created_at']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'post')

@admin.register(PostSuggestion)
class PostSuggestionAdmin(admin.ModelAdmin):
    """Admin interface for PostSuggestion model"""
    list_display = [
        'get_post_title', 'user', 'helpful_votes', 
        'created_at', 'get_suggestion_preview'
    ]
    list_filter = ['created_at']
    search_fields = ['post__title', 'suggestion_text', 'user__username']
    readonly_fields = ['created_at']
    
    def get_post_title(self, obj):
        return obj.post.title
    get_post_title.short_description = "Post"
    
    def get_suggestion_preview(self, obj):
        return obj.suggestion_text[:50] + "..." if len(obj.suggestion_text) > 50 else obj.suggestion_text
    get_suggestion_preview.short_description = "Suggestion Preview"
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'post')

# Custom admin site configuration
admin.site.site_header = "AI Emotional Context Coach Admin"
admin.site.site_title = "Coach Admin Portal"
admin.site.index_title = "Welcome to AI Coach Administration"
from .models import (
    UserProfile, OTPVerification, LoginSession, CommunicationGoal,
    UserProgress, TextAnalysis, CommunityPost, PostComment,
    PostVote, UserBookmark
)