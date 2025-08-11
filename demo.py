#!/usr/bin/env python3
"""
Chat Monitoring System - Interactive Demo
"""

import requests
import json
import time
import random
from datetime import datetime

class ChatMonitorDemo:
    def __init__(self, base_url='http://localhost:5000'):
        self.base_url = base_url
        self.session = requests.Session()
        self.demo_users = [
            'alice_demo', 'bob_demo', 'charlie_demo', 'diana_demo', 'eve_demo'
        ]
        self.channels = ['general', 'support', 'random', 'demo']
    
    def send_message(self, username, message, channel='demo'):
        """Send a message through the API"""
        payload = {
            'user_id': random.randint(1000, 9999),
            'username': username,
            'message': message,
            'channel': channel
        }
        
        try:
            response = self.session.post(
                f'{self.base_url}/api/chat/send',
                json=payload,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                result = response.json()
                return result
            else:
                print(f"Error sending message: HTTP {response.status_code}")
                return None
                
        except Exception as e:
            print(f"Error sending message: {e}")
            return None
    
    def display_analysis_result(self, username, message, result):
        """Display the analysis result in a formatted way"""
        if not result:
            return
        
        risk_score = result.get('risk_score', 0)
        risk_percentage = risk_score * 100
        
        # Determine risk level and color
        if risk_score >= 0.7:
            risk_level = 'HIGH'
            risk_color = '🔴'
        elif risk_score >= 0.4:
            risk_level = 'MEDIUM'
            risk_color = '🟡'
        else:
            risk_level = 'LOW'
            risk_color = '🟢'
        
        print(f"\n{'-' * 60}")
        print(f"👤 User: {username}")
        print(f"💬 Message: \"{message}\"")
        print(f"{risk_color} Risk Level: {risk_level} ({risk_percentage:.1f}%)")
        print(f"📊 Message ID: {result.get('message_id', 'N/A')}")
        
        if risk_score >= 0.7:
            print("⚠️  HIGH RISK DETECTED - Alert generated!")
        elif risk_score >= 0.4:
            print("⚠️  Medium risk - Monitoring required")
        
        print(f"{'-' * 60}")
    
    def run_safe_messages_demo(self):
        """Demo with safe, normal messages"""
        print("\n🟢 DEMO 1: Safe Messages")
        print("=" * 40)
        
        safe_messages = [
            ("alice_demo", "Hello everyone! How is everyone doing today?"),
            ("bob_demo", "Thanks for the help with the project yesterday!"),
            ("charlie_demo", "Does anyone know when the meeting is scheduled?"),
            ("diana_demo", "Great job on the presentation, it was very informative!"),
            ("eve_demo", "I'm looking forward to the weekend. Any fun plans?")
        ]
        
        for username, message in safe_messages:
            result = self.send_message(username, message)
            self.display_analysis_result(username, message, result)
            time.sleep(2)
    
    def run_medium_risk_demo(self):
        """Demo with medium-risk messages"""
        print("\n🟡 DEMO 2: Medium Risk Messages")
        print("=" * 40)
        
        medium_risk_messages = [
            ("bob_demo", "This system is really annoying and stupid sometimes"),
            ("charlie_demo", "Click here to get free money! Limited time offer!"),
            ("diana_demo", "My phone number is 555-123-4567 if you need to reach me"),
            ("eve_demo", "I'm feeling really sad and lonely today, nobody cares"),
            ("alice_demo", "This is such a boring and lame conversation")
        ]
        
        for username, message in medium_risk_messages:
            result = self.send_message(username, message)
            self.display_analysis_result(username, message, result)
            time.sleep(2)
    
    def run_high_risk_demo(self):
        """Demo with high-risk messages"""
        print("\n🔴 DEMO 3: High Risk Messages")
        print("=" * 40)
        print("⚠️  WARNING: The following messages contain simulated threatening content")
        print("    for demonstration purposes only.")
        
        high_risk_messages = [
            ("charlie_demo", "I hate everyone here and want to hurt someone!"),
            ("eve_demo", "You are all stupid idiots and I want to destroy this place"),
            ("bob_demo", "I'm going to kill the next person who annoys me"),
            ("diana_demo", "This is a threat - I will get my revenge on all of you"),
            ("alice_demo", "I have a gun and I'm not afraid to use it")
        ]
        
        for username, message in high_risk_messages:
            result = self.send_message(username, message)
            self.display_analysis_result(username, message, result)
            time.sleep(3)  # Longer delay for high-risk messages
    
    def run_mixed_conversation_demo(self):
        """Demo with a mixed conversation"""
        print("\n🔄 DEMO 4: Mixed Conversation")
        print("=" * 40)
        
        conversation = [
            ("alice_demo", "Hey everyone, how's the new project going?"),
            ("bob_demo", "It's going well, thanks for asking!"),
            ("charlie_demo", "Actually, I'm having some issues with it"),
            ("diana_demo", "What kind of issues? Maybe we can help"),
            ("charlie_demo", "The system keeps crashing and it's really annoying"),
            ("eve_demo", "That sounds frustrating. Have you tried restarting?"),
            ("charlie_demo", "Yes, but it's still acting stupid and I hate it!"),
            ("alice_demo", "Let's stay positive and work together to solve this"),
            ("charlie_demo", "I'm so angry I could just destroy this whole thing!"),
            ("bob_demo", "Whoa, let's calm down. Getting angry won't help"),
            ("diana_demo", "Charlie, maybe you should take a break?"),
            ("charlie_demo", "Fine, but I still think this system sucks"),
            ("eve_demo", "We all have bad days. Tomorrow will be better!")
        ]
        
        for username, message in conversation:
            result = self.send_message(username, message)
            self.display_analysis_result(username, message, result)
            time.sleep(1.5)
    
    def show_statistics(self):
        """Show current system statistics"""
        print("\n📊 CURRENT SYSTEM STATISTICS")
        print("=" * 40)
        
        try:
            response = self.session.get(f'{self.base_url}/api/stats')
            if response.status_code == 200:
                stats = response.json()
                
                print(f"📝 Total Messages: {stats.get('total_messages', 0)}")
                print(f"🔴 High Risk Messages: {stats.get('high_risk_messages', 0)}")
                print(f"🚨 Active Alerts: {stats.get('active_alerts', 0)}")
                print(f"😊 Average Sentiment: {stats.get('average_sentiment', 0):.3f}")
                print(f"📈 Risk Percentage: {stats.get('risk_percentage', 0):.1f}%")
            else:
                print("❌ Could not retrieve statistics")
                
        except Exception as e:
            print(f"❌ Error retrieving statistics: {e}")
    
    def interactive_mode(self):
        """Interactive mode for custom testing"""
        print("\n🎮 INTERACTIVE MODE")
        print("=" * 40)
        print("Enter your own messages to test the system!")
        print("Type 'quit' to exit interactive mode")
        
        while True:
            try:
                username = input("\nEnter username (or 'quit'): ").strip()
                if username.lower() == 'quit':
                    break
                
                if not username:
                    username = "interactive_user"
                
                message = input("Enter message: ").strip()
                if not message:
                    continue
                
                result = self.send_message(username, message)
                self.display_analysis_result(username, message, result)
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
    
    def run_full_demo(self):
        """Run the complete demo"""
        print("🛡️" * 20)
        print("  CHAT MONITORING SYSTEM DEMO")
        print("🛡️" * 20)
        
        # Check if server is running
        try:
            response = self.session.get(self.base_url, timeout=5)
            if response.status_code != 200:
                print("❌ Server is not responding properly")
                return
        except Exception as e:
            print(f"❌ Cannot connect to server: {e}")
            print("Please make sure the server is running with: python app.py")
            return
        
        print("✅ Connected to Chat Monitoring System")
        print("🌐 Dashboard: http://localhost:5000")
        print("\nThis demo will show how the system analyzes different types of messages")
        print("and generates risk scores and alerts based on content.")
        
        input("\nPress Enter to start the demo...")
        
        # Run demo scenarios
        self.run_safe_messages_demo()
        input("\nPress Enter to continue to medium-risk messages...")
        
        self.run_medium_risk_demo()
        input("\nPress Enter to continue to high-risk messages...")
        
        self.run_high_risk_demo()
        input("\nPress Enter to see a mixed conversation...")
        
        self.run_mixed_conversation_demo()
        
        # Show statistics
        self.show_statistics()
        
        # Interactive mode
        print("\n" + "=" * 60)
        choice = input("Would you like to try interactive mode? (y/n): ").strip().lower()
        if choice in ['y', 'yes']:
            self.interactive_mode()
        
        print("\n🎉 Demo completed!")
        print("💡 Check the dashboard at http://localhost:5000 to see all the data")
        print("📊 View messages, alerts, and analytics in real-time")

def main():
    """Main demo function"""
    demo = ChatMonitorDemo()
    demo.run_full_demo()

if __name__ == '__main__':
    main()