# Website Monitor

A Python script that continuously monitors **multiple websites** and sends alerts via **Google Chat webhooks** (default) or email when any site goes down.

## Features

- **Monitor multiple websites simultaneously** (configurable array)
- Checks each website status every second (configurable)
- **Google Chat webhook notifications** with threading support (one thread per website)
- **Periodic alerts every 15 minutes** for sites that remain down (configurable)
- Email alerts as backup option
- Sends recovery alerts when websites come back online
- Individual downtime tracking for each website
- Easy configuration via JSON file or GitHub secrets
- Runs on GitHub Actions for continuous monitoring
- Threaded messages in Google Chat for organized monitoring per site

## Setup

### Option 1: Google Chat Webhook (Recommended)

#### Create Google Chat Webhook

1. In a browser, open [Google Chat](https://chat.google.com/)
2. Go to the space where you want to add monitoring alerts
3. Next to the space title, click the expand more arrow → **Apps & integrations**
4. Click **Add webhooks**
5. Fill in the details:
   - **Name**: `Website Monitor`
   - **Avatar URL**: `https://developers.google.com/chat/images/chat-product-icon.png` (optional)
6. Click **Save**
7. Copy the webhook URL (click **More** → **Copy link**)

#### Local Setup with Webhook

1. Clone this repository:
   ```bash
   git clone <your-repo-url>
   cd watch-site
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure webhook settings:
   - Edit `config.json` and replace `YOUR_GOOGLE_CHAT_WEBHOOK_URL_HERE` with your actual webhook URL
   - Set `"notification_method": "webhook"` (this is the default)
   - Modify the `websites` array to include all sites you want to monitor

4. Run the monitor:
   ```bash
   python monitor.py
   ```

### Option 2: Email Notifications

If you prefer email notifications instead of Google Chat:

1. Follow the steps above to clone and install dependencies
2. Configure email settings in `config.json`:
   - Set `"notification_method": "email"`
   - Fill in your email SMTP settings
   - For Gmail, use an App Password (not your regular password)
   - Modify the `websites` array to include all sites you want to monitor

3. Run the monitor:
   ```bash
   python monitor.py
   ```

### GitHub Actions Setup

1. Fork or create a new repository on GitHub
2. Push the code to your repository
3. Set up repository secrets (Go to Settings → Secrets and variables → Actions):

#### Required Secrets:
- `WEBSITES`: JSON array of websites to monitor (e.g., `["https://example.com", "https://api.example.com"]`)
  - If not provided, defaults to `["https://www.placementpreparation.io/blog/", "https://www.google.com", "https://www.github.com"]`

#### For Google Chat Webhook:
- `WEBHOOK_URL`: Your Google Chat webhook URL
- `WEBHOOK_ENABLED`: `true` (or omit, defaults to true)
- `NOTIFICATION_METHOD`: `webhook` (optional, this is the default)

#### For Email Notifications:
- `SENDER_EMAIL`: Your email address
- `SENDER_PASSWORD`: Your email password or app password
- `EMAIL_RECIPIENTS`: JSON array of recipient emails (e.g., `["alert1@example.com", "alert2@example.com"]`)
- `NOTIFICATION_METHOD`: `email`

#### Optional Secrets:
- `CHECK_INTERVAL`: Seconds between checks (default: 1)
- `TIMEOUT`: Request timeout in seconds (default: 10)
- `PERIODIC_ALERT_INTERVAL`: Seconds between periodic alerts for sites that remain down (default: 900 = 15 minutes)

4. Enable GitHub Actions in your repository

## Configuration

The monitor uses a `config.json` file for settings:

```json
{
  "websites": [
    "https://www.placementpreparation.io/blog/",
    "https://www.google.com",
    "https://www.github.com"
  ],
  "check_interval": 1,
  "timeout": 10,
  "notification_method": "webhook",
  "webhook": {
    "url": "YOUR_GOOGLE_CHAT_WEBHOOK_URL_HERE",
    "enabled": true
  },
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your-email@gmail.com",
    "sender_password": "your-app-password",
    "recipients": [
      "alert1@example.com",
      "alert2@example.com"
    ]
  }
}
```

### Configuration Options

- **`websites`**: Array of website URLs to monitor
  - Each website gets its own monitoring thread and status tracking
  - Example: `["https://example.com", "https://api.example.com", "https://status.example.com"]`
- **`check_interval`**: Seconds between checks for all websites (default: 1)
- **`timeout`**: Request timeout in seconds for all websites (default: 10)
- **`periodic_alert_interval`**: Seconds between periodic alerts for sites that remain down (default: 900 = 15 minutes)
- **`notification_method`**: `"webhook"` or `"email"` (default: `"webhook"`)
- **`webhook`**: Google Chat webhook configuration
  - **`url`**: Your Google Chat webhook URL
  - **`enabled`**: Enable/disable webhook notifications
- **`email`**: Email notification configuration
  - **`smtp_server`**: SMTP server address
  - **`smtp_port`**: SMTP port
  - **`sender_email`**: Your email address
  - **`sender_password`**: Your email password or app password
  - **`recipients`**: Array of email addresses to notify

## Google Chat Messages

### Down Alert
When the site goes down, you'll receive a threaded message in Google Chat:
```
🚨 Website Down Alert

Website: https://www.placementpreparation.io/blog/
Status: DOWN
Time: 2024-01-15T10:30:15.123456
Status Code: 522
Error: Connection timeout

The website appears to be unreachable. Please investigate immediately.
```

### Recovery Alert
When the site comes back online, the message continues in the same thread:
```
✅ Website Recovery Alert

Website: https://www.placementpreparation.io/blog/
Status: BACK UP
Time: 2024-01-15T10:30:45.654321
Status Code: 200
Response Time: 0.234s
Downtime Duration: 30.00 seconds

The website is now reachable again. Service has been restored.
```

### Periodic Alert
If a site remains down, periodic alerts are sent every 15 minutes (configurable):
```
⚠️ Website Still Down - Periodic Alert

Website: https://www.placementpreparation.io/blog/
Status: STILL DOWN
Time: 2024-01-15T10:45:15.123456
Status Code: 522
Error: Connection timeout
Downtime Duration: 900.00 seconds (15.0 minutes)

The website is still unreachable. This is a periodic reminder.
```

## Email Setup (Gmail Example)

1. Enable 2-factor authentication on your Gmail account
2. Generate an App Password:
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate a new app password for "Mail"
3. Use the app password in the configuration (not your regular password)

## Monitoring Output

The script provides real-time status updates for all monitored websites:

```
Starting website monitor for 3 websites:
  1. https://www.placementpreparation.io/blog/
  2. https://www.google.com
  3. https://www.github.com
Check interval: 1 second(s)
Notification method: WEBHOOK
Webhook enabled: True
Webhook configured: ✓
Press Ctrl+C to stop monitoring
----------------------------------------------------------------------
✅ 2024-01-15 10:30:00 - www.placementpreparation.io/blog/ is UP (Code: 200, Time: 0.234s)
✅ 2024-01-15 10:30:01 - www.google.com is UP (Code: 200, Time: 0.123s)
✅ 2024-01-15 10:30:02 - www.github.com is UP (Code: 200, Time: 0.456s)
🚨 2024-01-15 10:30:15 - www.placementpreparation.io/blog/ is DOWN! Code: 522
✅ Alert sent to Google Chat webhook for https://www.placementpreparation.io/blog/
✅ 2024-01-15 10:30:16 - www.google.com is UP (Code: 200, Time: 0.145s)
🚨 2024-01-15 10:30:16 - www.placementpreparation.io/blog/ Still DOWN (Down for 0.1 min)
[... more status checks ...]
🚨 2024-01-15 10:44:16 - www.placementpreparation.io/blog/ Still DOWN (Down for 14.0 min)
⚠️ 2024-01-15 10:45:16 - www.placementpreparation.io/blog/ Still DOWN (Down for 15.0 min) - SENDING PERIODIC ALERT
✅ Periodic alert sent to Google Chat webhook for www.placementpreparation.io/blog/
🚨 2024-01-15 10:46:16 - www.placementpreparation.io/blog/ Still DOWN (Down for 16.0 min)
✅ 2024-01-15 10:50:30 - www.placementpreparation.io/blog/ is UP! (Down for 20.25 min)
✅ Recovery alert sent to Google Chat webhook for https://www.placementpreparation.io/blog/
```

## Email Alerts (Alternative to Google Chat)

### Down Alert
When the site goes down, you'll receive an email with:
- Website URL
- Time of detection
- Status code or error message
- Immediate action needed

### Recovery Alert
When the site comes back online:
- Website URL
- Recovery time
- Total downtime duration
- Confirmation that service is restored

## GitHub Actions Limitations

- GitHub Actions has a 6-hour job timeout
- The workflow runs every 5 minutes to restart if stopped
- For continuous monitoring beyond 6 hours, consider:
  - Running on a VPS/dedicated server
  - Using a serverless function with a cron job
  - Setting up a systemd service on Linux

## Alternative Deployment Options

### VPS Deployment
For continuous monitoring without timeouts:

```bash
# Create a systemd service
sudo nano /etc/systemd/system/website-monitor.service
```

```ini
[Unit]
Description=Website Monitor
After=network.target

[Service]
ExecStart=/usr/bin/python3 /path/to/watch-site/monitor.py
WorkingDirectory=/path/to/watch-site
Restart=always
User=your-user

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start the service
sudo systemctl enable website-monitor
sudo systemctl start website-monitor
```

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "monitor.py"]
```

## Troubleshooting

### Common Issues

1. **Email not sending**: Check SMTP settings and app password
2. **False positives**: Adjust timeout value in config
3. **GitHub Actions timeout**: Normal behavior due to platform limits
4. **Import errors**: Ensure all dependencies are installed

### Logs

The script outputs detailed logging including:
- Timestamps for all checks
- Response times
- Error messages
- Downtime tracking

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

MIT License - feel free to use and modify for your monitoring needs.