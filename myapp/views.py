from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views import View
from django.utils import timezone
from datetime import timedelta
import json
from .models import TemporaryEmailAccount
from .services.temporary_email_services import TempMailService
from .services.email_sender import EmailSender
from .models import SentEmail
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

@method_decorator(csrf_exempt, name='dispatch')
class CreateTempEmailView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            provider = data.get('provider', 'temp-mail')
            
            # Create temporary email
            temp_email_data = TempMailService.create_temp_email(provider)
            
            if not temp_email_data:
                return JsonResponse({'error': 'Failed to create temporary email'}, status=400)
            
            # Save to database
            temp_account = TemporaryEmailAccount.objects.create(
                email=temp_email_data['email'],
                password=temp_email_data.get('password', ''),
                smtp_server=temp_email_data['smtp_server'],
                smtp_port=temp_email_data['smtp_port'],
                use_tls=temp_email_data['use_tls'],
                expires_at=timezone.now() + timedelta(hours=24)
            )
            
            return JsonResponse({
                'id': str(temp_account.id),
                'email': temp_account.email,
                'expires_at': temp_account.expires_at.isoformat()
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

@method_decorator(csrf_exempt, name='dispatch')
class SendEmailView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            
            temp_account_id = data.get('temp_account_id')
            to_email = data.get('to_email')
            subject = data.get('subject')
            body = data.get('body')
            from_name = data.get('from_name', '')
            
            # Validate required fields
            if not all([to_email, subject, body]):
                return JsonResponse({'error': 'Missing required fields'}, status=400)
            
            # Get temporary account if provided
            temp_account = None
            if temp_account_id:
                try:
                    temp_account = TemporaryEmailAccount.objects.get(
                        id=temp_account_id,
                        is_active=True
                    )
                    if temp_account.is_expired():
                        return JsonResponse({'error': 'Temporary email has expired'}, status=400)
                except TemporaryEmailAccount.DoesNotExist:
                    return JsonResponse({'error': 'Temporary account not found'}, status=404)
            
            # Send email
            sent_email = EmailSender.send_with_temporary_account(
                to_email=to_email,
                subject=subject,
                body=body,
                from_name=from_name,
                temp_account=temp_account
            )
            
            return JsonResponse({
                'id': str(sent_email.id),
                'success': sent_email.success,
                'sent_at': sent_email.sent_at.isoformat(),
                'from_email': temp_account.email if temp_account else 'default'
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

@method_decorator(csrf_exempt, name='dispatch')
class EmailListView(View):
    def get(self, request):
        # List all sent emails
        sent_emails = SentEmail.objects.all().order_by('-sent_at')[:50]
        
        emails_data = []
        for email in sent_emails:
            emails_data.append({
                'id': str(email.id),
                'to': email.to_email,
                'subject': email.subject,
                'sent_at': email.sent_at.isoformat(),
                'success': email.success,
                'from_account': email.temporary_account.email if email.temporary_account else 'default'
            })
        
        return JsonResponse({'emails': emails_data})

def home(request):
    return render(request, 'home.html')

def email_sender(request):
    return render(request, 'email_sender.html')