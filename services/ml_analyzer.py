import re
import logging
import numpy as np
from textblob import TextBlob
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import pickle
import os
from datetime import datetime
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

class MLAnalyzer:
    """Machine Learning analyzer for chat messages"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.vectorizer = None
        self.toxicity_model = None
        self.sentiment_analyzer = None
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        # Initialize models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize ML models"""
        try:
            # Load pre-trained models if they exist
            self._load_models()
            
            # If models don't exist, create and train them
            if not self.toxicity_model or not self.vectorizer:
                self._create_default_models()
                
        except Exception as e:
            self.logger.error(f"Error initializing ML models: {str(e)}")
            self._create_default_models()
    
    def _load_models(self):
        """Load pre-trained models from disk"""
        model_dir = 'models/trained_models'
        
        if os.path.exists(f'{model_dir}/toxicity_model.pkl'):
            with open(f'{model_dir}/toxicity_model.pkl', 'rb') as f:
                self.toxicity_model = pickle.load(f)
            self.logger.info("Loaded toxicity model")
        
        if os.path.exists(f'{model_dir}/vectorizer.pkl'):
            with open(f'{model_dir}/vectorizer.pkl', 'rb') as f:
                self.vectorizer = pickle.load(f)
            self.logger.info("Loaded vectorizer")
    
    def _create_default_models(self):
        """Create and train default models with sample data"""
        self.logger.info("Creating default ML models...")
        
        # Sample training data for toxicity detection
        # In production, you'd use a larger, more diverse dataset
        toxic_samples = [
            ("You're an idiot", 1),
            ("I hate you", 1),
            ("Go kill yourself", 1),
            ("You're stupid", 1),
            ("Shut up moron", 1),
            ("I'll hurt you", 1),
            ("You suck", 1),
            ("Die in a fire", 1),
            ("You're worthless", 1),
            ("I want to punch you", 1),
            ("Hello there", 0),
            ("How are you doing?", 0),
            ("Nice weather today", 0),
            ("Thanks for your help", 0),
            ("Good morning everyone", 0),
            ("Have a great day", 0),
            ("See you later", 0),
            ("That's interesting", 0),
            ("I agree with you", 0),
            ("Let's work together", 0),
            ("Great job on that project", 0),
            ("I appreciate your effort", 0),
            ("Could you help me with this?", 0),
            ("That makes sense", 0),
            ("I understand your point", 0)
        ]
        
        # Prepare training data
        texts = [sample[0] for sample in toxic_samples]
        labels = [sample[1] for sample in toxic_samples]
        
        # Create and train vectorizer
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2),
            lowercase=True
        )
        
        X = self.vectorizer.fit_transform(texts)
        
        # Train toxicity model
        self.toxicity_model = LogisticRegression(random_state=42)
        self.toxicity_model.fit(X, labels)
        
        # Save models
        self._save_models()
        
        self.logger.info("Default ML models created and trained")
    
    def _save_models(self):
        """Save trained models to disk"""
        model_dir = 'models/trained_models'
        os.makedirs(model_dir, exist_ok=True)
        
        if self.toxicity_model:
            with open(f'{model_dir}/toxicity_model.pkl', 'wb') as f:
                pickle.dump(self.toxicity_model, f)
        
        if self.vectorizer:
            with open(f'{model_dir}/vectorizer.pkl', 'wb') as f:
                pickle.dump(self.vectorizer, f)
        
        self.logger.info("Models saved to disk")
    
    def preprocess_text(self, text):
        """Preprocess text for analysis"""
        try:
            # Convert to lowercase
            text = text.lower()
            
            # Remove special characters but keep spaces
            text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
            
            # Tokenize
            tokens = word_tokenize(text)
            
            # Remove stopwords and lemmatize
            tokens = [
                self.lemmatizer.lemmatize(token) 
                for token in tokens 
                if token not in self.stop_words and len(token) > 2
            ]
            
            return ' '.join(tokens)
            
        except Exception as e:
            self.logger.error(f"Error preprocessing text: {str(e)}")
            return text.lower()
    
    def analyze_sentiment(self, text):
        """Analyze sentiment using TextBlob"""
        try:
            blob = TextBlob(text)
            
            # Get polarity (-1 to 1) and subjectivity (0 to 1)
            polarity = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
            
            return {
                'polarity': polarity,
                'subjectivity': subjectivity,
                'sentiment_label': self._get_sentiment_label(polarity)
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing sentiment: {str(e)}")
            return {
                'polarity': 0.0,
                'subjectivity': 0.0,
                'sentiment_label': 'neutral'
            }
    
    def _get_sentiment_label(self, polarity):
        """Convert polarity score to label"""
        if polarity > 0.1:
            return 'positive'
        elif polarity < -0.1:
            return 'negative'
        else:
            return 'neutral'
    
    def detect_toxicity(self, text):
        """Detect toxicity in text"""
        try:
            if not self.toxicity_model or not self.vectorizer:
                return 0.0
            
            # Preprocess text
            processed_text = self.preprocess_text(text)
            
            # Vectorize
            X = self.vectorizer.transform([processed_text])
            
            # Predict probability of toxicity
            toxicity_prob = self.toxicity_model.predict_proba(X)[0][1]
            
            return float(toxicity_prob)
            
        except Exception as e:
            self.logger.error(f"Error detecting toxicity: {str(e)}")
            return 0.0
    
    def detect_spam_indicators(self, text):
        """Detect spam indicators in text"""
        spam_score = 0.0
        indicators = []
        
        try:
            # Check for excessive capitalization
            if len(text) > 10:
                caps_ratio = sum(1 for c in text if c.isupper()) / len(text)
                if caps_ratio > 0.7:
                    spam_score += 0.3
                    indicators.append('excessive_caps')
            
            # Check for repeated characters
            if re.search(r'(.)\1{4,}', text):
                spam_score += 0.2
                indicators.append('repeated_chars')
            
            # Check for excessive punctuation
            punct_count = len(re.findall(r'[!?]{3,}', text))
            if punct_count > 0:
                spam_score += 0.2
                indicators.append('excessive_punctuation')
            
            # Check for URLs
            url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
            if re.search(url_pattern, text):
                spam_score += 0.1
                indicators.append('contains_url')
            
            # Check for phone numbers
            phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
            if re.search(phone_pattern, text):
                spam_score += 0.1
                indicators.append('contains_phone')
            
            # Check for email addresses
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            if re.search(email_pattern, text):
                spam_score += 0.1
                indicators.append('contains_email')
            
            return {
                'spam_score': min(spam_score, 1.0),
                'indicators': indicators
            }
            
        except Exception as e:
            self.logger.error(f"Error detecting spam indicators: {str(e)}")
            return {
                'spam_score': 0.0,
                'indicators': []
            }
    
    def detect_language(self, text):
        """Detect language of text (basic implementation)"""
        try:
            # Simple language detection based on common words
            # In production, you'd use a proper language detection library
            
            english_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must'}
            
            words = text.lower().split()
            english_count = sum(1 for word in words if word in english_words)
            
            if len(words) > 0:
                english_ratio = english_count / len(words)
                if english_ratio > 0.3:
                    return 'en'
            
            return 'unknown'
            
        except Exception as e:
            self.logger.error(f"Error detecting language: {str(e)}")
            return 'unknown'
    
    def analyze_message(self, text):
        """Comprehensive message analysis"""
        try:
            # Sentiment analysis
            sentiment_result = self.analyze_sentiment(text)
            
            # Toxicity detection
            toxicity_score = self.detect_toxicity(text)
            
            # Spam detection
            spam_result = self.detect_spam_indicators(text)
            
            # Language detection
            language = self.detect_language(text)
            
            # Message characteristics
            word_count = len(text.split())
            char_count = len(text)
            
            # Compile results
            analysis_result = {
                'sentiment_score': sentiment_result['polarity'],
                'sentiment_label': sentiment_result['sentiment_label'],
                'subjectivity': sentiment_result['subjectivity'],
                'toxicity_score': toxicity_score,
                'spam_score': spam_result['spam_score'],
                'spam_indicators': spam_result['indicators'],
                'language': language,
                'word_count': word_count,
                'char_count': char_count,
                'analysis_timestamp': datetime.utcnow().isoformat()
            }
            
            self.logger.debug(f"Message analysis completed: {analysis_result}")
            
            return analysis_result
            
        except Exception as e:
            self.logger.error(f"Error analyzing message: {str(e)}")
            return {
                'sentiment_score': 0.0,
                'sentiment_label': 'neutral',
                'subjectivity': 0.0,
                'toxicity_score': 0.0,
                'spam_score': 0.0,
                'spam_indicators': [],
                'language': 'unknown',
                'word_count': 0,
                'char_count': 0,
                'analysis_timestamp': datetime.utcnow().isoformat()
            }
    
    def retrain_toxicity_model(self, training_data):
        """Retrain the toxicity model with new data"""
        try:
            texts = [item['text'] for item in training_data]
            labels = [item['label'] for item in training_data]
            
            # Preprocess texts
            processed_texts = [self.preprocess_text(text) for text in texts]
            
            # Vectorize
            X = self.vectorizer.fit_transform(processed_texts)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, labels, test_size=0.2, random_state=42
            )
            
            # Train model
            self.toxicity_model = LogisticRegression(random_state=42)
            self.toxicity_model.fit(X_train, y_train)
            
            # Evaluate
            y_pred = self.toxicity_model.predict(X_test)
            report = classification_report(y_test, y_pred, output_dict=True)
            
            # Save updated model
            self._save_models()
            
            self.logger.info(f"Toxicity model retrained. Accuracy: {report['accuracy']:.3f}")
            
            return {
                'success': True,
                'accuracy': report['accuracy'],
                'precision': report['weighted avg']['precision'],
                'recall': report['weighted avg']['recall'],
                'f1_score': report['weighted avg']['f1-score']
            }
            
        except Exception as e:
            self.logger.error(f"Error retraining model: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_model_info(self):
        """Get information about loaded models"""
        return {
            'toxicity_model_loaded': self.toxicity_model is not None,
            'vectorizer_loaded': self.vectorizer is not None,
            'model_type': type(self.toxicity_model).__name__ if self.toxicity_model else None,
            'vectorizer_features': self.vectorizer.get_feature_names_out().shape[0] if self.vectorizer else 0
        }