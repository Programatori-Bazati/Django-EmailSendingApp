import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from django.core.mail import send_mail
from django.conf import settings
from ..models import TemporaryEmailAccount, SentEmail
import logging

logger = logging.getLogger(__name__)

class EmailSender:
    
    @staticmethod
    def send_with_temporary_account(
        to_email: str,
        subject: str,
        body: str,
        from_name: str = "",
        temp_account: TemporaryEmailAccount = None
    ) -> SentEmail:
        """
        Send email using a temporary account
        """
        sent_email = SentEmail.objects.create(
            temporary_account=temp_account,
            to_email=to_email,
            subject=subject,
            body=body
        )
        
        try:
            if temp_account:
                # Send using temporary account SMTP
                success = EmailSender._send_via_smtp(
                    smtp_server=temp_account.smtp_server,
                    smtp_port=temp_account.smtp_port,
                    username=temp_account.email,
                    password=temp_account.password,
                    use_tls=temp_account.use_tls,
                    from_email=temp_account.email,
                    to_email=to_email,
                    subject=subject,
                    body=body,
                    from_name=from_name
                )
            else:
                # Fallback to Django's default email
                success = EmailSender._send_via_django(
                    to_email=to_email,
                    subject=subject,
                    body=body
                )
            
            sent_email.success = success
            sent_email.save()
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            sent_email.success = False
            sent_email.error_message = str(e)
            sent_email.save()
        
        return sent_email
    
    @staticmethod
    def _send_via_smtp(
        smtp_server: str,
        smtp_port: int,
        username: str,
        password: str,
        use_tls: bool,
        from_email: str,
        to_email: str,
        subject: str,
        body: str,
        from_name: str = ""
    ) -> bool:
        """Send email directly via SMTP"""
        try:
            # Create message
            msg = MIMEMultipart()
            display_name = from_name or from_email
            msg['From'] = f"{display_name} <{from_email}>"
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Attach body
            msg.attach(MIMEText(body, 'plain'))
            
            # Connect to server and send
            if use_tls:
                server = smtplib.SMTP(smtp_server, smtp_port)
                server.starttls()
            else:
                server = smtplib.SMTP(smtp_server, smtp_port)
            
            server.login(username, password)
            server.send_message(msg)
            server.quit()
            
            return True
            
        except Exception as e:
            logger.error(f"SMTP send failed: {e}")
            return False
    
    @staticmethod
    def _send_via_django(to_email: str, subject: str, body: str) -> bool:
        """Send using Django's email backend"""
        try:
            send_mail(
                subject=subject,
                message=body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[to_email],
                fail_silently=False,
            )
            return True
        except Exception as e:
            logger.error(f"Django send failed: {e}")
            return False