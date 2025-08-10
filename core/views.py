from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Content
from django.contrib.auth.models import User, Group

@login_required
def home(request):
    """Home view with content filtering based on user role"""
    # Get search query
    search_query = request.GET.get('search', '')
    
    # Filter content based on user role
    if request.user.groups.filter(name='Viewer').exists():
        # Viewers can only see public content
        contents = Content.objects.filter(is_public=True)
    else:
        # Admins and Editors can see all content
        contents = Content.objects.all()
    
    # Apply search filter if query exists
    if search_query:
        contents = contents.filter(
            Q(title__icontains=search_query) | 
            Q(body__icontains=search_query) |
            Q(author__username__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(contents, 9)  # 9 items per page (3x3 grid)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'contents': page_obj,
        'search_query': search_query,
        'total_contents': contents.count(),
        'user_role': request.user.groups.first().name if request.user.groups.exists() else 'No Role'
    }
    return render(request, 'home.html', context)

@login_required
def create_content(request):
    """Create new content - only Editors and Admins"""
    if not (request.user.groups.filter(name='Editor').exists() or 
            request.user.groups.filter(name='Admin').exists()):
        messages.error(request, 'You do not have permission to create content.')
        return redirect('home')
    
    if request.method == 'POST':
        try:
            title = request.POST.get('title', '').strip()
            body = request.POST.get('body', '').strip()
            is_public = 'is_public' in request.POST
            
            # Validation
            if not title or len(title) < 3:
                messages.error(request, 'Title must be at least 3 characters long.')
                return render(request, 'content_form.html', {
                    'action': 'Create',
                    'title': title,
                    'body': body,
                    'is_public': is_public
                })
            
            if not body or len(body) < 10:
                messages.error(request, 'Content must be at least 10 characters long.')
                return render(request, 'content_form.html', {
                    'action': 'Create',
                    'title': title,
                    'body': body,
                    'is_public': is_public
                })
            
            # Create content
            content = Content.objects.create(
                title=title,
                body=body,
                author=request.user,
                is_public=is_public
            )
            
            messages.success(request, f'Content "{content.title}" created successfully.')
            return redirect('home')
            
        except Exception as e:
            messages.error(request, f'Error creating content: {str(e)}')
            return render(request, 'content_form.html', {'action': 'Create'})
    
    return render(request, 'content_form.html', {'action': 'Create'})

@login_required
def edit_content(request, pk):
    """Edit existing content - only author or Admin"""
    try:
        content = get_object_or_404(Content, pk=pk)
        
        if not content.can_edit(request.user):
            messages.error(request, 'You do not have permission to edit this content.')
            return redirect('home')
        
        if request.method == 'POST':
            try:
                title = request.POST.get('title', '').strip()
                body = request.POST.get('body', '').strip()
                is_public = 'is_public' in request.POST
                
                # Validation
                if not title or len(title) < 3:
                    messages.error(request, 'Title must be at least 3 characters long.')
                    return render(request, 'content_form.html', {
                        'action': 'Edit',
                        'content': content,
                        'title': title,
                        'body': body,
                        'is_public': is_public
                    })
                
                if not body or len(body) < 10:
                    messages.error(request, 'Content must be at least 10 characters long.')
                    return render(request, 'content_form.html', {
                        'action': 'Edit',
                        'content': content,
                        'title': title,
                        'body': body,
                        'is_public': is_public
                    })
                
                # Update content
                content.title = title
                content.body = body
                content.is_public = is_public
                content.save()
                
                messages.success(request, f'Content "{content.title}" updated successfully.')
                return redirect('home')
                
            except Exception as e:
                messages.error(request, f'Error updating content: {str(e)}')
        
        return render(request, 'content_form.html', {'action': 'Edit', 'content': content})
        
    except Http404:
        messages.error(request, 'Content not found.')
        return redirect('home')

@login_required
def delete_content(request, pk):
    """Delete content - only Admin"""
    try:
        content = get_object_or_404(Content, pk=pk)
        
        if not content.can_delete(request.user):
            messages.error(request, 'You do not have permission to delete content.')
            return redirect('home')
        
        if request.method == 'POST':
            try:
                title = content.title
                content.delete()
                messages.success(request, f'Content "{title}" deleted successfully.')
                return redirect('home')
            except Exception as e:
                messages.error(request, f'Error deleting content: {str(e)}')
        
        return render(request, 'delete_confirm.html', {'content': content})
        
    except Http404:
        messages.error(request, 'Content not found.')
        return redirect('home')

@login_required
def admin_panel(request):
    """Admin panel for user management - only Admin"""
    print(f"Admin Panel View Called - User: {request.user.username}")
    print(f"User Groups: {[g.name for g in request.user.groups.all()]}")
    
    if not request.user.groups.filter(name='Admin').exists():
        print("User does not have Admin permission")
        messages.error(request, 'You do not have permission to access the admin panel.')
        return redirect('home')
    
    print("User has Admin permission, proceeding...")
    
    try:
        users = User.objects.all().order_by('username')
        groups = Group.objects.all().order_by('name')
        
        print(f"Found {users.count()} users and {groups.count()} groups")
        
        if request.method == 'POST':
            try:
                # Handle user creation
                if 'create_user' in request.POST:
                    username = request.POST.get('username', '').strip()
                    email = request.POST.get('email', '').strip()
                    password = request.POST.get('password', '').strip()
                    selected_groups = request.POST.getlist('user_groups')
                    
                    # Validation
                    if not username or len(username) < 3:
                        messages.error(request, 'Username must be at least 3 characters long.')
                        return redirect('admin_panel')
                    
                    if not email or '@' not in email:
                        messages.error(request, 'Please enter a valid email address.')
                        return redirect('admin_panel')
                    
                    if not password or len(password) < 6:
                        messages.error(request, 'Password must be at least 6 characters long.')
                        return redirect('admin_panel')
                    
                    # Check if username already exists
                    if User.objects.filter(username=username).exists():
                        messages.error(request, f'Username "{username}" already exists.')
                        return redirect('admin_panel')
                    
                    # Check if email already exists
                    if User.objects.filter(email=email).exists():
                        messages.error(request, f'Email "{email}" is already registered.')
                        return redirect('admin_panel')
                    
                    # Create user
                    new_user = User.objects.create_user(
                        username=username,
                        email=email,
                        password=password
                    )
                    
                    # Assign groups
                    for group_name in selected_groups:
                        try:
                            group = Group.objects.get(name=group_name)
                            new_user.groups.add(group)
                        except Group.DoesNotExist:
                            pass
                    
                    messages.success(request, f'User "{username}" created successfully with {len(selected_groups)} role(s).')
                    return redirect('admin_panel')
                
                # Handle role management
                elif 'manage_roles' in request.POST:
                    user_id = request.POST.get('user_id')
                    group_name = request.POST.get('group')
                    
                    if not user_id or not group_name:
                        messages.error(request, 'Missing user or group information.')
                        return redirect('admin_panel')
                    
                    user = get_object_or_404(User, id=user_id)
                    group = get_object_or_404(Group, name=group_name)
                    
                    if 'add' in request.POST:
                        user.groups.add(group)
                        messages.success(request, f'Added {user.username} to {group.name} group.')
                    elif 'remove' in request.POST:
                        user.groups.remove(group)
                        messages.success(request, f'Removed {user.username} from {group.name} group.')
                    
                    return redirect('admin_panel')
                
                # Handle user deletion
                elif 'delete_user' in request.POST:
                    user_id = request.POST.get('user_id')
                    user = get_object_or_404(User, id=user_id)
                    
                    # Prevent admin from deleting themselves
                    if user == request.user:
                        messages.error(request, 'You cannot delete your own account.')
                        return redirect('admin_panel')
                    
                    # Prevent deletion of superuser
                    if user.is_superuser:
                        messages.error(request, 'Cannot delete superuser accounts.')
                        return redirect('admin_panel')
                    
                    username = user.username
                    user.delete()
                    messages.success(request, f'User "{username}" deleted successfully.')
                    return redirect('admin_panel')
                
            except Exception as e:
                messages.error(request, f'Error processing request: {str(e)}')
        
        # Get statistics
        from django.utils import timezone
        from datetime import timedelta
        
        # Calculate recent content (last 7 days)
        seven_days_ago = timezone.now() - timedelta(days=7)
        recent_content_count = Content.objects.filter(created_at__gte=seven_days_ago).count()
        
        stats = {
            'total_users': users.count(),
            'total_groups': groups.count(),
            'total_content': Content.objects.count(),
            'public_content': Content.objects.filter(is_public=True).count(),
            'recent_content': recent_content_count,
        }
        
        context = {
            'users': users, 
            'groups': groups,
            'stats': stats,
            'page_title': 'Admin Panel - User Management',
            'debug': True  # Enable debug mode temporarily
        }
        
        # Debug: Print context to console
        print(f"Admin Panel Context: {context}")
        print(f"Template: admin_panel.html")
        print(f"Rendering admin_panel.html template...")
        
        return render(request, 'admin_panel.html', context)
        
    except Exception as e:
        print(f"Error in admin_panel view: {str(e)}")
        messages.error(request, f'Error loading admin panel: {str(e)}')
        return redirect('home')
