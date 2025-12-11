#!/usr/bin/env python3
"""
Website monitoring script that checks website availability every second
and sends alerts via Google Chat webhooks or email when the site is down.
"""

import requests
import smtplib
import json
import time
import os
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict

class WebsiteMonitor:
    def __init__(self, config_file: str = "config.json"):
        self.config = self.load_config(config_file)
        self.websites = self.config["websites"]
        self.periodic_alert_interval = self.config.get("periodic_alert_interval", 900)  # 15 minutes in seconds
        self.site_status = {site: {"is_down": False, "down_since": None, "last_alert": None, "thread_key": self.generate_thread_key(site)} for site in self.websites}

    def generate_thread_key(self, url: str) -> str:
        """Generate thread key for website URL"""
        return f"monitor-{url.replace('https://', '').replace('http://', '').replace('/', '-')}"

    def load_config(self, config_file: str) -> Dict:
        """Load configuration from JSON file"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Config file {config_file} not found. Using default configuration.")
            return self.get_default_config()
        except json.JSONDecodeError:
            print(f"Invalid JSON in {config_file}. Using default configuration.")
            return self.get_default_config()

    def get_default_config(self) -> Dict:
        """Get default configuration"""
        return {
            "websites": [
                "https://www.placementpreparation.io/blog/",
                "https://www.google.com",
                "https://www.github.com"
            ],
            "check_interval": 1,
            "timeout": 10,
            "periodic_alert_interval": 900,  # 15 minutes in seconds
            "notification_method": "webhook",  # "webhook" or "email"
            "webhook": {
                "url": "",
                "enabled": True
            },
            "email": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": "",
                "sender_password": "",
                "recipients": []
            }
        }

    def check_website(self, url: str) -> Dict:
        """Check website status and return response details"""
        try:
            response = requests.get(
                url,
                timeout=self.config["timeout"]
            )

            return {
                "status_code": response.status_code,
                "response_time": response.elapsed.total_seconds(),
                "is_up": response.status_code < 400,
                "url": url,
                "timestamp": datetime.now().isoformat()
            }
        except requests.exceptions.RequestException as e:
            return {
                "status_code": None,
                "response_time": None,
                "is_up": False,
                "url": url,
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }

    def send_email_alert(self, status_info: Dict) -> bool:
        """Send email alert when website is down"""
        email_config = self.config["email"]

        if not email_config["sender_email"] or not email_config["recipients"]:
            print("Email configuration incomplete. Skipping alert.")
            return False

        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = email_config["sender_email"]
            msg['To'] = ", ".join(email_config["recipients"])
            msg['Subject'] = f"🚨 Website Down Alert: {self.config['website_url']}"

            # Email body
            body = f"""
Website monitoring alert!

Website: {status_info['url']}
Status: DOWN
Time: {status_info['timestamp']}
Status Code: {status_info.get('status_code', 'N/A')}
Error: {status_info.get('error', 'No error details available')}

The website appears to be unreachable. Please investigate immediately.

This is an automated message from the website monitoring system.
            """

            msg.attach(MIMEText(body, 'plain'))

            # Send email
            with smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"]) as server:
                server.starttls()
                server.login(email_config["sender_email"], email_config["sender_password"])
                server.send_message(msg)

            print(f"Alert email sent to {len(email_config['recipients'])} recipients")
            return True

        except Exception as e:
            print(f"Failed to send email alert: {e}")
            return False

    def send_recovery_alert(self, status_info: Dict, downtime_duration: float) -> bool:
        """Send email alert when website is back up"""
        email_config = self.config["email"]

        if not email_config["sender_email"] or not email_config["recipients"]:
            print("Email configuration incomplete. Skipping recovery alert.")
            return False

        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = email_config["sender_email"]
            msg['To'] = ", ".join(email_config["recipients"])
            msg['Subject'] = f"✅ Website Recovery Alert: {self.config['website_url']}"

            # Email body
            body = f"""
Website recovery alert!

Website: {status_info['url']}
Status: BACK UP
Time: {status_info['timestamp']}
Status Code: {status_info.get('status_code', 'N/A')}
Response Time: {status_info.get('response_time', 'N/A')}s
Downtime Duration: {downtime_duration:.2f} seconds

The website is now reachable again. Service has been restored.

This is an automated message from the website monitoring system.
            """

            msg.attach(MIMEText(body, 'plain'))

            # Send email
            with smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"]) as server:
                server.starttls()
                server.login(email_config["sender_email"], email_config["sender_password"])
                server.send_message(msg)

            print(f"Recovery alert email sent to {len(email_config['recipients'])} recipients")
            return True

        except Exception as e:
            print(f"Failed to send recovery alert: {e}")
            return False

    def send_webhook_alert(self, status_info: Dict) -> bool:
        """Send webhook alert when website is down"""
        webhook_config = self.config["webhook"]
        thread_key = self.site_status[status_info['url']]['thread_key']

        if not webhook_config.get("enabled") or not webhook_config.get("url"):
            print("Webhook configuration incomplete. Skipping alert.")
            return False

        try:
            # Create message payload for Google Chat
            message = {
                "text": f"🚨 *Website Down Alert*\n\n"
                       f"**Website:** {status_info['url']}\n"
                       f"**Status:** DOWN\n"
                       f"**Time:** {status_info['timestamp']}\n"
                       f"**Status Code:** {status_info.get('status_code', 'N/A')}\n"
                       f"**Error:** {status_info.get('error', 'No error details available')}\n\n"
                       f"The website appears to be unreachable. Please investigate immediately.",
                "thread": {
                    "threadKey": thread_key
                }
            }

            # Send to webhook
            response = requests.post(
                webhook_config["url"],
                json=message,
                timeout=10
            )

            if response.status_code == 200:
                print(f"✅ Alert sent to Google Chat webhook for {status_info['url']}")
                return True
            else:
                print(f"❌ Failed to send webhook alert. Status: {response.status_code}, Response: {response.text}")
                return False

        except Exception as e:
            print(f"Failed to send webhook alert: {e}")
            return False

    def send_webhook_recovery(self, status_info: Dict, downtime_duration: float) -> bool:
        """Send webhook recovery alert when website is back up"""
        webhook_config = self.config["webhook"]
        thread_key = self.site_status[status_info['url']]['thread_key']

        if not webhook_config.get("enabled") or not webhook_config.get("url"):
            print("Webhook configuration incomplete. Skipping recovery alert.")
            return False

        try:
            # Create message payload for Google Chat
            message = {
                "text": f"✅ *Website Recovery Alert*\n\n"
                       f"**Website:** {status_info['url']}\n"
                       f"**Status:** BACK UP\n"
                       f"**Time:** {status_info['timestamp']}\n"
                       f"**Status Code:** {status_info.get('status_code', 'N/A')}\n"
                       f"**Response Time:** {status_info.get('response_time', 'N/A')}s\n"
                       f"**Downtime Duration:** {downtime_duration:.2f} seconds\n\n"
                       f"The website is now reachable again. Service has been restored.",
                "thread": {
                    "threadKey": thread_key
                }
            }

            # Send to webhook
            response = requests.post(
                webhook_config["url"],
                json=message,
                timeout=10
            )

            if response.status_code == 200:
                print(f"✅ Recovery alert sent to Google Chat webhook for {status_info['url']}")
                return True
            else:
                print(f"❌ Failed to send webhook recovery. Status: {response.status_code}, Response: {response.text}")
                return False

        except Exception as e:
            print(f"Failed to send webhook recovery: {e}")
            return False

    def send_alert(self, status_info: Dict) -> bool:
        """Send alert using configured method (webhook or email)"""
        notification_method = self.config.get("notification_method", "webhook")

        if notification_method == "webhook":
            return self.send_webhook_alert(status_info)
        elif notification_method == "email":
            return self.send_email_alert(status_info)
        else:
            print(f"Unknown notification method: {notification_method}")
            return False

    def send_recovery(self, status_info: Dict, downtime_duration: float) -> bool:
        """Send recovery alert using configured method (webhook or email)"""
        notification_method = self.config.get("notification_method", "webhook")

        if notification_method == "webhook":
            return self.send_webhook_recovery(status_info, downtime_duration)
        elif notification_method == "email":
            return self.send_recovery_alert(status_info, downtime_duration)
        else:
            print(f"Unknown notification method: {notification_method}")
            return False

    def send_periodic_alert(self, status_info: Dict, downtime_duration: float) -> bool:
        """Send periodic alert for sites that are still down"""
        notification_method = self.config.get("notification_method", "webhook")
        short_url = status_info['url'].replace('https://', '').replace('http://', '')

        if notification_method == "webhook":
            webhook_config = self.config["webhook"]
            thread_key = self.site_status[status_info['url']]['thread_key']

            if not webhook_config.get("enabled") or not webhook_config.get("url"):
                return False

            try:
                # Create message payload for Google Chat
                message = {
                    "text": f"⚠️ *Website Still Down - Periodic Alert*\n\n"
                           f"**Website:** {status_info['url']}\n"
                           f"**Status:** STILL DOWN\n"
                           f"**Time:** {status_info['timestamp']}\n"
                           f"**Status Code:** {status_info.get('status_code', 'N/A')}\n"
                           f"**Error:** {status_info.get('error', 'No error details available')}\n"
                           f"**Downtime Duration:** {downtime_duration:.2f} seconds ({downtime_duration/60:.1f} minutes)\n\n"
                           f"The website is still unreachable. This is a periodic reminder.",
                    "thread": {
                        "threadKey": thread_key
                    }
                }

                # Send to webhook
                response = requests.post(
                    webhook_config["url"],
                    json=message,
                    timeout=10
                )

                if response.status_code == 200:
                    print(f"⚠️ Periodic alert sent to Google Chat webhook for {short_url}")
                    return True
                else:
                    print(f"❌ Failed to send periodic alert. Status: {response.status_code}, Response: {response.text}")
                    return False

            except Exception as e:
                print(f"Failed to send periodic alert: {e}")
                return False

        elif notification_method == "email":
            email_config = self.config["email"]

            if not email_config["sender_email"] or not email_config["recipients"]:
                return False

            try:
                # Create message
                msg = MIMEMultipart()
                msg['From'] = email_config["sender_email"]
                msg['To'] = ", ".join(email_config["recipients"])
                msg['Subject'] = f"⚠️ Website Still Down - {short_url}"

                # Email body
                body = f"""
Website still down - Periodic Alert!

Website: {status_info['url']}
Status: STILL DOWN
Time: {status_info['timestamp']}
Status Code: {status_info.get('status_code', 'N/A')}
Error: {status_info.get('error', 'No error details available')}
Downtime Duration: {downtime_duration:.2f} seconds ({downtime_duration/60:.1f} minutes)

The website is still unreachable. This is a periodic reminder.

This is an automated message from the website monitoring system.
                """

                msg.attach(MIMEText(body, 'plain'))

                # Send email
                with smtplib.SMTP(email_config["smtp_server"], email_config["smtp_port"]) as server:
                    server.starttls()
                    server.login(email_config["sender_email"], email_config["sender_password"])
                    server.send_message(msg)

                print(f"⚠️ Periodic alert email sent to {len(email_config['recipients'])} recipients")
                return True

            except Exception as e:
                print(f"Failed to send periodic alert email: {e}")
                return False

        return False

    def monitor(self):
        """Main monitoring loop"""
        print(f"Starting website monitor for {len(self.websites)} websites:")
        for i, site in enumerate(self.websites, 1):
            print(f"  {i}. {site}")

        print(f"Check interval: {self.config['check_interval']} second(s)")
        notification_method = self.config.get("notification_method", "webhook")
        print(f"Notification method: {notification_method.upper()}")

        if notification_method == "webhook":
            webhook_enabled = self.config.get("webhook", {}).get("enabled", False)
            webhook_url = self.config.get("webhook", {}).get("url", "")
            print(f"Webhook enabled: {webhook_enabled}")
            if webhook_url:
                print(f"Webhook configured: {'✓' if webhook_url else '✗'}")
        elif notification_method == "email":
            print(f"Email recipients: {len(self.config['email']['recipients'])}")

        print("Press Ctrl+C to stop monitoring")
        print("-" * 70)

        while True:
            try:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                # Check each website
                for website in self.websites:
                    status_info = self.check_website(website)
                    site_status = self.site_status[website]
                    short_url = website.replace('https://', '').replace('http://', '')

                    if status_info["is_up"]:
                        if site_status["is_down"]:
                            # Site just came back up
                            downtime_duration = time.time() - (site_status["down_since"] or time.time())
                            print(f"✅ {timestamp} - {short_url} is UP! (Down for {downtime_duration:.2f}s)")
                            self.send_recovery(status_info, downtime_duration)
                            site_status["is_down"] = False
                            site_status["down_since"] = None
                            site_status["last_alert"] = None
                        else:
                            print(f"✅ {timestamp} - {short_url} is UP (Code: {status_info['status_code']}, Time: {status_info['response_time']:.3f}s)")
                    else:
                        if not site_status["is_down"]:
                            # Site just went down
                            error_msg = status_info.get('error', f'Code: {status_info.get("status_code", "N/A")}')
                            print(f"🚨 {timestamp} - {short_url} is DOWN! {error_msg}")
                            self.send_alert(status_info)
                            site_status["is_down"] = True
                            site_status["down_since"] = time.time()
                            site_status["last_alert"] = time.time()
                        else:
                            # Site is still down
                            downtime_duration = time.time() - (site_status["down_since"] or time.time())
                            time_since_last_alert = time.time() - (site_status["last_alert"] or time.time())

                            # Check if it's time to send a periodic alert
                            if time_since_last_alert >= self.periodic_alert_interval:
                                print(f"⚠️ {timestamp} - {short_url} Still DOWN (Down for {downtime_duration/60:.1f} min) - SENDING PERIODIC ALERT")
                                self.send_periodic_alert(status_info, downtime_duration)
                                site_status["last_alert"] = time.time()
                            else:
                                print(f"🚨 {timestamp} - {short_url} Still DOWN (Down for {downtime_duration/60:.1f} min)")

                time.sleep(self.config["check_interval"])

            except KeyboardInterrupt:
                print("\nMonitoring stopped by user")
                break
            except Exception as e:
                print(f"Unexpected error in monitoring loop: {e}")
                time.sleep(self.config["check_interval"])

def main():
    # Check if config file exists, if not create a template
    if not os.path.exists("config.json"):
        print("Creating default config.json file...")
        monitor = WebsiteMonitor()
        with open("config.json", "w") as f:
            json.dump(monitor.config, f, indent=2)
        print("Please edit config.json with your email settings and recipients, then run again.")
        return

    # Start monitoring
    monitor = WebsiteMonitor()
    monitor.monitor()

if __name__ == "__main__":
    main()