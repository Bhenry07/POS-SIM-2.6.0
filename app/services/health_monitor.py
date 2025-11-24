# app/services/health_monitor.py
"""
Health Monitoring Service
Monitors critical services (transactions, video streams) and sends email alerts when issues detected.
"""
import asyncio
import smtplib
import time
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
from typing import Dict, Any, Optional, List
import json

from ..utils.enhanced_logger import get_enhanced_logger
from ..utils.settings import get_base_dir

log = get_enhanced_logger("health_monitor")

CONFIG_PATH = Path(get_base_dir()) / "data" / "config.json"

class HealthMonitor:
    """Monitors system health and sends email alerts for critical issues."""
    
    def __init__(self):
        # Heartbeat tracking
        # None = service never started, float = last activity timestamp
        self.last_transaction_time: Optional[float] = None
        self.last_stream_check_time: Optional[float] = None
        
        # Service state tracking
        self.transaction_service_running = False
        self.stream_service_running = False
        
        # Alert state tracking
        self.transaction_alert_sent = False
        self.stream_alert_sent = False
        
        # Monitoring state
        self.monitoring = False
        self.monitor_task: Optional[asyncio.Task] = None
        
        # Thresholds
        self.transaction_timeout = 300  # 5 minutes without transaction = alert
        self.stream_check_interval = 60  # Check streams every minute
        
        # Load config
        self.config = self._load_config()
        
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from config.json"""
        try:
            if CONFIG_PATH.exists():
                with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            log.error(f"Failed to load config: {e}")
            return {}
    
    def _reload_config(self):
        """Reload configuration (useful after user changes settings)"""
        self.config = self._load_config()
    
    def update_transaction_heartbeat(self):
        """Call this whenever a transaction is sent successfully."""
        self.last_transaction_time = time.time()
        
        # Check if this is the first transaction (service starting)
        if not self.transaction_service_running:
            self.transaction_service_running = True
            asyncio.create_task(self._send_service_notification("transactions", "started"))
            log.info("Transaction service started")
        
        if self.transaction_alert_sent:
            # Send recovery email
            asyncio.create_task(self._send_recovery_email("transactions"))
            self.transaction_alert_sent = False
            log.info("Transaction activity resumed")
    
    def update_stream_heartbeat(self):
        """Call this when streams are verified running."""
        self.last_stream_check_time = time.time()
        
        # Check if this is the first stream activity (service starting)
        if not self.stream_service_running:
            self.stream_service_running = True
            asyncio.create_task(self._send_service_notification("video streams", "started"))
            log.info("Video stream service started")
        
        if self.stream_alert_sent:
            # Send recovery email
            asyncio.create_task(self._send_recovery_email("video streams"))
            self.stream_alert_sent = False
            log.info("Video stream activity resumed")
    
    async def start_monitoring(self):
        """Start the health monitoring background task."""
        if self.monitoring:
            log.warning("Health monitoring already running")
            return
        
        self.monitoring = True
        self.monitor_task = asyncio.create_task(self._monitor_loop())
        log.info("Health monitoring started")
    
    async def stop_monitoring(self):
        """Stop the health monitoring background task."""
        if not self.monitoring:
            return
        
        self.monitoring = False
        if self.monitor_task:
            self.monitor_task.cancel()
            try:
                await self.monitor_task
            except asyncio.CancelledError:
                pass
        log.info("Health monitoring stopped")
    
    async def _monitor_loop(self):
        """Background monitoring loop."""
        try:
            while self.monitoring:
                await asyncio.sleep(30)  # Check every 30 seconds
                
                # Reload config in case user updated alert settings
                self._reload_config()
                
                # Check transaction activity
                await self._check_transaction_health()
                
                # Check video streams
                await self._check_stream_health()
                
        except asyncio.CancelledError:
            log.info("Health monitoring loop cancelled")
        except Exception as e:
            log.error(f"Health monitoring error: {e}", exc_info=True)
    
    async def _check_transaction_health(self):
        """Check if transactions have stopped."""
        if not self.config.get("alert_transaction_stopped", True):
            return  # Alert disabled
        
        if self.last_transaction_time is None:
            # No transactions sent yet, skip check
            return
        
        time_since_last = time.time() - self.last_transaction_time
        
        if time_since_last > self.transaction_timeout and not self.transaction_alert_sent:
            # Transaction timeout exceeded
            if self.transaction_service_running:
                self.transaction_service_running = False
                await self._send_service_notification("transactions", "stopped")
                log.warning(f"Transaction service stopped - no activity for {int(time_since_last / 60)} minutes")
            
            self.transaction_alert_sent = True
    
    async def _check_stream_health(self):
        """Check if video streams are running."""
        if not self.config.get("alert_stream_stopped", True):
            return  # Alert disabled
        
        try:
            # Import here to avoid circular imports
            from .rtsp_streamer import rtsp_manager
            
            streams = rtsp_manager.list_streams()
            active_streams = [s for s in streams if s.get('running', False)]
            
            # Only send alert if:
            # 1. We previously had streams running (last_stream_check_time is set)
            # 2. All streams are now stopped (active_streams == 0)
            # 3. There were streams configured (len(streams) > 0)
            # 4. Alert hasn't been sent yet
            if (self.last_stream_check_time is not None and 
                len(streams) > 0 and 
                len(active_streams) == 0 and 
                not self.stream_alert_sent):
                # Streams were running but now stopped
                if self.stream_service_running:
                    self.stream_service_running = False
                    await self._send_service_notification("video streams", "stopped")
                    log.warning("Video stream service stopped - no active streams")
                
                self.stream_alert_sent = True
            elif len(active_streams) > 0:
                # Streams are running - update heartbeat
                self.update_stream_heartbeat()
                
        except Exception as e:
            log.error(f"Stream health check failed: {e}")
    
    async def _send_alert(self, subject: str, alert_type: str, details: Dict[str, Any]):
        """Send email alert."""
        try:
            # Check if SMTP configured
            smtp_server = self.config.get("smtp_server")
            smtp_from = self.config.get("smtp_from_email")
            smtp_recipients = self.config.get("smtp_test_email")  # Primary recipient
            
            if not smtp_server or not smtp_from or not smtp_recipients:
                log.warning("SMTP not configured, cannot send alert")
                return
            
            # Build email body
            body = self._build_alert_email(alert_type, details)
            
            # Create email
            msg = MIMEMultipart()
            msg['From'] = f"{self.config.get('smtp_from_name', 'POS Simulator')} <{smtp_from}>"
            msg['To'] = smtp_recipients
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'html'))
            
            # Send email
            await self._send_email(msg, smtp_recipients)
            log.info(f"Alert email sent: {subject}")
            
        except Exception as e:
            log.error(f"Failed to send alert email: {e}", exc_info=True)
    
    async def _send_service_notification(self, service_name: str, status: str):
        """Send email notification when service starts or stops.
        
        Args:
            service_name: Name of the service (e.g., 'transactions', 'video streams')
            status: Either 'started' or 'stopped'
        """
        try:
            if not self.config.get("smtp_server"):
                return
            
            if status == "started":
                icon = "✅"
                color = "#1F9987"
                title = "Service Started"
                message = f"The <strong>{service_name}</strong> service has started successfully."
            else:  # stopped
                icon = "🛑"
                color = "#DD1C1A"
                title = "Service Stopped"
                message = f"The <strong>{service_name}</strong> service has stopped."
            
            subject = f"{icon} POS Simulator - {service_name.title()} {status.title()}"
            
            body = f"""
            <html>
              <body style="font-family: Arial, sans-serif; padding: 20px;">
                <h2 style="color: {color};">{icon} {title}</h2>
                <p>{message}</p>
                <p><strong>Timestamp:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                <p style="color: #666; font-size: 12px;">
                  This is an automated message from POS Simulator Health Monitor.
                </p>
              </body>
            </html>
            """
            
            msg = MIMEMultipart()
            msg['From'] = f"{self.config.get('smtp_from_name', 'POS Simulator')} <{self.config.get('smtp_from_email')}>"
            msg['To'] = self.config.get("smtp_test_email")
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'html'))
            
            await self._send_email(msg, self.config.get("smtp_test_email"))
            log.info(f"Service notification email sent: {service_name} {status}")
            
        except Exception as e:
            log.error(f"Failed to send service notification email: {e}")
    
    async def _send_recovery_email(self, service_name: str):
        """Send email notification when service recovers."""
        try:
            if not self.config.get("smtp_server"):
                return
            
            subject = f"✅ POS Simulator - {service_name.title()} Resumed"
            
            body = f"""
            <html>
              <body style="font-family: Arial, sans-serif; padding: 20px;">
                <h2 style="color: #1F9987;">✅ Service Recovered</h2>
                <p>The <strong>{service_name}</strong> service has resumed normal operation.</p>
                <p><strong>Recovery Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                <p style="color: #666; font-size: 12px;">
                  This is an automated message from POS Simulator Health Monitor.
                </p>
              </body>
            </html>
            """
            
            msg = MIMEMultipart()
            msg['From'] = f"{self.config.get('smtp_from_name', 'POS Simulator')} <{self.config.get('smtp_from_email')}>"
            msg['To'] = self.config.get("smtp_test_email")
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'html'))
            
            await self._send_email(msg, self.config.get("smtp_test_email"))
            log.info(f"Recovery email sent for {service_name}")
            
        except Exception as e:
            log.error(f"Failed to send recovery email: {e}")
    
    def _build_alert_email(self, alert_type: str, details: Dict[str, Any]) -> str:
        """Build HTML email body for alert."""
        if alert_type == "transaction_stopped":
            return f"""
            <html>
              <body style="font-family: Arial, sans-serif; padding: 20px;">
                <h2 style="color: #DD1C1A;">⚠️ Transaction Activity Stopped</h2>
                <p>The POS Simulator has detected that transaction generation has stopped.</p>
                <p><strong>Alert Details:</strong></p>
                <ul>
                  <li><strong>Last Transaction:</strong> {details.get('last_transaction', 'Unknown')}</li>
                  <li><strong>Time Elapsed:</strong> {details.get('time_elapsed', 'Unknown')}</li>
                  <li><strong>Detection Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
                </ul>
                <p style="background: #fff3cd; padding: 15px; border-left: 4px solid #ffc107;">
                  <strong>Recommended Actions:</strong><br>
                  • Check if the application is still running<br>
                  • Review System Logs for errors<br>
                  • Verify transaction generator service status<br>
                  • Check target host connectivity ({self.config.get('target_host', 'Unknown')})
                </p>
                <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                <p style="color: #666; font-size: 12px;">
                  This is an automated message from POS Simulator Health Monitor.<br>
                  To disable this alert, update notification settings in the application.
                </p>
              </body>
            </html>
            """
        elif alert_type == "stream_stopped":
            return f"""
            <html>
              <body style="font-family: Arial, sans-serif; padding: 20px;">
                <h2 style="color: #DD1C1A;">⚠️ Video Streams Stopped</h2>
                <p>The POS Simulator has detected that all video streams have stopped.</p>
                <p><strong>Alert Details:</strong></p>
                <ul>
                  <li><strong>Total Streams Configured:</strong> {details.get('total_streams', 0)}</li>
                  <li><strong>Active Streams:</strong> {details.get('active_streams', 0)}</li>
                  <li><strong>Detection Time:</strong> {details.get('timestamp', 'Unknown')}</li>
                </ul>
                <p style="background: #fff3cd; padding: 15px; border-left: 4px solid #ffc107;">
                  <strong>Recommended Actions:</strong><br>
                  • Check if FFmpeg processes are running<br>
                  • Verify MediaMTX server is running<br>
                  • Review RTSP Logs for errors<br>
                  • Check video file availability
                </p>
                <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                <p style="color: #666; font-size: 12px;">
                  This is an automated message from POS Simulator Health Monitor.<br>
                  To disable this alert, update notification settings in the application.
                </p>
              </body>
            </html>
            """
        else:
            return f"""
            <html>
              <body style="font-family: Arial, sans-serif; padding: 20px;">
                <h2 style="color: #DD1C1A;">⚠️ System Alert</h2>
                <p>The POS Simulator has detected an issue requiring attention.</p>
                <p><strong>Alert Type:</strong> {alert_type}</p>
                <p><strong>Details:</strong></p>
                <pre style="background: #f5f5f5; padding: 15px; border-radius: 4px; overflow-x: auto;">
{json.dumps(details, indent=2)}
                </pre>
              </body>
            </html>
            """
    
    async def _send_email(self, msg: MIMEMultipart, recipients: str):
        """Send email using configured SMTP settings."""
        loop = asyncio.get_running_loop()
        
        def _send_sync():
            try:
                smtp_server = self.config.get("smtp_server")
                smtp_port = self.config.get("smtp_port", 587)
                smtp_use_tls = self.config.get("smtp_use_tls", True)
                smtp_username = self.config.get("smtp_username")
                smtp_password = self.config.get("smtp_password")
                
                if smtp_use_tls:
                    server = smtplib.SMTP(smtp_server, smtp_port)
                    server.starttls()
                else:
                    server = smtplib.SMTP(smtp_server, smtp_port)
                
                if smtp_username and smtp_password:
                    server.login(smtp_username, smtp_password)
                
                server.send_message(msg)
                server.quit()
                return True
            except Exception as e:
                log.error(f"SMTP send error: {e}")
                return False
        
        # Run in thread pool to avoid blocking
        await loop.run_in_executor(None, _send_sync)

# Global health monitor instance
health_monitor = HealthMonitor()
