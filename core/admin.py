from django.contrib import admin
from .models import Content

@admin.register(Content)
class ContentAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'is_public', 'created_at', 'updated_at', 'word_count')
    list_filter = ('is_public', 'created_at', 'author', 'author__groups')
    search_fields = ('title', 'body', 'author__username')
    readonly_fields = ('created_at', 'updated_at', 'word_count')
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Content Information', {
            'fields': ('title', 'body', 'author')
        }),
        ('Visibility', {
            'fields': ('is_public',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Statistics', {
            'fields': ('word_count',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Show all content to admins"""
        return super().get_queryset(request)
    
    def save_model(self, request, obj, form, change):
        """Set author if not set"""
        if not change:  # Only for new objects
            obj.author = request.user
        super().save_model(request, obj, form, change)
