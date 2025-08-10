from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator
from django.utils import timezone

# Create your models here.

class Content(models.Model):
    title = models.CharField(
        max_length=200,
        validators=[MinLengthValidator(3, "Title must be at least 3 characters long.")]
    )
    body = models.TextField(
        validators=[MinLengthValidator(10, "Content must be at least 10 characters long.")]
    )
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contents')
    is_public = models.BooleanField(default=True, help_text="Public content is visible to all users")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Content'
        verbose_name_plural = 'Contents'

    def __str__(self):
        return f"{self.title} by {self.author.username}"

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('home')

    @property
    def is_recent(self):
        """Check if content was created in the last 7 days"""
        return (timezone.now() - self.created_at).days <= 7

    @property
    def word_count(self):
        """Return the number of words in the content"""
        return len(self.body.split())

    def can_edit(self, user):
        """Check if a user can edit this content"""
        return user == self.author or user.groups.filter(name='Admin').exists()

    def can_delete(self, user):
        """Check if a user can delete this content"""
        return user.groups.filter(name='Admin').exists()
