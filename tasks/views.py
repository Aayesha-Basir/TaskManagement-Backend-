from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count
from django.db.models.functions import TruncDate
from datetime import datetime, timedelta
from .models import Project, Task, Note
from .serializers import ProjectSerializer, TaskSerializer, NoteSerializer

class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Project.objects.filter(user=self.request.user).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Task.objects.filter(project__user=self.request.user).order_by('-created_at')
        project_id = self.request.query_params.get('project')
        if project_id:
            queryset = queryset.filter(project_id=project_id)
        return queryset

class NoteViewSet(viewsets.ModelViewSet):
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Note.objects.filter(task__project__user=self.request.user).order_by('-created_at')
        task_id = self.request.query_params.get('task')
        if task_id:
            queryset = queryset.filter(task_id=task_id)
        return queryset

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    user = request.user
    
    # Basic stats
    total_projects = Project.objects.filter(user=user).count()
    total_tasks = Task.objects.filter(project__user=user).count()
    completed_tasks = Task.objects.filter(project__user=user, status='completed').count()
    pending_tasks = Task.objects.filter(project__user=user, status='pending').count()
    in_progress_tasks = Task.objects.filter(project__user=user, status='in_progress').count()
    total_notes = Note.objects.filter(task__project__user=user).count()
    
    # Task status data for pie/bar chart
    task_status_data = [
        {'name': 'Pending', 'value': pending_tasks, 'color': '#FF6B6B'},
        {'name': 'In Progress', 'value': in_progress_tasks, 'color': '#FFE66D'},
        {'name': 'Completed', 'value': completed_tasks, 'color': '#4ECDC4'},
    ]
    
    # Project status data
    project_active = Project.objects.filter(user=user, status='active').count()
    project_completed = Project.objects.filter(user=user, status='completed').count()
    project_on_hold = Project.objects.filter(user=user, status='on_hold').count()
    
    project_status_data = [
        {'name': 'Active', 'value': project_active, 'color': '#667eea'},
        {'name': 'Completed', 'value': project_completed, 'color': '#4ECDC4'},
        {'name': 'On Hold', 'value': project_on_hold, 'color': '#FFE66D'},
    ]
    
    # Task priority data
    high_priority = Task.objects.filter(project__user=user, priority='high').count()
    medium_priority = Task.objects.filter(project__user=user, priority='medium').count()
    low_priority = Task.objects.filter(project__user=user, priority='low').count()
    
    priority_data = [
        {'name': 'High', 'value': high_priority, 'color': '#FF6B6B'},
        {'name': 'Medium', 'value': medium_priority, 'color': '#FFE66D'},
        {'name': 'Low', 'value': low_priority, 'color': '#4ECDC4'},
    ]
    
    # Weekly activity data (last 7 days)
    today = datetime.now().date()
    weekly_data = []
    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        tasks_count = Task.objects.filter(
            project__user=user,
            created_at__date=date
        ).count()
        notes_count = Note.objects.filter(
            task__project__user=user,
            created_at__date=date
        ).count()
        weekly_data.append({
            'day': date.strftime('%a'),
            'tasks': tasks_count,
            'notes': notes_count,
        })
    
    # Recent activities
    recent_tasks = Task.objects.filter(project__user=user).order_by('-created_at')[:5]
    recent_projects = Project.objects.filter(user=user).order_by('-created_at')[:3]
    
    recent_activities = []
    for task in recent_tasks:
        recent_activities.append({
            'type': 'task',
            'title': task.title,
            'status': task.status,
            'date': task.created_at.strftime('%Y-%m-%d %H:%M'),
        })
    
    return Response({
        'total_projects': total_projects,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'in_progress_tasks': in_progress_tasks,
        'total_notes': total_notes,
        'task_status_data': task_status_data,
        'project_status_data': project_status_data,
        'priority_data': priority_data,
        'weekly_data': weekly_data,
        'recent_activities': recent_activities,
        'completion_rate': round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 1),
    })