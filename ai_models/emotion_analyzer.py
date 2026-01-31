"""
AI-powered emotion analysis using HuggingFace transformers
"""
import re
from typing import Dict
import logging

logger = logging.getLogger(__name__)

class EmotionAnalyzer:
    """
    Analyzes emotional content in text using a pre-trained transformer model,
    with fallback to keyword-based analysis when the model is unavailable.
    """

    def __init__(self):
        # Define keyword lists for fallback analysis
        self.emotion_keywords = {
            'positive': ['happy', 'excited', 'pleased', 'grateful', 'thankful',
                         'appreciate', 'wonderful', 'excellent', 'great', 'fantastic',
                         'love', 'enjoy', 'delighted', 'thrilled', 'optimistic'],
            'negative': ['angry', 'frustrated', 'disappointed', 'upset', 'annoyed',
                         'hate', 'terrible', 'awful', 'horrible', 'disgusting',
                         'worried', 'anxious', 'stressed', 'concerned', 'sad'],
            'assertive': ['must', 'need', 'require', 'demand', 'expect', 'should',
                          'will', 'definitely', 'certainly', 'absolutely', 'immediately'],
            'empathetic': ['understand', 'feel', 'sympathize', 'sorry', 'apologize',
                          'imagine', 'realize', 'acknowledge', 'recognize', 'appreciate'],
            'formal': ['please', 'kindly', 'would', 'could', 'may', 'might',
                       'respectfully', 'sincerely', 'regards', 'cordially'],
            'casual': ['hey', 'hi', 'yeah', 'sure', 'cool', 'awesome', 'thanks', 'lol'],
        }

        try:
            from transformers import pipeline
            # Initialize sentiment analysis pipeline; top_k=None returns all label scores
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-roberta-base",
                top_k=None  # NEW syntax replacing obsolete return_all_scores
            )
            self.use_transformers = True
            logger.info("Successfully loaded transformer model.")
        except Exception as e:
            self.use_transformers = False
            logger.warning(f"Could not load transformer model; using keyword analysis fallback. Error: {e}")

    def analyze(self, text: str) -> Dict[str, float]:
        if not text or not text.strip():
            return self._default_scores()

        text = text.lower().strip()

        if self.use_transformers:
            return self._transformer_analysis(text)
        else:
            return self._keyword_analysis(text)

    def _transformer_analysis(self, text: str) -> Dict[str, float]:
        try:
            # Run sentiment analysis; returns list of dicts with labels and scores
            results = self.sentiment_pipeline(text)

            # Initialize all expected keys with zero
            scores = {
                'positive': 0.0,
                'negative': 0.0,
                'neutral': 0.0,
                'assertive': 0.0,
                'empathetic': 0.0,
                'formal': 0.0,
                'casual': 0.0,
            }

            # Collect sentiment label scores (normalized later)
            for res in results:
                label = res['label'].lower()
                score = res['score'] * 100  # Convert to percentage

                if 'positive' in label:
                    scores['positive'] = score
                elif 'negative' in label:
                    scores['negative'] = score
                elif 'neutral' in label:
                    scores['neutral'] = score

            # Normalize positive + negative + neutral to sum 100 (if sum > 0)
            total_sent = scores['positive'] + scores['negative'] + scores['neutral']
            if total_sent > 0:
                scores['positive'] = (scores['positive'] / total_sent) * 100
                scores['negative'] = (scores['negative'] / total_sent) * 100
                scores['neutral'] = (scores['neutral'] / total_sent) * 100
            else:
                # Fallback balanced values
                scores['positive'] = 50.0
                scores['negative'] = 50.0
                scores['neutral'] = 0.0

            # Add keyword-based supplemental scores (assertive, empathetic, formal, casual)
            keyword_scores = self._keyword_analysis(text)
            for key in ['assertive', 'empathetic', 'formal', 'casual']:
                scores[key] = keyword_scores.get(key, 0.0)

            return scores

        except Exception as e:
            logger.error(f"Transformer analysis failed: {e}")
            return self._keyword_analysis(text)

    def _keyword_analysis(self, text: str) -> Dict[str, float]:
        words = re.findall(r'\b\w+\b', text)

        # Count total words to prevent division by zero
        total_words = max(len(words), 1)

        scores = {}
        word_set = set(words)

        for emotion, keywords in self.emotion_keywords.items():
            # Count how many words match keywords, ignoring duplicates for mild weighting
            count = sum(1 for w in word_set if w in keywords)
            # Scale to max 100, adjust multiplier (changed from 3 to 4 to improve detection)
            scores[emotion] = min(100, (count / total_words) * 100 * 4)

        # Guarantee 'positive' and 'negative' keys exist
        scores.setdefault('positive', 0.0)
        scores.setdefault('negative', 0.0)

        # Normalize positive and negative so their sum is 100 if possible, else balanced
        total_sent = scores['positive'] + scores['negative']
        if total_sent > 0:
            scores['positive'] = (scores['positive'] / total_sent) * 100
            scores['negative'] = (scores['negative'] / total_sent) * 100
        else:
            scores['positive'] = 50.0
            scores['negative'] = 50.0

        # Provide default keys in case missing
        for key in ['assertive', 'empathetic', 'formal', 'casual']:
            scores.setdefault(key, 0.0)

        return scores

    def _default_scores(self) -> Dict[str, float]:
        """
        Return default balanced scores
        """
        return {
            'positive': 50.0,
            'negative': 50.0,
            'neutral': 0.0,
            'assertive': 0.0,
            'empathetic': 0.0,
            'formal': 0.0,
            'casual': 0.0,
        }
