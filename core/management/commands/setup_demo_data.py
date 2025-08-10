from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from core.models import Content
from django.utils import timezone
from datetime import timedelta

class Command(BaseCommand):
    help = 'Set up demo data for the RBAC application'

    def handle(self, *args, **options):
        self.stdout.write('Setting up demo data...')
        
        # Create groups if they don't exist
        admin_group, _ = Group.objects.get_or_create(name='Admin')
        editor_group, _ = Group.objects.get_or_create(name='Editor')
        viewer_group, _ = Group.objects.get_or_create(name='Viewer')
        
        # Create or update users
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('adminpass')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Created admin user'))
        
        editor_user, created = User.objects.get_or_create(
            username='editor',
            defaults={'email': 'editor@example.com'}
        )
        if created:
            editor_user.set_password('editorpass')
            editor_user.save()
            self.stdout.write(self.style.SUCCESS('Created editor user'))
        
        viewer_user, created = User.objects.get_or_create(
            username='viewer',
            defaults={'email': 'viewer@example.com'}
        )
        if created:
            viewer_user.set_password('viewerpass')
            viewer_user.save()
            self.stdout.write(self.style.SUCCESS('Created viewer user'))
        
        # Assign users to groups
        admin_user.groups.clear()
        admin_user.groups.add(admin_group)
        
        editor_user.groups.clear()
        editor_user.groups.add(editor_group)
        
        viewer_user.groups.clear()
        viewer_user.groups.add(viewer_group)
        
        # Create demo content
        demo_content = [
            {
                'title': 'Welcome to RBAC System',
                'body': 'This is a demonstration of Role-Based Access Control in a web application. This content is public and visible to all users including viewers.',
                'author': admin_user,
                'is_public': True,
                'created_at': timezone.now() - timedelta(days=5)
            },
            {
                'title': 'Admin Guidelines',
                'body': 'As an administrator, you have full access to all features including user management, content creation, editing, and deletion. You can manage user roles and access the admin panel.',
                'author': admin_user,
                'is_public': False,
                'created_at': timezone.now() - timedelta(days=3)
            },
            {
                'title': 'Editor Workflow',
                'body': 'Editors can create and edit content, but cannot delete content or manage users. They can see all content (both public and private) and edit their own content.',
                'author': editor_user,
                'is_public': True,
                'created_at': timezone.now() - timedelta(days=2)
            },
            {
                'title': 'Viewer Permissions',
                'body': 'Viewers have the most restricted access. They can only view public content and cannot create, edit, or delete any content. They also cannot access the admin panel.',
                'author': editor_user,
                'is_public': True,
                'created_at': timezone.now() - timedelta(days=1)
            },
            {
                'title': 'Security Best Practices',
                'body': 'This system demonstrates proper RBAC implementation with role-based permissions, content visibility controls, and secure access management. All actions are validated and logged.',
                'author': admin_user,
                'is_public': True,
                'created_at': timezone.now() - timedelta(hours=6)
            },
            {
                'title': 'Content Management Tips',
                'body': 'When creating content, remember to set appropriate visibility. Public content is visible to all users, while private content is only visible to editors and admins. Use descriptive titles and meaningful content.',
                'author': editor_user,
                'is_public': False,
                'created_at': timezone.now() - timedelta(hours=2)
            }
        ]
        
        # Create content if it doesn't exist
        for content_data in demo_content:
            content, created = Content.objects.get_or_create(
                title=content_data['title'],
                defaults=content_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created content: {content.title}'))
        
        self.stdout.write(self.style.SUCCESS('Demo data setup completed successfully!'))
        self.stdout.write('\nLogin credentials:')
        self.stdout.write('- Admin: admin / adminpass')
        self.stdout.write('- Editor: editor / editorpass')
        self.stdout.write('- Viewer: viewer / viewerpass')
