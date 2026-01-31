"""
Test cases for the coach application
"""
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
import json

from .models import (
    CommunicationGoal, TextAnalysis, UserProgress, 
    CommunityPost, PostVote, PostSuggestion
)

class CommunicationGoalModelTest(TestCase):
    """Test the CommunicationGoal model"""
    
    def setUp(self):
        self.goal = CommunicationGoal.objects.create(
            name='negotiate',
            description='Test negotiation goal',
            icon='fas fa-handshake',
            is_active=True
        )
    
    def test_goal_creation(self):
        """Test goal is created correctly"""
        self.assertEqual(self.goal.name, 'negotiate')
        self.assertEqual(str(self.goal), 'Negotiate')
        self.assertTrue(self.goal.is_active)
    
    def test_get_active_goals(self):
        """Test getting active goals"""
        # Create inactive goal
        CommunicationGoal.objects.create(
            name='comfort',
            description='Test comfort goal',
            is_active=False
        )
        
        active_goals = CommunicationGoal.get_active_goals()
        self.assertEqual(active_goals.count(), 1)
        self.assertEqual(active_goals.first(), self.goal)

class TextAnalysisModelTest(TestCase):
    """Test the TextAnalysis model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.goal = CommunicationGoal.objects.create(
            name='motivate',
            description='Motivation goal'
        )
        self.analysis = TextAnalysis.objects.create(
            user=self.user,
            original_text='This is a test message.',
            communication_goal=self.goal,
            emotion_scores={'positive': 80, 'negative': 20},
            tone_analysis={'formal': 70, 'casual': 30},
            suggestions=['Add more enthusiasm'],
            improved_version='This is an improved test message!',
            confidence_score=85.5
        )
    
    def test_analysis_creation(self):
        """Test analysis is created correctly"""
        self.assertEqual(self.analysis.user, self.user)
        self.assertEqual(self.analysis.original_text, 'This is a test message.')
        self.assertEqual(self.analysis.confidence_score, 85.5)
    
    def test_emotion_summary(self):
        """Test emotion summary generation"""
        summary = self.analysis.get_emotion_summary()
        self.assertIn('positive', summary)
        self.assertIn('80.0%', summary)
    
    def test_word_count(self):
        """Test word count property"""
        self.assertEqual(self.analysis.word_count, 5)
    
    def test_character_count(self):
        """Test character count property"""
        self.assertEqual(self.analysis.character_count, 21)

class UserProgressModelTest(TestCase):
    """Test the UserProgress model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='progressuser',
            email='progress@example.com',
            password='testpass123'
        )
        self.progress = UserProgress.objects.create(
            user=self.user,
            overall_score=75,
            empathy_level=80,
            clarity_score=70,
            assertiveness_score=60,
            analyses_completed=10,
            goals_achieved=5
        )
    
    def test_progress_creation(self):
        """Test progress record is created correctly"""
        self.assertEqual(self.progress.user, self.user)
        self.assertEqual(self.progress.overall_score, 75)
        self.assertEqual(self.progress.analyses_completed, 10)
    
    def test_streak_update_first_time(self):
        """Test streak update for first time"""
        self.progress.update_streak()
        self.assertEqual(self.progress.streak_days, 1)
        self.assertEqual(self.progress.longest_streak, 1)
    
    def test_progress_trend(self):
        """Test getting progress trend"""
        # Create some analyses
        goal = CommunicationGoal.objects.create(name='test', description='Test')
        TextAnalysis.objects.create(
            user=self.user,
            original_text='Test 1',
            communication_goal=goal,
            confidence_score=80.0
        )
        TextAnalysis.objects.create(
            user=self.user,
            original_text='Test 2',
            communication_goal=goal,
            confidence_score=85.0
        )
        
        trend = self.progress.get_progress_trend(days=30)
        self.assertEqual(len(trend), 2)
        self.assertIn('confidence', trend[0])

class CommunityPostModelTest(TestCase):
    """Test the CommunityPost model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='communityuser',
            email='community@example.com',
            password='testpass123'
        )
        self.post = CommunityPost.objects.create(
            user=self.user,
            category='business',
            title='Test Communication Issue',
            content='How do I handle difficult conversations?',
            upvotes=10,
            downvotes=2,
            views=50
        )
    
    def test_post_creation(self):
        """Test post is created correctly"""
        self.assertEqual(self.post.title, 'Test Communication Issue')
        self.assertEqual(self.post.category, 'business')
        self.assertTrue(self.post.is_anonymous)
    
    def test_net_votes(self):
        """Test net vote calculation"""
        self.assertEqual(self.post.net_votes, 8)  # 10 - 2
    
    def test_engagement_score(self):
        """Test engagement score calculation"""
        # views * 0.1 + net_votes * 2 + suggestions * 5
        # 50 * 0.1 + 8 * 2 + 0 * 5 = 5 + 16 + 0 = 21
        self.assertEqual(self.post.engagement_score, 21.0)
    
    def test_increment_views(self):
        """Test view increment"""
        original_views = self.post.views
        self.post.increment_views()
        self.post.refresh_from_db()
        self.assertEqual(self.post.views, original_views + 1)

class ViewsTest(TestCase):
    """Test the application views"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='viewtestuser',
            email='viewtest@example.com',
            password='testpass123'
        )
        self.goal = CommunicationGoal.objects.create(
            name='instruct',
            description='Instruction goal'
        )
    
    def test_index_view(self):
        """Test the index view"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'AI Emotional Context Coach')
    
    def test_dashboard_view_anonymous(self):
        """Test dashboard view for anonymous user"""
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.context['user_progress'])
    
    def test_dashboard_view_authenticated(self):
        """Test dashboard view for authenticated user"""
        self.client.login(username='viewtestuser', password='testpass123')
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 200)
        self.assertIsNotNone(response.context['user_progress'])
    
    def test_analyze_text_api_invalid_data(self):
        """Test analyze API with invalid data"""
        response = self.client.post(
            '/api/analyze/',
            data=json.dumps({'text': '', 'goal': 'test'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('error', data)
    
    def test_analyze_text_api_valid_data(self):
        """Test analyze API with valid data"""
        response = self.client.post(
            '/api/analyze/',
            data=json.dumps({
                'text': 'This is a test message for analysis.',
                'goal': 'instruct'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('emotion_scores', data)
        self.assertIn('tone_analysis', data)
        self.assertIn('suggestions', data)
    
    def test_user_progress_api_unauthenticated(self):
        """Test progress API without authentication"""
        response = self.client.get('/api/progress/')
        self.assertEqual(response.status_code, 401)
    
    def test_user_progress_api_authenticated(self):
        """Test progress API with authentication"""
        self.client.login(username='viewtestuser', password='testpass123')
        response = self.client.get('/api/progress/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('overall_score', data)
        self.assertIn('analyses_completed', data)
    
    def test_community_posts_get(self):
        """Test getting community posts"""
        # Create a test post
        CommunityPost.objects.create(
            user=self.user,
            category='business',
            title='Test Post',
            content='Test content'
        )
        
        response = self.client.get('/api/community/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('posts', data)
        self.assertEqual(len(data['posts']), 1)
    
    def test_community_posts_create(self):
        """Test creating a community post"""
        post_data = {
            'category': 'personal',
            'title': 'New Test Post',
            'content': 'This is a new test post content',
            'is_anonymous': True
        }
        
        response = self.client.post(
            '/api/community/',
            data=json.dumps(post_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('post_id', data)
        
        # Verify post was created
        post = CommunityPost.objects.get(id=data['post_id'])
        self.assertEqual(post.title, 'New Test Post')
        self.assertEqual(post.category, 'personal')

class AIModelsIntegrationTest(TestCase):
    """Test AI models integration"""
    
    def test_emotion_analyzer_import(self):
        """Test that emotion analyzer can be imported"""
        try:
            from ai_models.emotion_analyzer import EmotionAnalyzer
            analyzer = EmotionAnalyzer()
            self.assertIsNotNone(analyzer)
        except ImportError:
            self.skipTest("AI models not available")
    
    def test_tone_analyzer_import(self):
        """Test that tone analyzer can be imported"""
        try:
            from ai_models.tone_analyzer import ToneAnalyzer
            analyzer = ToneAnalyzer()
            self.assertIsNotNone(analyzer)
        except ImportError:
            self.skipTest("AI models not available")
    
    def test_suggestion_engine_import(self):
        """Test that suggestion engine can be imported"""
        try:
            from ai_models.suggestion_engine import SuggestionEngine
            engine = SuggestionEngine()
            self.assertIsNotNone(engine)
        except ImportError:
            self.skipTest("AI models not available")
    
    def test_full_analysis_pipeline(self):
        """Test the complete analysis pipeline"""
        try:
            from ai_models.emotion_analyzer import EmotionAnalyzer
            from ai_models.tone_analyzer import ToneAnalyzer
            from ai_models.suggestion_engine import SuggestionEngine
            
            text = "I need you to complete this project by tomorrow."
            goal = "instruct"
            
            # Run full analysis
            emotion_analyzer = EmotionAnalyzer()
            tone_analyzer = ToneAnalyzer()
            suggestion_engine = SuggestionEngine()
            
            emotion_scores = emotion_analyzer.analyze(text)
            tone_analysis = tone_analyzer.analyze(text, goal)
            suggestions = suggestion_engine.generate_suggestions(
                text, goal, emotion_scores, tone_analysis
            )
            
            # Verify results
            self.assertIsInstance(emotion_scores, dict)
            self.assertIsInstance(tone_analysis, dict)
            self.assertIsInstance(suggestions, list)
            
            # Check that we have expected keys
            self.assertIn('positive', emotion_scores)
            self.assertIn('formal', tone_analysis)
            self.assertGreater(len(suggestions), 0)
            
        except ImportError:
            self.skipTest("AI models not available")
