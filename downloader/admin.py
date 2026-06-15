from django.contrib import admin
from .models import DownloadRecord


@admin.register(DownloadRecord)
class DownloadRecordAdmin(admin.ModelAdmin):
    list_display = ('url', 'title', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('url', 'title', 'final_path', 'error_message')
    readonly_fields = ('created_at',)
