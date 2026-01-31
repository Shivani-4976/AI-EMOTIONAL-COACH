"""
Tone analysis for communication context
"""
import re
from typing import Dict, List, Tuple
from collections import Counter

class ToneAnalyzer:
    """
    Analyzes communication tone based on context and goal
    """
    
    def __init__(self):
        self.tone_indicators = {
            'formal': {
                'phrases': [
                    'i would like to', 'please consider', 'i am writing to',
                    'kindly', 'respectfully', 'i hope this finds you well',
                    'dear sir/madam', 'yours sincerely', 'best regards',
                    'i am pleased to inform', 'it is my pleasure to',
                    'i would be grateful if', 'may i suggest'
                ],
                'patterns': [
                    r'\bi would\b', r'\bplease\b', r'\bkindly\b',
                    r'\brespectfully\b', r'\bmay i\b', r'\bcould you\b',
                    r'\bwould you\b', r'\bmight i\b'
                ]
            },
            'casual': {
                'phrases': [
                    'hey there', 'what\'s up', 'no worries', 'sounds good',
                    'let me know', 'talk soon', 'catch you later',
                    'thanks a bunch', 'you got it', 'no problem',
                    'take care', 'see ya', 'what do you think'
                ],
                'patterns': [
                    r'\bhey\b', r'\bhi\b', r'\byeah\b', r'\bsure\b',
                    r'\bcool\b', r'\bawesome\b', r'\bthanks\b',
                    r'\bokay\b', r'\bok\b', r'\byep\b'
                ]
            },
            'assertive': {
                'phrases': [
                    'i need you to', 'you must', 'it is required',
                    'this is not acceptable', 'i demand', 'you will',
                    'i expect', 'this needs to happen', 'you should',
                    'it is essential that', 'i insist', 'you have to'
                ],
                'patterns': [
                    r'\bmust\b', r'\bneed\b', r'\brequire\b',
                    r'\bdemand\b', r'\bexpect\b', r'\bshould\b',
                    r'\binsist\b', r'\bessential\b', r'\bmandatory\b'
                ]
            },
            'diplomatic': {
                'phrases': [
                    'i understand your position', 'perhaps we could',
                    'i suggest we consider', 'it might be helpful',
                    'from my perspective', 'i believe we can find',
                    'let\'s work together', 'would it be possible',
                    'i wonder if we might', 'perhaps we should explore'
                ],
                'patterns': [
                    r'\bperhaps\b', r'\bmight\b', r'\bcould\b',
                    r'\bsuggest\b', r'\bconsider\b', r'\bbelieve\b',
                    r'\bpossibly\b', r'\bmaybe\b'
                ]
            },
            'empathetic': {
                'phrases': [
                    'i understand how you feel', 'that must be difficult',
                    'i can imagine', 'i\'m sorry to hear', 'i feel for you',
                    'that sounds challenging', 'i appreciate your situation',
                    'i can see why', 'that must be frustrating',
                    'i hear what you\'re saying'
                ],
                'patterns': [
                    r'\bunderstand\b', r'\bfeel\b', r'\bimagine\b',
                    r'\bsorry\b', r'\bdifficult\b', r'\bchallenging\b',
                    r'\bappreciate\b', r'\bsympathize\b'
                ]
            },
            'direct': {
                'phrases': [
                    'let\'s get straight to the point', 'simply put',
                    'the bottom line is', 'in short', 'to be direct',
                    'here\'s what we need', 'this is the situation',
                    'the fact is', 'clearly', 'obviously'
                ],
                'patterns': [
                    r'\bsimply\b', r'\bdirectly\b', r'\bstraight\b',
                    r'\bbottom line\b', r'\bbasically\b',
                    r'\bclearly\b', r'\bobviously\b'
                ]
            },
            'supportive': {
                'phrases': [
                    'i\'m here to help', 'we\'re in this together',
                    'you can count on me', 'i believe in you',
                    'you\'re doing great', 'i have confidence in you',
                    'we can work through this', 'i support you'
                ],
                'patterns': [
                    r'\bsupport\b', r'\bhelp\b', r'\btogether\b',
                    r'\bbelieve\b', r'\bconfidence\b'
                ]
            }
        }
        
        self.goal_tone_preferences = {
            'negotiate': ['diplomatic', 'assertive', 'formal'],
            'comfort': ['empathetic', 'supportive', 'casual'],
            'instruct': ['direct', 'assertive', 'formal'],
            'motivate': ['empathetic', 'supportive', 'assertive'],
            'apologize': ['empathetic', 'formal', 'supportive'],
            'request': ['diplomatic', 'formal', 'empathetic']
        }
    
    def analyze(self, text: str, goal: str = None) -> Dict[str, float]:
        """
        Analyze tone of the given text
        
        Args:
            text: Input text to analyze
            goal: Communication goal for context
            
        Returns:
            Dictionary with tone scores (0-100)
        """
        if not text or not text.strip():
            return self._get_default_tone_scores()
        
        text = text.lower().strip()
        scores = {}
        
        # Calculate scores for each tone
        for tone, indicators in self.tone_indicators.items():
            score = self._calculate_tone_score(text, indicators)
            scores[tone] = score
        
        # Adjust scores based on goal context
        if goal and goal in self.goal_tone_preferences:
            scores = self._adjust_for_goal(scores, goal)
        
        return scores
    
    def _calculate_tone_score(self, text: str, indicators: Dict) -> float:
        """Calculate score for a specific tone"""
        words = text.split()
        word_count = len(words)
        
        if word_count == 0:
            return 0.0
        
        phrase_matches = 0
        pattern_matches = 0
        
        # Check for phrase matches
        for phrase in indicators.get('phrases', []):
            if phrase.lower() in text:
                phrase_matches += 1
        
        # Check for pattern matches
        for pattern in indicators.get('patterns', []):
            matches = len(re.findall(pattern, text, re.IGNORECASE))
            pattern_matches += matches
        
        # Calculate weighted score
        phrase_weight = 3.0  # Phrases are more indicative
        pattern_weight = 1.0
        
        total_matches = (phrase_matches * phrase_weight) + (pattern_matches * pattern_weight)
        
        # Normalize score (0-100)
        score = min(total_matches * (100 / word_count) * 10, 100)
        
        return round(score, 1)
    
    def _adjust_for_goal(self, scores: Dict[str, float], goal: str) -> Dict[str, float]:
        """Adjust tone scores based on communication goal"""
        preferred_tones = self.goal_tone_preferences.get(goal, [])
        
        adjusted_scores = scores.copy()
        
        # Boost scores for goal-appropriate tones
        for tone in preferred_tones:
            if tone in adjusted_scores:
                # Boost by 20% but cap at 100
                adjusted_scores[tone] = min(adjusted_scores[tone] * 1.2, 100)
        
        return adjusted_scores
    
    def _get_default_tone_scores(self) -> Dict[str, float]:
        """Return neutral tone scores"""
        return {
            'formal': 50.0,
            'casual': 50.0,
            'assertive': 25.0,
            'diplomatic': 25.0,
            'empathetic': 25.0,
            'direct': 25.0,
            'supportive': 25.0
        }
    
    def get_tone_recommendation(self, scores: Dict[str, float], goal: str) -> List[str]:
        """Get tone recommendations based on goal"""
        recommendations = []
        preferred_tones = self.goal_tone_preferences.get(goal, [])
        
        for tone in preferred_tones:
            if tone in scores and scores[tone] < 30:
                recommendations.append(f"Consider being more {tone} for this {goal} communication")
        
        # Check for tone conflicts
        if goal == 'comfort' and scores.get('assertive', 0) > 70:
            recommendations.append("Your tone might be too assertive for comforting someone")
        
        if goal == 'negotiate' and scores.get('casual', 0) > 70:
            recommendations.append("Consider using a more formal tone for negotiations")
        
        return recommendations
    
    def analyze_tone_consistency(self, text: str) -> Dict[str, any]:
        """Analyze if the tone is consistent throughout the text"""
        sentences = re.split(r'[.!?]+', text)
        sentence_tones = []
        
        for sentence in sentences:
            if sentence.strip():
                tone_scores = self.analyze(sentence.strip())
                dominant_tone = max(tone_scores.keys(), key=lambda k: tone_scores[k])
                sentence_tones.append(dominant_tone)
        
        # Calculate consistency
        if not sentence_tones:
            return {'consistent': True, 'dominant_tone': 'neutral', 'variation': 0}
        
        tone_counts = Counter(sentence_tones)
        most_common_tone = tone_counts.most_common(1)[0][0]
        consistency = tone_counts[most_common_tone] / len(sentence_tones)
        
        return {
            'consistent': consistency >= 0.7,
            'dominant_tone': most_common_tone,
            'variation': len(set(sentence_tones)),
            'tone_distribution': dict(tone_counts)
        }
    
    def get_professional_score(self, scores: Dict[str, float]) -> float:
        """Calculate overall professionalism score"""
        professional_tones = ['formal', 'diplomatic', 'empathetic']
        unprofessional_tones = ['casual']
        
        professional_score = sum(scores.get(tone, 0) for tone in professional_tones)
        unprofessional_score = sum(scores.get(tone, 0) for tone in unprofessional_tones)
        
        # Normalize to 0-100 scale
        total_score = professional_score + unprofessional_score
        if total_score == 0:
            return 50.0  # neutral
        
        return round((professional_score / total_score) * 100, 1)
