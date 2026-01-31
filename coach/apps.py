"""
Django app configuration for the coach application
"""
from django.apps import AppConfig

class CoachConfig(AppConfig):
    """Configuration for the coach Django app"""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'coach'
    verbose_name = 'AI Communication Coach'
    
    def ready(self):
        """
        Initialize the app when Django starts
        """
        try:
            # Import signal handlers if any
            import coach.signals  # noqa
        except ImportError:
            pass
        
        # Initialize AI models on startup
        try:
            from ai_models.emotion_analyzer import EmotionAnalyzer
            from ai_models.tone_analyzer import ToneAnalyzer
            from ai_models.suggestion_engine import SuggestionEngine
            
            # Pre-load models for better performance
            EmotionAnalyzer()
            ToneAnalyzer() 
            SuggestionEngine()
        except Exception as e:
            # Log error but don't fail startup
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Could not pre-load AI models: {e}")
