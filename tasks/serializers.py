from rest_framework import serializers
from .models import Project, Task, Note

class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = ['id', 'task', 'content', 'created_at']

class TaskSerializer(serializers.ModelSerializer):
    notes_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Task
        fields = ['id', 'project', 'title', 'description', 'priority', 'status', 'created_at', 'notes_count']
    
    def get_notes_count(self, obj):
        return obj.notes.count()

class ProjectSerializer(serializers.ModelSerializer):
    tasks_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Project
        fields = ['id', 'name', 'description', 'status', 'created_at', 'tasks_count']
    
    def get_tasks_count(self, obj):
        return obj.tasks.count()