import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from ..core.config import settings

def send_email_notification(to_email: str, subject: str, body: str):
 try:
     msg = MIMEMultipart()
     msg['From'] = settings.SMTP_USER
     msg['To'] = to_email
     msg['Subject'] = subject
     msg.attach(MIMEText(body, 'plain'))
     server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
     server.starttls()
     server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
     server.send_message(msg)
     server.quit()
 except Exception as e:
     print(f"Email error: {e}")