from django.db import models


class LoginFailure(models.Model):
    username = models.CharField(max_length=150, db_index=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.username} at {self.created:%Y-%m-%d %H:%M}"


class HandTranslation(models.Model):
    model = models.CharField(max_length=60)
    object_id = models.PositiveIntegerField()
    field = models.CharField(max_length=60)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["model", "object_id", "field"], name="hand_translation_once")]

    def __str__(self):
        return f"{self.model} {self.object_id}: {self.field}"


class PublishSnapshot(models.Model):
    log = models.OneToOneField("site_content.PublishLog", on_delete=models.CASCADE, related_name="snapshot")
    content = models.JSONField()

    class Meta:
        ordering = ["-log__created_at", "-pk"]

    def __str__(self):
        return f"Content published at {self.log.created_at:%Y-%m-%d %H:%M}"
