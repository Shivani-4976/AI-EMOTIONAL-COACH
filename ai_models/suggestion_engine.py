"""
AI-powered suggestion engine for improving communication
"""
from typing import Dict, List, Tuple
import random
import re

class SuggestionEngine:
    """
    Generates context-aware suggestions for improving communication
    """
    
    def __init__(self):
        self.suggestion_templates = {
            'empathy': [
                "Consider adding: 'I understand this might be {emotion} for you...'",
                "Try: 'I can see how {situation} could be {feeling}...'",
                "Add empathy with: 'I imagine you might be feeling {emotion} about this...'",
                "Show understanding: 'That sounds {adjective}, and I can understand why...'"
            ],
            'assertiveness': [
                "Be more direct: 'I need you to {action} by {timeframe}'",
                "State clearly: 'This is important because {reason}'",
                "Use stronger language: 'It's essential that we {action}'",
                "Be specific: 'Please {specific_action} so we can {outcome}'"
            ],
            'diplomacy': [
                "Soften with: 'Perhaps we could consider {alternative}'",
                "Use diplomatic language: 'It might be helpful if we {suggestion}'",
                "Try: 'From my perspective, it seems like {observation}'",
                "Consider: 'I wonder if we might explore {option}'"
            ],
            'clarity': [
                "Be more specific: Replace '{vague_term}' with '{specific_term}'",
                "Add context: 'The reason this matters is {explanation}'",
                "Clarify timeline: 'By {specific_date}, we need to {action}'",
                "Define terms: 'When I say {term}, I mean {definition}'"
            ],
            'politeness': [
                "Add courtesy: 'Please {request} when you have a moment'",
                "Use softer language: 'Would it be possible to {request}?'",
                "Show appreciation: 'I would really appreciate if {request}'",
                "Be respectful: 'If it's not too much trouble, could you {request}?'"
            ],
            'warmth': [
                "Add warmth: 'I hope you're doing well...'",
                "Show personal interest: 'How are things going with {topic}?'",
                "Express gratitude: 'Thank you for {specific_action}'",
                "Be encouraging: 'You're doing great with {accomplishment}'"
            ]
        }
        
        self.improvement_strategies = {
            'high_negative': {
                'strategy': 'reduce_negativity',
                'suggestions': [
                    "Replace negative words with neutral or positive alternatives",
                    "Focus on solutions rather than problems",
                    "Use 'and' instead of 'but' to maintain positive flow",
                    "Frame challenges as opportunities for improvement"
                ]
            },
            'low_empathy': {
                'strategy': 'increase_empathy',
                'suggestions': [
                    "Acknowledge the other person's feelings",
                    "Use phrases like 'I understand' or 'I can see how'",
                    "Validate their experience before presenting your view",
                    "Ask questions to show genuine interest"
                ]
            },
            'too_assertive': {
                'strategy': 'soften_approach',
                'suggestions': [
                    "Use 'could' or 'might' instead of 'must' or 'should'",
                    "Add please and thank you",
                    "Explain the reasoning behind requests",
                    "Invite collaboration with 'we' language"
                ]
            },
            'too_formal': {
                'strategy': 'add_warmth',
                'suggestions': [
                    "Use more conversational language",
                    "Add personal touches or friendly greetings",
                    "Use contractions (I'll, we're, can't)",
                    "Show personality while maintaining professionalism"
                ]
            },
            'too_casual': {
                'strategy': 'increase_professionalism',
                'suggestions': [
                    "Use complete words instead of abbreviations",
                    "Add formal greetings and closings",
                    "Use more structured language",
                    "Avoid slang and overly casual expressions"
                ]
            }
        }
        
        self.goal_specific_suggestions = {
            'negotiate': [
                "Present win-win scenarios that benefit both parties",
                "Use data and facts to support your position",
                "Acknowledge the other party's needs and concerns",
                "Propose specific next steps and timelines",
                "Set clear expectations and deadlines",
                "Focus on mutual benefits rather than demands"
            ],
            'comfort': [
                "Validate their emotions without trying to fix everything",
                "Avoid minimizing their feelings or experiences",
                "Offer specific, actionable support",
                "Share similar experiences if appropriate and helpful",
                "Follow up to show continued care and concern",
                "Listen more than you speak"
            ],
            'instruct': [
                "Break down complex tasks into clear, manageable steps",
                "Provide specific deadlines and expectations",
                "Explain the 'why' behind instructions for better buy-in",
                "Offer resources, tools, or support for completion",
                "Check for understanding and invite questions",
                "Be available for clarification and guidance"
            ],
            'motivate': [
                "Highlight their past successes and achievements",
                "Connect current tasks to larger goals and vision",
                "Express genuine confidence in their abilities",
                "Provide encouragement and emotional support",
                "Celebrate progress and milestones achieved",
                "Focus on growth and learning opportunities"
            ],
            'apologize': [
                "Take full responsibility without making excuses",
                "Be specific about what you're apologizing for",
                "Explain concrete steps to prevent future occurrences",
                "Ask how you can make things right or repair damage",
                "Don't blame others or external circumstances",
                "Show genuine remorse and commitment to change"
            ],
            'request': [
                "Be specific about exactly what you need",
                "Explain why the request is important or urgent",
                "Provide necessary context and background information",
                "Suggest alternatives or flexibility where possible",
                "Express gratitude in advance for their consideration",
                "Make it easy for them to say yes"
            ]
        }
        
        self.negative_phrases = [
            "you always", "you never", "you should have", "why didn't you",
            "that's wrong", "you're wrong", "that's stupid", "obviously",
            "clearly you", "how could you", "what's wrong with you"
        ]
        
        self.positive_alternatives = {
            "you always": "I've noticed that sometimes",
            "you never": "it would be helpful if",
            "that's wrong": "I see it differently",
            "obviously": "as you may know",
            "clearly you": "it seems like",
            "but": "and",
            "however": "additionally",
            "unfortunately": "I understand that"
        }
    
    def generate_suggestions(self, text: str, goal: str, emotion_scores: Dict[str, float], 
                           tone_scores: Dict[str, float]) -> List[str]:
        """
        Generate improvement suggestions based on analysis
        
        Args:
            text: Original text
            goal: Communication goal
            emotion_scores: Emotion analysis results
            tone_scores: Tone analysis results
            
        Returns:
            List of specific improvement suggestions
        """
        suggestions = []
        
        # Goal-specific suggestions
        if goal in self.goal_specific_suggestions:
            goal_suggestions = self.goal_specific_suggestions[goal]
            suggestions.extend(random.sample(goal_suggestions, min(2, len(goal_suggestions))))
        
        # Emotion-based suggestions
        if emotion_scores.get('negative', 0) > 60:
            suggestions.extend(self._get_negativity_suggestions(text))
        
        if emotion_scores.get('empathetic', 0) < 30 and goal in ['comfort', 'apologize']:
            suggestions.extend(self._get_empathy_suggestions(text))
        
        # Tone-based suggestions
        if tone_scores.get('assertive', 0) > 80 and goal in ['comfort', 'request']:
            suggestions.extend(self._get_softening_suggestions(text))
        
        if tone_scores.get('formal', 0) > 80 and goal in ['comfort', 'motivate']:
            suggestions.extend(self._get_warmth_suggestions(text))
        
        if tone_scores.get('casual', 0) > 70 and goal in ['negotiate', 'instruct']:
            suggestions.extend(self._get_professionalism_suggestions(text))
        
        # Check for negative phrases
        negative_phrases_found = self._find_negative_phrases(text)
        if negative_phrases_found:
            suggestions.append(f"Consider replacing negative phrases like '{negative_phrases_found[0]}' with more positive alternatives")
        
        # Remove duplicates and limit to 5 suggestions
        unique_suggestions = list(dict.fromkeys(suggestions))
        return unique_suggestions[:5]
    
    def _get_negativity_suggestions(self, text: str) -> List[str]:
        """Generate suggestions to reduce negativity"""
        return [
            "Consider reframing concerns as opportunities for improvement",
            "Use 'and' instead of 'but' to maintain positive flow",
            "Focus on what can be done rather than what went wrong",
            "Replace problem-focused language with solution-focused alternatives"
        ]
    
    def _get_empathy_suggestions(self, text: str) -> List[str]:
        """Generate suggestions to increase empathy"""
        return [
            "Add acknowledgment: 'I understand this situation must be...'",
            "Validate their feelings before presenting solutions",
            "Use 'I can see how...' to show understanding",
            "Ask questions to better understand their perspective"
        ]
    
    def _get_softening_suggestions(self, text: str) -> List[str]:
        """Generate suggestions to soften assertive tone"""
        return [
            "Replace 'you must' with 'could you please'",
            "Add reasoning: 'This would help because...'",
            "Use collaborative language: 'Let's work together to...'",
            "Soften demands with 'it would be helpful if...'"
        ]
    
    def _get_warmth_suggestions(self, text: str) -> List[str]:
        """Generate suggestions to add warmth"""
        return [
            "Start with a friendly greeting or personal touch",
            "Use more conversational language",
            "Add expressions of appreciation or gratitude",
            "Include a personal connection or shared experience"
        ]
    
    def _get_professionalism_suggestions(self, text: str) -> List[str]:
        """Generate suggestions to increase professionalism"""
        return [
            "Use complete words instead of abbreviations",
            "Add formal structure with clear opening and closing",
            "Replace casual expressions with professional language",
            "Use more structured and organized presentation"
        ]
    
    def _find_negative_phrases(self, text: str) -> List[str]:
        """Find negative phrases in the text"""
        found_phrases = []
        text_lower = text.lower()
        
        for phrase in self.negative_phrases:
            if phrase in text_lower:
                found_phrases.append(phrase)
        
        return found_phrases
    
    def generate_improved_version(self, original_text: str, suggestions: List[str]) -> str:
        """
        Generate an improved version of the text based on suggestions
        
        Args:
            original_text: The original communication
            suggestions: List of improvement suggestions
            
        Returns:
            Improved version of the text
        """
        improved = original_text
        
        # Apply basic improvements based on common patterns
        for old_phrase, new_phrase in self.positive_alternatives.items():
            # Case-insensitive replacement while preserving original case
            pattern = re.compile(re.escape(old_phrase), re.IGNORECASE)
            improved = pattern.sub(new_phrase, improved)
        
        # Specific improvements based on negative phrases
        improvements = {
            ' you must ': ' could you please ',
            ' you should ': ' you might consider ',
            ' you need to ': ' it would be helpful if you could ',
            'I need': 'I understand this might be challenging, but I need',
            'This is wrong': 'I see there might be a different approach we could take',
            'Unfortunately,': 'I understand that',
            'However,': 'Additionally,',
        }
        
        for old_phrase, new_phrase in improvements.items():
            if old_phrase.lower() in improved.lower():
                # Find the actual case in the text and replace
                pattern = re.compile(re.escape(old_phrase), re.IGNORECASE)
                improved = pattern.sub(new_phrase, improved)
        
        # Add courtesy if missing
        if not any(word in improved.lower() for word in ['please', 'thank you', 'thanks']):
            improved = improved.rstrip('.') + '. Thank you for your understanding.'
        
        # Ensure proper sentence structure
        improved = improved.strip()
        if improved and not improved.endswith(('.', '!', '?')):
            improved += '.'
        
        return improved
    
    def get_suggestion_explanation(self, suggestion: str, context: Dict) -> str:
        """
        Provide explanation for why a suggestion was made
        
        Args:
            suggestion: The suggestion text
            context: Analysis context (scores, goal, etc.)
            
        Returns:
            Explanation of the suggestion
        """
        explanations = {
            'empathy': "This will help the recipient feel understood and valued",
            'politeness': "Adding courtesy makes communication more respectful and effective",
            'clarity': "Being specific reduces misunderstandings and confusion",
            'warmth': "A friendly tone builds better relationships and cooperation",
            'professionalism': "Formal language is more appropriate for business contexts",
            'assertiveness': "Clear, direct communication helps ensure your needs are understood",
            'diplomacy': "Diplomatic language helps maintain relationships while achieving goals"
        }
        
        # Simple keyword matching for explanation
        for key, explanation in explanations.items():
            if key in suggestion.lower():
                return explanation
        
        return "This improvement will make your communication more effective"
    
    def analyze_readability(self, text: str) -> Dict[str, any]:
        """Analyze text readability and complexity"""
        sentences = re.split(r'[.!?]+', text)
        words = text.split()
        
        avg_sentence_length = len(words) / len(sentences) if sentences else 0
        
        # Count complex words (more than 2 syllables - simplified)
        complex_words = sum(1 for word in words if len(word) > 6)
        complex_word_ratio = complex_words / len(words) if words else 0
        
        readability_score = 100 - (avg_sentence_length * 1.5) - (complex_word_ratio * 100)
        readability_score = max(0, min(100, readability_score))  # Clamp between 0-100
        
        return {
            'readability_score': round(readability_score, 1),
            'avg_sentence_length': round(avg_sentence_length, 1),
            'complex_word_ratio': round(complex_word_ratio * 100, 1),
            'total_words': len(words),
            'total_sentences': len([s for s in sentences if s.strip()])
        }
