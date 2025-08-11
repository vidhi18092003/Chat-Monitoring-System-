import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from typing import Dict, List, Any
import json
import threading
import queue
import time

class AlertManager:
    """Alert management service for chat monitoring system"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.alert_queue = queue.Queue()
        self.email_config = {}
        self.alert_rules = {}
        self.notification_channels = []
        
        # Start alert processing thread
        self.processing_thread = threading.Thread(target=self._process_alerts, daemon=True)
        self.processing_thread.start()
        
        # Load configuration
        self._load_config()
    
    def _load_config(self):
        """Load alert configuration"""
        try:
            # Default alert rules
            self.alert_rules = {
                'high_risk_message': {
                    'enabled': True,
                    'threshold': 0.8,
                    'cooldown_minutes': 5,
                    'escalation_minutes': 30,
                    'notification_channels': ['email', 'websocket']
                },
                'spam_detection': {
                    'enabled': True,
                    'threshold': 0.7,
                    'cooldown_minutes': 10,
                    'escalation_minutes': 60,
                    'notification_channels': ['websocket']
                },
                'user_behavior_anomaly': {
                    'enabled': True,
                    'threshold': 0.6,
                    'cooldown_minutes': 15,
                    'escalation_minutes': 120,
                    'notification_channels': ['email', 'websocket']
                },
                'keyword_match': {
                    'enabled': True,
                    'high_severity_threshold': 3,
                    'medium_severity_threshold': 5,
                    'cooldown_minutes': 2,
                    'notification_channels': ['websocket']
                }
            }
            
            # Email configuration (from environment or config)
            self.email_config = {
                'enabled': False,  # Set to True when properly configured
                'smtp_server': 'smtp.gmail.com',
                'smtp_port': 587,
                'username': '',
                'password': '',
                'from_email': '',
                'to_emails': []
            }
            
            self.logger.info("Alert configuration loaded")
            
        except Exception as e:
            self.logger.error(f"Error loading alert configuration: {str(e)}")
    
    def _process_alerts(self):
        """Process alerts from the queue"""
        while True:
            try:
                # Get alert from queue (blocks until available)
                alert_data = self.alert_queue.get(timeout=1)
                
                if alert_data:
                    self._handle_alert(alert_data)
                
                self.alert_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"Error processing alert: {str(e)}")
    
    def _handle_alert(self, alert_data: Dict[str, Any]):
        """Handle individual alert"""
        try:
            alert_type = alert_data.get('type')
            severity = alert_data.get('severity', 'medium')
            
            # Check if alert type is enabled
            if alert_type not in self.alert_rules or not self.alert_rules[alert_type].get('enabled', True):
                return
            
            # Check cooldown period
            if self._is_in_cooldown(alert_type, alert_data):
                self.logger.debug(f"Alert {alert_type} is in cooldown period")
                return
            
            # Send notifications
            self._send_notifications(alert_data)
            
            # Log alert
            self._log_alert(alert_data)
            
            # Update cooldown tracking
            self._update_cooldown(alert_type, alert_data)
            
        except Exception as e:
            self.logger.error(f"Error handling alert: {str(e)}")
    
    def _is_in_cooldown(self, alert_type: str, alert_data: Dict[str, Any]) -> bool:
        """Check if alert type is in cooldown period"""
        try:
            # This would typically check a cache or database
            # For now, we'll implement a simple in-memory cooldown
            cooldown_key = f"{alert_type}_{alert_data.get('user_id', 'system')}"
            
            # In a real implementation, you'd store this in Redis or database
            # For demo purposes, we'll skip cooldown checking
            return False
            
        except Exception as e:
            self.logger.error(f"Error checking cooldown: {str(e)}")
            return False
    
    def _update_cooldown(self, alert_type: str, alert_data: Dict[str, Any]):
        """Update cooldown tracking"""
        try:
            # In a real implementation, you'd update cooldown in cache/database
            pass
            
        except Exception as e:
            self.logger.error(f"Error updating cooldown: {str(e)}")
    
    def _send_notifications(self, alert_data: Dict[str, Any]):
        """Send notifications through configured channels"""
        try:
            alert_type = alert_data.get('type')
            channels = self.alert_rules.get(alert_type, {}).get('notification_channels', ['websocket'])
            
            for channel in channels:
                if channel == 'email':
                    self._send_email_notification(alert_data)
                elif channel == 'websocket':
                    self._send_websocket_notification(alert_data)
                elif channel == 'slack':
                    self._send_slack_notification(alert_data)
                elif channel == 'webhook':
                    self._send_webhook_notification(alert_data)
            
        except Exception as e:
            self.logger.error(f"Error sending notifications: {str(e)}")
    
    def _send_email_notification(self, alert_data: Dict[str, Any]):
        """Send email notification"""
        try:
            if not self.email_config.get('enabled', False):
                self.logger.debug("Email notifications disabled")
                return
            
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = self.email_config['from_email']
            msg['To'] = ', '.join(self.email_config['to_emails'])
            msg['Subject'] = f"Chat Monitor Alert: {alert_data.get('type', 'Unknown')}"
            
            # Create email body
            body = self._create_email_body(alert_data)
            msg.attach(MIMEText(body, 'html'))
            
            # Send email
            with smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port']) as server:
                server.starttls()
                server.login(self.email_config['username'], self.email_config['password'])
                server.send_message(msg)
            
            self.logger.info(f"Email alert sent for {alert_data.get('type')}")
            
        except Exception as e:
            self.logger.error(f"Error sending email notification: {str(e)}")
    
    def _create_email_body(self, alert_data: Dict[str, Any]) -> str:
        """Create HTML email body"""
        severity_colors = {
            'low': '#28a745',
            'medium': '#ffc107',
            'high': '#dc3545',
            'critical': '#6f42c1'
        }
        
        severity = alert_data.get('severity', 'medium')
        color = severity_colors.get(severity, '#6c757d')
        
        body = f"""
        <html>
        <body>
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <div style="background-color: {color}; color: white; padding: 20px; text-align: center;">
                    <h1>Chat Monitor Alert</h1>
                    <h2>{alert_data.get('type', 'Unknown Alert').replace('_', ' ').title()}</h2>
                </div>
                
                <div style="padding: 20px; background-color: #f8f9fa;">
                    <h3>Alert Details</h3>
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr>
                            <td style="padding: 8px; border-bottom: 1px solid #dee2e6;"><strong>Severity:</strong></td>
                            <td style="padding: 8px; border-bottom: 1px solid #dee2e6; color: {color};">{severity.upper()}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border-bottom: 1px solid #dee2e6;"><strong>Time:</strong></td>
                            <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{alert_data.get('timestamp', datetime.utcnow().isoformat())}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border-bottom: 1px solid #dee2e6;"><strong>User:</strong></td>
                            <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{alert_data.get('username', 'Unknown')}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border-bottom: 1px solid #dee2e6;"><strong>Message:</strong></td>
                            <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{alert_data.get('message', 'No message provided')}</td>
                        </tr>
                    </table>
                </div>
                
                <div style="padding: 20px; text-align: center; background-color: #e9ecef;">
                    <p>This is an automated alert from the Chat Monitoring System.</p>
                    <p>Please review and take appropriate action if necessary.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return body
    
    def _send_websocket_notification(self, alert_data: Dict[str, Any]):
        """Send WebSocket notification (handled by main app)"""
        try:
            # This would typically emit through the main SocketIO instance
            # For now, we'll just log it
            self.logger.info(f"WebSocket alert: {alert_data.get('type')} - {alert_data.get('message', '')}")
            
        except Exception as e:
            self.logger.error(f"Error sending WebSocket notification: {str(e)}")
    
    def _send_slack_notification(self, alert_data: Dict[str, Any]):
        """Send Slack notification"""
        try:
            # Placeholder for Slack integration
            self.logger.info(f"Slack alert: {alert_data.get('type')} - {alert_data.get('message', '')}")
            
        except Exception as e:
            self.logger.error(f"Error sending Slack notification: {str(e)}")
    
    def _send_webhook_notification(self, alert_data: Dict[str, Any]):
        """Send webhook notification"""
        try:
            # Placeholder for webhook integration
            self.logger.info(f"Webhook alert: {alert_data.get('type')} - {alert_data.get('message', '')}")
            
        except Exception as e:
            self.logger.error(f"Error sending webhook notification: {str(e)}")
    
    def _log_alert(self, alert_data: Dict[str, Any]):
        """Log alert to system logs"""
        try:
            log_message = (
                f"ALERT: {alert_data.get('type', 'unknown')} | "
                f"Severity: {alert_data.get('severity', 'medium')} | "
                f"User: {alert_data.get('username', 'unknown')} | "
                f"Message: {alert_data.get('message', 'No message')}"
            )
            
            severity = alert_data.get('severity', 'medium')
            if severity in ['high', 'critical']:
                self.logger.error(log_message)
            elif severity == 'medium':
                self.logger.warning(log_message)
            else:
                self.logger.info(log_message)
                
        except Exception as e:
            self.logger.error(f"Error logging alert: {str(e)}")
    
    def create_alert(self, alert_type: str, severity: str, message: str, 
                    user_id: int = None, username: str = None, 
                    metadata: Dict[str, Any] = None) -> bool:
        """Create a new alert"""
        try:
            alert_data = {
                'type': alert_type,
                'severity': severity,
                'message': message,
                'user_id': user_id,
                'username': username,
                'timestamp': datetime.utcnow().isoformat(),
                'metadata': metadata or {}
            }
            
            # Add to processing queue
            self.alert_queue.put(alert_data)
            
            self.logger.debug(f"Alert created: {alert_type} ({severity})")
            return True
            
        except Exception as e:
            self.logger.error(f"Error creating alert: {str(e)}")
            return False
    
    def get_alert_stats(self, hours: int = 24) -> Dict[str, Any]:
        """Get alert statistics"""
        try:
            # In a real implementation, this would query the database
            # For now, return mock statistics
            stats = {
                'total_alerts': 0,
                'by_severity': {
                    'low': 0,
                    'medium': 0,
                    'high': 0,
                    'critical': 0
                },
                'by_type': {},
                'recent_alerts': [],
                'time_range_hours': hours
            }
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Error getting alert stats: {str(e)}")
            return {}
    
    def update_alert_rules(self, rules: Dict[str, Any]) -> bool:
        """Update alert rules configuration"""
        try:
            # Validate rules format
            for rule_name, rule_config in rules.items():
                required_fields = ['enabled', 'notification_channels']
                for field in required_fields:
                    if field not in rule_config:
                        raise ValueError(f"Missing required field '{field}' in rule '{rule_name}'")
            
            # Update rules
            self.alert_rules.update(rules)
            
            self.logger.info("Alert rules updated successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating alert rules: {str(e)}")
            return False
    
    def test_notification_channel(self, channel: str, test_data: Dict[str, Any] = None) -> bool:
        """Test a notification channel"""
        try:
            test_alert = {
                'type': 'test_alert',
                'severity': 'low',
                'message': 'This is a test alert to verify notification channels',
                'username': 'system',
                'timestamp': datetime.utcnow().isoformat(),
                'metadata': test_data or {}
            }
            
            if channel == 'email':
                self._send_email_notification(test_alert)
            elif channel == 'websocket':
                self._send_websocket_notification(test_alert)
            elif channel == 'slack':
                self._send_slack_notification(test_alert)
            elif channel == 'webhook':
                self._send_webhook_notification(test_alert)
            else:
                raise ValueError(f"Unknown notification channel: {channel}")
            
            self.logger.info(f"Test notification sent via {channel}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error testing notification channel {channel}: {str(e)}")
            return False
    
    def configure_email(self, smtp_server: str, smtp_port: int, username: str, 
                       password: str, from_email: str, to_emails: List[str]) -> bool:
        """Configure email notifications"""
        try:
            self.email_config.update({
                'enabled': True,
                'smtp_server': smtp_server,
                'smtp_port': smtp_port,
                'username': username,
                'password': password,
                'from_email': from_email,
                'to_emails': to_emails
            })
            
            # Test email configuration
            test_successful = self.test_notification_channel('email')
            
            if not test_successful:
                self.email_config['enabled'] = False
                return False
            
            self.logger.info("Email configuration updated and tested successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error configuring email: {str(e)}")
            self.email_config['enabled'] = False
            return False