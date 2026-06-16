from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.contrib import messages
from .models import ReviewSession
import json
import re

def get_fatigue_level(minutes):
    if minutes >= 60:
        return {'level': 'danger', 'message': 'Critical fatigue! Stop reviewing!', 'color': 'red', 'icon': '⛔'}
    elif minutes >= 45:
        return {'level': 'warning', 'message': 'High fatigue. Take a 15-min break.', 'color': 'orange', 'icon': '⚠️'}
    elif minutes >= 25:
        return {'level': 'info', 'message': 'Eye strain risk. Take a 5-min break.', 'color': 'yellow', 'icon': '👁️'}
    else:
        return {'level': 'success', 'message': 'Keep going!', 'color': 'green', 'icon': '✅'}

@login_required
def dashboard(request):
    today = timezone.now().date()
    today_sessions = ReviewSession.objects.filter(
        user=request.user,
        start_time__date=today
    )
    
    total_minutes = sum(s.duration_minutes for s in today_sessions)
    active_session = today_sessions.filter(end_time__isnull=True).first()
    
    # Calculate fatigue level
    if total_minutes >= 60:
        fatigue_icon = '⛔'
        fatigue_message = 'Critical fatigue! Stop reviewing!'
        fatigue_color = 'red'
    elif total_minutes >= 45:
        fatigue_icon = '⚠️'
        fatigue_message = 'High fatigue. Take a 15-min break.'
        fatigue_color = 'orange'
    elif total_minutes >= 25:
        fatigue_icon = '👁️'
        fatigue_message = 'Eye strain risk. Take a 5-min break.'
        fatigue_color = 'yellow'
    else:
        fatigue_icon = '✅'
        fatigue_message = 'Keep going! You\'re doing great.'
        fatigue_color = 'green'
    
    context = {
        'today_sessions': today_sessions,
        'total_minutes': total_minutes,
        'session_count': today_sessions.count(),
        'active_session': active_session,
        'fatigue_icon': fatigue_icon,
        'fatigue_message': fatigue_message,
        'fatigue_color': fatigue_color,
        'user': request.user,
    }
    return render(request, 'reviews/dashboard.html', context)

@login_required
def start_review(request):
    if request.method == 'POST':
        pr_url = request.POST.get('pr_url')
        
        match = re.search(r'github\.com/(.+)/(.+)/pull/(\d+)', pr_url)
        
        if match:
            repo_name = f"{match.group(1)}/{match.group(2)}"
            pr_number = int(match.group(3))
            
            session = ReviewSession.objects.create(
                user=request.user,
                pr_url=pr_url,
                repo_name=repo_name,
                pr_number=pr_number,
                start_time=timezone.now()
            )
            
            return redirect('review_detail', session_id=session.id)
        else:
            messages.error(request, 'Invalid GitHub PR URL')
            return redirect('dashboard')
    
    return render(request, 'reviews/start_review.html')

@login_required
def review_detail(request, session_id):
    session = get_object_or_404(ReviewSession, id=session_id, user=request.user)
    return render(request, 'reviews/review_detail.html', {'session': session})

@login_required
def track_time(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        session_id = data.get('session_id')
        action = data.get('action')
        
        session = get_object_or_404(ReviewSession, id=session_id, user=request.user)
        
        if action == 'complete':
            session.end_time = timezone.now()
            duration_seconds = int((session.end_time - session.start_time).total_seconds())
            duration_minutes = max(1, duration_seconds // 60)
            session.duration_minutes = duration_minutes
            session.save()
            return JsonResponse({'status': 'completed', 'duration': session.duration_minutes})
        
        elif action == 'heartbeat':
            current_duration = int((timezone.now() - session.start_time).total_seconds() / 60)
            
            warning = None
            if current_duration >= 60 and not session.fatigue_warning_shown:
                warning = 'CRITICAL: 60+ minutes! Stop reviewing!'
                session.fatigue_warning_shown = True
                session.save()
            elif current_duration >= 45:
                warning = 'WARNING: 45 minutes. Take a break!'
            elif current_duration >= 25:
                warning = 'TIP: 25 minutes. Rest your eyes!'
            
            return JsonResponse({
                'status': 'active',
                'duration': current_duration,
                'warning': warning,
            })
    
    return JsonResponse({'status': 'error'}, status=400)

@login_required
def review_history(request):
    sessions = ReviewSession.objects.filter(user=request.user).order_by('-start_time')
    return render(request, 'reviews/history.html', {'sessions': sessions})

# TEST VIEW - Add this to debug
@login_required
def test_sessions(request):
    sessions = ReviewSession.objects.filter(user=request.user)
    output = "<h1>Your Saved Sessions</h1>"
    output += f"<p>Total sessions found: {sessions.count()}</p>"
    output += "<ul>"
    for session in sessions:
        output += f"<li>ID: {session.id} - {session.repo_name} #{session.pr_number} - {session.duration_minutes} minutes - Started: {session.start_time}</li>"
    output += "</ul>"
    output += "<br><a href='/'>Back to Dashboard</a>"
    return HttpResponse(output)