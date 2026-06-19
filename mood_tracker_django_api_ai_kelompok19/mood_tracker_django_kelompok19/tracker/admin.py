from django.contrib import admin
from .models import AIInsight, Mood, MoodEntry, Song


@admin.register(Mood)
class MoodAdmin(admin.ModelAdmin):
    list_display = ("emoji", "name", "slug", "color", "sort_order", "active")
    list_editable = ("sort_order", "active")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(MoodEntry)
class MoodEntryAdmin(admin.ModelAdmin):
    list_display = ("date", "mood", "short_note", "created_at", "updated_at")
    list_filter = ("mood", "date")
    search_fields = ("note", "mood__name")
    date_hierarchy = "date"

    def short_note(self, obj):
        return (obj.note[:60] + "...") if len(obj.note) > 60 else obj.note

    short_note.short_description = "Catatan"


@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ("title", "artist", "mood", "duration", "sort_order", "is_active")
    list_filter = ("mood", "is_active")
    list_editable = ("sort_order", "is_active")
    search_fields = ("title", "artist", "note")


@admin.register(AIInsight)
class AIInsightAdmin(admin.ModelAdmin):
    list_display = ("created_at", "mood", "provider", "model_name", "is_fallback", "short_response")
    list_filter = ("provider", "model_name", "is_fallback", "created_at")
    search_fields = ("note", "user_prompt", "ai_response", "mood__name")
    readonly_fields = ("created_at",)

    def short_response(self, obj):
        return (obj.ai_response[:70] + "...") if len(obj.ai_response) > 70 else obj.ai_response

    short_response.short_description = "Jawaban AI"


admin.site.site_header = "Admin Mood Tracker"
admin.site.site_title = "Mood Tracker"
admin.site.index_title = "Panel Pengelolaan Data"
