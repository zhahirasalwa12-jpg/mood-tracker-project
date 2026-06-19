from django.urls import path
from . import api, views

urlpatterns = [
    path("", views.log, name="log"),
    path("save-mood/", views.save_mood, name="save_mood"),
    path("calendar/", views.calendar_view, name="calendar"),
    path("stats/", views.stats, name="stats"),
    path("music/", views.music, name="music"),
    path("ai/", views.ai_page, name="ai"),
    path("history/", views.history, name="history"),
    path("history/<int:pk>/delete/", views.delete_entry, name="delete_entry"),
    path("dashboard/", views.dashboard, name="dashboard"),

    # API JSON untuk kebutuhan tugas: bisa dites di browser/Postman/fetch JavaScript.
    path("api/", api.api_home, name="api_home"),
    path("api/health/", api.api_health, name="api_health"),
    path("api/moods/", api.api_moods, name="api_moods"),
    path("api/entries/", api.api_entries, name="api_entries"),
    path("api/songs/", api.api_songs, name="api_songs"),
    path("api/summary/", api.api_summary, name="api_summary"),
    path("api/ai/mood-insight/", api.api_ai_mood_insight, name="api_ai_mood_insight"),
]
