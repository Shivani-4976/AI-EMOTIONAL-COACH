"""
WebSocket consumers for real-time communication features
"""
import json
import asyncio
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import TextAnalysis, CommunityPost
from ai_models.emotion_analyzer import EmotionAnalyzer
from ai_models.tone_analyzer import ToneAnalyzer
from ai_models.suggestion_engine import SuggestionEngine

class AnalysisConsumer(AsyncWebsocketConsumer):
    """
    Handles real-time text analysis updates
    """
    
    async def connect(self):
        """Accept WebSocket connection"""
        self.room_group_name = 'analysis_updates'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Send welcome message
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': 'Connected to AI Analysis service'
        }))
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection"""
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Handle messages from WebSocket"""
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'analyze_text':
                await self.handle_text_analysis(data)
            elif message_type == 'ping':
                await self.send(text_data=json.dumps({
                    'type': 'pong',
                    'timestamp': data.get('timestamp')
                }))
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Invalid JSON format'
            }))
        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': f'Processing error: {str(e)}'
            }))
    
    async def handle_text_analysis(self, data):
        """Process real-time text analysis request"""
        text = data.get('text', '').strip()
        goal = data.get('goal', 'general')
        
        if not text:
            await self.send(text_data=json.dumps({
                'type': 'analysis_error',
                'message': 'Text is required for analysis'
            }))
            return
        
        # Send processing message
        await self.send(text_data=json.dumps({
            'type': 'analysis_processing',
            'message': 'Analyzing your text...'
        }))
        
        try:
            # Perform analysis (run in thread pool to avoid blocking)
            analysis_result = await self.run_analysis(text, goal)
            
            await self.send(text_data=json.dumps({
                'type': 'analysis_complete',
                'data': analysis_result,
                'message': 'Analysis complete!'
            }))
            
        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'analysis_error',
                'message': f'Analysis failed: {str(e)}'
            }))
    
    async def run_analysis(self, text: str, goal: str):
        """Run AI analysis in a thread pool"""
        def analyze():
            emotion_analyzer = EmotionAnalyzer()
            tone_analyzer = ToneAnalyzer()
            suggestion_engine = SuggestionEngine()
            
            emotion_scores = emotion_analyzer.analyze(text)
            tone_analysis = tone_analyzer.analyze(text, goal)
            suggestions = suggestion_engine.generate_suggestions(
                text, goal, emotion_scores, tone_analysis
            )
            improved_version = suggestion_engine.generate_improved_version(text, suggestions)
            
            # Calculate confidence score
            confidence_score = (
                sum(emotion_scores.values()) / len(emotion_scores) +
                sum(tone_analysis.values()) / len(tone_analysis)
            ) / 2
            
            return {
                'emotion_scores': emotion_scores,
                'tone_analysis': tone_analysis,
                'suggestions': suggestions,
                'improved_version': improved_version,
                'confidence_score': round(confidence_score, 2),
                'goal': goal
            }
        
        # Run in thread pool to avoid blocking the event loop
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, analyze)
    
    async def analysis_update(self, event):
        """Send analysis updates to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'analysis_update',
            'message': event['message'],
            'data': event.get('data', {})
        }))

class CommunityConsumer(AsyncWebsocketConsumer):
    """
    Handles real-time community updates and notifications
    """
    
    async def connect(self):
        """Accept WebSocket connection for community features"""
        self.room_group_name = 'community_updates'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Send welcome message
        await self.send(text_data=json.dumps({
            'type': 'community_connected',
            'message': 'Connected to community updates'
        }))
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection"""
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Handle messages from WebSocket"""
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'new_post':
                await self.handle_new_post(data)
            elif message_type == 'vote_post':
                await self.handle_vote_post(data)
            elif message_type == 'join_category':
                await self.handle_join_category(data)
                
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Invalid JSON format'
            }))
        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': f'Processing error: {str(e)}'
            }))
    
    async def handle_new_post(self, data):
        """Handle new community post creation"""
        post_data = data.get('post_data', {})
        
        # Broadcast new post to all connected clients
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'post_created',
                'message': 'New community post available',
                'post_data': post_data
            }
        )
    
    async def handle_vote_post(self, data):
        """Handle post voting"""
        post_id = data.get('post_id')
        vote_type = data.get('vote_type')
        
        # Broadcast vote update
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'post_voted',
                'message': 'Post vote updated',
                'post_id': post_id,
                'vote_type': vote_type
            }
        )
    
    async def handle_join_category(self, data):
        """Handle user joining specific category updates"""
        category = data.get('category')
        
        # Join category-specific group
        category_group = f'community_{category}'
        await self.channel_layer.group_add(
            category_group,
            self.channel_name
        )
        
        await self.send(text_data=json.dumps({
            'type': 'category_joined',
            'message': f'Joined {category} category updates',
            'category': category
        }))
    
    async def post_created(self, event):
        """Send new post notification to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'new_post',
            'message': event['message'],
            'post_data': event.get('post_data', {})
        }))
    
    async def post_voted(self, event):
        """Send post vote update to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'vote_update',
            'message': event['message'],
            'post_id': event.get('post_id'),
            'vote_type': event.get('vote_type')
        }))
    
    async def post_updated(self, event):
        """Send post update notification to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'post_update',
            'message': event['message'],
            'data': event.get('data', {})
        }))

class ProgressConsumer(AsyncWebsocketConsumer):
    """
    Handles real-time user progress updates
    """
    
    async def connect(self):
        """Accept WebSocket connection for progress tracking"""
        self.user = self.scope['user']
        
        if not self.user.is_authenticated:
            await self.close()
            return
        
        self.room_group_name = f'user_progress_{self.user.id}'
        
        # Join user-specific room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Send current progress data
        progress_data = await self.get_user_progress()
        await self.send(text_data=json.dumps({
            'type': 'progress_connected',
            'message': 'Connected to progress tracking',
            'data': progress_data
        }))
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection"""
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
    
    @database_sync_to_async
    def get_user_progress(self):
        """Get current user progress data"""
        try:
            from .models import UserProgress
            progress, _ = UserProgress.objects.get_or_create(user=self.user)
            return {
                'overall_score': progress.overall_score,
                'empathy_level': progress.empathy_level,
                'clarity_score': progress.clarity_score,
                'assertiveness_score': progress.assertiveness_score,
                'analyses_completed': progress.analyses_completed,
                'goals_achieved': progress.goals_achieved,
                'streak_days': progress.streak_days
            }
        except Exception as e:
            return {'error': str(e)}
    
    async def progress_updated(self, event):
        """Send progress update to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'progress_update',
            'message': event['message'],
            'data': event.get('data', {})
        }))
