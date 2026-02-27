from rest_framework import permissions
from django.conf import settings

class HasAPIKey(permissions.BasePermission):
    """
    Custom permission to only allow requests with a valid X-API-KEY header.
    """
    def has_permission(self, request, view):
        api_key = request.headers.get('X-API-KEY')
        return api_key == settings.SIGN_LANGUAGE_API_KEY
