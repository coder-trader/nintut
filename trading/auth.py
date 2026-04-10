from ninja.security import APIKeyHeader
from django.contrib.auth.models import User
from django.db import models


class ApiKey(models.Model):
    key = models.CharField(max_length=255, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="api_keys")
    label = models.CharField(max_length=255, blank=True, null=True)
    created = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} - {self.key[:8]}"


class APIKeyAuth(APIKeyHeader):
    def authenticate(self, request, key):
        try:
            api_key = ApiKey.objects.select_related("user").get(key=key, is_active=True)
            return api_key.user
        except ApiKey.DoesNotExist:
            return None  # 401 Unauthorized
