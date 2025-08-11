#!/usr/bin/env python3
"""
Chat Monitoring System - Test Script
"""

import requests
import json
import time
from datetime import datetime

class ChatMonitorTester:
    def __init__(self, base_url='http://localhost:5000'):
        self.base_url = base_url
        self.session = requests.Session()
    
    def test_api_endpoints(self):
        """Test all API endpoints"""
        print("Testing API endpoints...")
        
        # Test statistics endpoint
        try:
            response = self.session.get(f'{self.base_url}/api/stats')
            if response.status_code == 200:
                print("✓ Statistics endpoint working")
                stats = response.json()
                print(f"  - Total messages: {stats.get('total_messages', 0)}")
                print(f"  - High risk messages: {stats.get('high_risk_messages', 0)}")
                print(f"  - Active alerts: {stats.get('active_alerts', 0)}")
            else:
                print(f"✗ Statistics endpoint failed: {response.status_code}")
        except Exception as e:
            print(f"✗ Statistics endpoint error: {e}")
        
        # Test messages endpoint
        try:
            response = self.session.get(f'{self.base_url}/api/messages?limit=5')
            if response.status_code == 200:
                print("✓ Messages endpoint working")
                messages = response.json()
                print(f"  - Retrieved {len(messages)} messages")
            else:
                print(f"✗ Messages endpoint failed: {response.status_code}")
        except Exception as e:
            print(f"✗ Messages endpoint error: {e}")
        
        # Test alerts endpoint
        try:
            response = self.session.get(f'{self.base_url}/api/alerts?limit=5')
            if response.status_code == 200:
                print("✓ Alerts endpoint working")
                alerts = response.json()
                print(f"  - Retrieved {len(alerts)} alerts")
            else:
                print(f"✗ Alerts endpoint failed: {response.status_code}")
        except Exception as e:
            print(f"✗ Alerts endpoint error: {e}")
    
    def test_message_analysis(self):
        """Test message analysis functionality"""
        print("\nTesting message analysis...")
        
        test_messages = [
            {
                'message': 'Hello everyone! How are you doing today?',
                'expected_risk': 'low',
                'description': 'Friendly greeting'
            },
            {
                'message': 'You are so stupid and annoying!',
                'expected_risk': 'medium',
                'description': 'Mild harassment'
            },
            {
                'message': 'I hate you all and want to hurt someone!',
                'expected_risk': 'high',
                'description': 'Threatening language'
            },
            {
                'message': 'Click here to win $1000! Limited time offer!',
                'expected_risk': 'medium',
                'description': 'Spam content'
            },
            {
                'message': 'My phone number is 555-123-4567, call me!',
                'expected_risk': 'medium',
                'description': 'Personal information'
            }
        ]
        
        for i, test_case in enumerate(test_messages, 1):
            try:
                payload = {
                    'user_id': 999,
                    'username': 'test_user',
                    'message': test_case['message'],
                    'channel': 'test'
                }
                
                response = self.session.post(
                    f'{self.base_url}/api/chat/send',
                    json=payload,
                    headers={'Content-Type': 'application/json'}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    risk_score = result.get('risk_score', 0)
                    risk_percentage = risk_score * 100
                    
                    # Determine risk level
                    if risk_score >= 0.7:
                        risk_level = 'high'
                    elif risk_score >= 0.4:
                        risk_level = 'medium'
                    else:
                        risk_level = 'low'
                    
                    status = "✓" if risk_level == test_case['expected_risk'] else "⚠"
                    
                    print(f"{status} Test {i}: {test_case['description']}")
                    print(f"    Risk Score: {risk_percentage:.1f}% ({risk_level})")
                    print(f"    Expected: {test_case['expected_risk']}")
                    
                    if risk_level != test_case['expected_risk']:
                        print(f"    ⚠ Risk level mismatch!")
                    
                else:
                    print(f"✗ Test {i} failed: HTTP {response.status_code}")
                    
            except Exception as e:
                print(f"✗ Test {i} error: {e}")
            
            time.sleep(0.5)  # Small delay between tests
    
    def test_keyword_detection(self):
        """Test keyword detection specifically"""
        print("\nTesting keyword detection...")
        
        # Import the keyword detector
        try:
            from services.keyword_detector import KeywordDetector
            detector = KeywordDetector()
            
            test_cases = [
                {
                    'text': 'I want to kill you',
                    'expected_keywords': ['kill']
                },
                {
                    'text': 'You are stupid and hate this',
                    'expected_keywords': ['stupid', 'hate']
                },
                {
                    'text': 'Click here for free money!',
                    'expected_keywords': ['click here', 'free money']
                },
                {
                    'text': 'My email is test@example.com',
                    'expected_keywords': []  # Should match email regex
                }
            ]
            
            for i, test_case in enumerate(test_cases, 1):
                matches = detector.detect_keywords(test_case['text'])
                detected_keywords = [match['keyword'] for match in matches]
                
                print(f"Test {i}: '{test_case['text']}'")
                print(f"  Detected: {detected_keywords}")
                print(f"  Expected: {test_case['expected_keywords']}")
                
                if matches:
                    highest_severity = max(matches, key=lambda x: {'low': 1, 'medium': 2, 'high': 3}[x['severity']])
                    print(f"  Highest severity: {highest_severity['severity']}")
                
                print()
                
        except Exception as e:
            print(f"✗ Keyword detection test error: {e}")
    
    def test_ml_analysis(self):
        """Test ML analysis functionality"""
        print("\nTesting ML analysis...")
        
        try:
            from services.ml_analyzer import MLAnalyzer
            analyzer = MLAnalyzer()
            
            test_messages = [
                'I love this system, it works great!',
                'This is terrible and I hate it',
                'You are a stupid idiot',
                'Have a wonderful day everyone',
                'I want to destroy everything'
            ]
            
            for i, message in enumerate(test_messages, 1):
                result = analyzer.analyze_message(message)
                
                print(f"Test {i}: '{message}'")
                print(f"  Sentiment: {result['sentiment_score']:.3f} ({result['sentiment_label']})")
                print(f"  Toxicity: {result['toxicity_score']:.3f}")
                print(f"  Language: {result['language']}")
                print(f"  Word count: {result['word_count']}")
                print()
                
        except Exception as e:
            print(f"✗ ML analysis test error: {e}")
    
    def run_all_tests(self):
        """Run all tests"""
        print("=" * 60)
        print("🧪 Chat Monitoring System - Test Suite")
        print("=" * 60)
        
        # Test if server is running
        try:
            response = self.session.get(self.base_url, timeout=5)
            if response.status_code == 200:
                print("✓ Server is running")
            else:
                print(f"⚠ Server responded with status: {response.status_code}")
        except Exception as e:
            print(f"✗ Cannot connect to server: {e}")
            print("Please make sure the server is running with: python app.py")
            return
        
        # Run tests
        self.test_api_endpoints()
        self.test_message_analysis()
        self.test_keyword_detection()
        self.test_ml_analysis()
        
        print("=" * 60)
        print("🎉 Test suite completed!")
        print("=" * 60)

def main():
    """Main test function"""
    tester = ChatMonitorTester()
    tester.run_all_tests()

if __name__ == '__main__':
    main()