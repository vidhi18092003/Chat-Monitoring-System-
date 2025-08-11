import re
import json
import logging
from datetime import datetime
from typing import List, Dict, Any

class KeywordDetector:
    """Keyword detection service for chat monitoring"""
    
    def __init__(self, config_path='config/keywords.json'):
        self.logger = logging.getLogger(__name__)
        self.config_path = config_path
        self.keyword_rules = []
        self.compiled_patterns = {}
        
        # Load keyword rules
        self._load_keyword_rules()
    
    def _load_keyword_rules(self):
        """Load keyword rules from configuration"""
        try:
            # Default keyword rules if config file doesn't exist
            default_rules = {
                "high_risk": {
                    "violence": [
                        "kill", "murder", "die", "death", "hurt", "harm", "attack", "fight",
                        "punch", "kick", "stab", "shoot", "gun", "weapon", "bomb", "explosive"
                    ],
                    "harassment": [
                        "hate", "stupid", "idiot", "moron", "loser", "worthless", "pathetic",
                        "ugly", "fat", "disgusting", "freak", "weirdo"
                    ],
                    "threats": [
                        "threat", "threaten", "warning", "revenge", "payback", "get you",
                        "find you", "hunt you", "destroy", "ruin"
                    ],
                    "discrimination": [
                        "racist", "racism", "sexist", "homophobic", "transphobic",
                        "bigot", "nazi", "fascist"
                    ]
                },
                "medium_risk": {
                    "profanity": [
                        "damn", "hell", "crap", "suck", "sucks", "wtf", "omg",
                        "shut up", "piss off", "screw you"
                    ],
                    "spam_indicators": [
                        "click here", "buy now", "limited time", "act now", "free money",
                        "make money", "work from home", "get rich", "lottery", "winner"
                    ],
                    "personal_info": [
                        "phone number", "address", "social security", "credit card",
                        "password", "login", "account", "bank"
                    ]
                },
                "low_risk": {
                    "mild_negative": [
                        "annoying", "boring", "lame", "dumb", "silly", "weird",
                        "strange", "odd", "bad", "terrible"
                    ],
                    "attention_seeking": [
                        "look at me", "notice me", "pay attention", "ignore",
                        "lonely", "sad", "depressed", "help me"
                    ]
                },
                "regex_patterns": {
                    "high_risk": [
                        {
                            "pattern": r"\b(?:kill|murder|die)\s+(?:yourself|urself|u)\b",
                            "description": "Self-harm encouragement",
                            "category": "violence"
                        },
                        {
                            "pattern": r"\b(?:i|we|they)\s+(?:will|gonna|going to)\s+(?:kill|hurt|harm|destroy)\s+(?:you|u|him|her|them)\b",
                            "description": "Direct threat",
                            "category": "threats"
                        }
                    ],
                    "medium_risk": [
                        {
                            "pattern": r"\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b",
                            "description": "Phone number",
                            "category": "personal_info"
                        },
                        {
                            "pattern": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
                            "description": "Email address",
                            "category": "personal_info"
                        }
                    ],
                    "low_risk": [
                        {
                            "pattern": r"\b(?:http|https)://[^\s]+\b",
                            "description": "URL",
                            "category": "links"
                        }
                    ]
                }
            }
            
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.keyword_rules = json.load(f)
                self.logger.info(f"Loaded keyword rules from {self.config_path}")
            except FileNotFoundError:
                self.keyword_rules = default_rules
                self._save_keyword_rules()
                self.logger.info("Created default keyword rules")
            
            # Compile regex patterns
            self._compile_patterns()
            
        except Exception as e:
            self.logger.error(f"Error loading keyword rules: {str(e)}")
            self.keyword_rules = {}
    
    def _save_keyword_rules(self):
        """Save keyword rules to configuration file"""
        try:
            import os
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.keyword_rules, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Saved keyword rules to {self.config_path}")
            
        except Exception as e:
            self.logger.error(f"Error saving keyword rules: {str(e)}")
    
    def _compile_patterns(self):
        """Compile regex patterns for better performance"""
        try:
            self.compiled_patterns = {}
            
            if 'regex_patterns' in self.keyword_rules:
                for severity, patterns in self.keyword_rules['regex_patterns'].items():
                    self.compiled_patterns[severity] = []
                    
                    for pattern_info in patterns:
                        try:
                            compiled_pattern = re.compile(
                                pattern_info['pattern'], 
                                re.IGNORECASE | re.MULTILINE
                            )
                            self.compiled_patterns[severity].append({
                                'pattern': compiled_pattern,
                                'description': pattern_info['description'],
                                'category': pattern_info['category'],
                                'original_pattern': pattern_info['pattern']
                            })
                        except re.error as e:
                            self.logger.error(f"Invalid regex pattern: {pattern_info['pattern']} - {str(e)}")
            
            self.logger.info(f"Compiled {sum(len(patterns) for patterns in self.compiled_patterns.values())} regex patterns")
            
        except Exception as e:
            self.logger.error(f"Error compiling patterns: {str(e)}")
    
    def detect_keywords(self, text: str) -> List[Dict[str, Any]]:
        """Detect keywords and patterns in text"""
        matches = []
        
        try:
            text_lower = text.lower()
            
            # Check simple keyword matches
            for severity in ['high_risk', 'medium_risk', 'low_risk']:
                if severity in self.keyword_rules:
                    for category, keywords in self.keyword_rules[severity].items():
                        if isinstance(keywords, list):
                            for keyword in keywords:
                                if keyword.lower() in text_lower:
                                    matches.append({
                                        'keyword': keyword,
                                        'category': category,
                                        'severity': severity.replace('_risk', ''),
                                        'type': 'keyword',
                                        'position': text_lower.find(keyword.lower()),
                                        'context': self._get_context(text, keyword),
                                        'matched_text': keyword
                                    })
            
            # Check regex patterns
            for severity, patterns in self.compiled_patterns.items():
                for pattern_info in patterns:
                    pattern_matches = pattern_info['pattern'].finditer(text)
                    
                    for match in pattern_matches:
                        matches.append({
                            'keyword': pattern_info['original_pattern'],
                            'category': pattern_info['category'],
                            'severity': severity.replace('_risk', ''),
                            'type': 'regex',
                            'position': match.start(),
                            'context': self._get_context(text, match.group()),
                            'matched_text': match.group(),
                            'description': pattern_info['description']
                        })
            
            # Remove duplicates and sort by severity
            matches = self._deduplicate_matches(matches)
            matches = sorted(matches, key=lambda x: self._get_severity_weight(x['severity']), reverse=True)
            
            if matches:
                self.logger.debug(f"Detected {len(matches)} keyword matches in message")
            
            return matches
            
        except Exception as e:
            self.logger.error(f"Error detecting keywords: {str(e)}")
            return []
    
    def _get_context(self, text: str, matched_text: str, context_length: int = 50) -> str:
        """Get context around matched text"""
        try:
            start_pos = text.lower().find(matched_text.lower())
            if start_pos == -1:
                return text[:context_length]
            
            context_start = max(0, start_pos - context_length // 2)
            context_end = min(len(text), start_pos + len(matched_text) + context_length // 2)
            
            context = text[context_start:context_end]
            
            # Add ellipsis if truncated
            if context_start > 0:
                context = "..." + context
            if context_end < len(text):
                context = context + "..."
            
            return context
            
        except Exception as e:
            self.logger.error(f"Error getting context: {str(e)}")
            return text[:context_length]
    
    def _deduplicate_matches(self, matches: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate matches"""
        seen = set()
        unique_matches = []
        
        for match in matches:
            # Create a unique key based on position and matched text
            key = (match['position'], match['matched_text'].lower())
            
            if key not in seen:
                seen.add(key)
                unique_matches.append(match)
        
        return unique_matches
    
    def _get_severity_weight(self, severity: str) -> int:
        """Get numeric weight for severity"""
        weights = {
            'high': 3,
            'medium': 2,
            'low': 1
        }
        return weights.get(severity, 0)
    
    def add_keyword_rule(self, keyword: str, category: str, severity: str, is_regex: bool = False) -> bool:
        """Add a new keyword rule"""
        try:
            severity_key = f"{severity}_risk"
            
            if is_regex:
                # Add to regex patterns
                if 'regex_patterns' not in self.keyword_rules:
                    self.keyword_rules['regex_patterns'] = {}
                
                if severity_key not in self.keyword_rules['regex_patterns']:
                    self.keyword_rules['regex_patterns'][severity_key] = []
                
                # Test if regex is valid
                try:
                    re.compile(keyword, re.IGNORECASE)
                except re.error as e:
                    self.logger.error(f"Invalid regex pattern: {keyword} - {str(e)}")
                    return False
                
                self.keyword_rules['regex_patterns'][severity_key].append({
                    'pattern': keyword,
                    'description': f"Custom {category} pattern",
                    'category': category
                })
            else:
                # Add to simple keywords
                if severity_key not in self.keyword_rules:
                    self.keyword_rules[severity_key] = {}
                
                if category not in self.keyword_rules[severity_key]:
                    self.keyword_rules[severity_key][category] = []
                
                if keyword not in self.keyword_rules[severity_key][category]:
                    self.keyword_rules[severity_key][category].append(keyword)
            
            # Save updated rules
            self._save_keyword_rules()
            
            # Recompile patterns
            self._compile_patterns()
            
            self.logger.info(f"Added keyword rule: {keyword} ({category}, {severity})")
            return True
            
        except Exception as e:
            self.logger.error(f"Error adding keyword rule: {str(e)}")
            return False
    
    def remove_keyword_rule(self, keyword: str, category: str, severity: str, is_regex: bool = False) -> bool:
        """Remove a keyword rule"""
        try:
            severity_key = f"{severity}_risk"
            
            if is_regex:
                if ('regex_patterns' in self.keyword_rules and 
                    severity_key in self.keyword_rules['regex_patterns']):
                    
                    patterns = self.keyword_rules['regex_patterns'][severity_key]
                    self.keyword_rules['regex_patterns'][severity_key] = [
                        p for p in patterns 
                        if not (p['pattern'] == keyword and p['category'] == category)
                    ]
            else:
                if (severity_key in self.keyword_rules and 
                    category in self.keyword_rules[severity_key] and
                    keyword in self.keyword_rules[severity_key][category]):
                    
                    self.keyword_rules[severity_key][category].remove(keyword)
            
            # Save updated rules
            self._save_keyword_rules()
            
            # Recompile patterns
            self._compile_patterns()
            
            self.logger.info(f"Removed keyword rule: {keyword} ({category}, {severity})")
            return True
            
        except Exception as e:
            self.logger.error(f"Error removing keyword rule: {str(e)}")
            return False
    
    def get_keyword_stats(self) -> Dict[str, Any]:
        """Get statistics about keyword rules"""
        try:
            stats = {
                'total_keywords': 0,
                'total_regex_patterns': 0,
                'by_severity': {
                    'high': 0,
                    'medium': 0,
                    'low': 0
                },
                'by_category': {}
            }
            
            # Count simple keywords
            for severity in ['high_risk', 'medium_risk', 'low_risk']:
                if severity in self.keyword_rules:
                    severity_name = severity.replace('_risk', '')
                    
                    for category, keywords in self.keyword_rules[severity].items():
                        if isinstance(keywords, list):
                            count = len(keywords)
                            stats['total_keywords'] += count
                            stats['by_severity'][severity_name] += count
                            
                            if category not in stats['by_category']:
                                stats['by_category'][category] = 0
                            stats['by_category'][category] += count
            
            # Count regex patterns
            if 'regex_patterns' in self.keyword_rules:
                for severity, patterns in self.keyword_rules['regex_patterns'].items():
                    count = len(patterns)
                    stats['total_regex_patterns'] += count
                    
                    severity_name = severity.replace('_risk', '')
                    if severity_name in stats['by_severity']:
                        stats['by_severity'][severity_name] += count
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Error getting keyword stats: {str(e)}")
            return {}
    
    def test_keyword_detection(self, test_text: str) -> Dict[str, Any]:
        """Test keyword detection on sample text"""
        try:
            matches = self.detect_keywords(test_text)
            
            return {
                'text': test_text,
                'matches_found': len(matches),
                'matches': matches,
                'highest_severity': matches[0]['severity'] if matches else 'none',
                'categories_detected': list(set(match['category'] for match in matches))
            }
            
        except Exception as e:
            self.logger.error(f"Error testing keyword detection: {str(e)}")
            return {
                'text': test_text,
                'matches_found': 0,
                'matches': [],
                'highest_severity': 'none',
                'categories_detected': [],
                'error': str(e)
            }