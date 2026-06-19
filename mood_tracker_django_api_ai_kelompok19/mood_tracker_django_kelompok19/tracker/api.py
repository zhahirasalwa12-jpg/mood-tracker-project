import json
from datetime import date

from django.http import JsonResponse
from django.utils.dateparse import parse_date
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods

from .ai_service import build_prompt, generate_mood_insight
from .models import AIInsight, Mood, MoodEntry, Song


def _read_json(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return None


def _mood_to_dict(mood):
    return {
        "id": mood.id,
        "slug": mood.slug,
        "name": mood.name,
        "emoji": mood.emoji,
        "color": mood.color,
        "short_description": mood.short_description,
        "advice": mood.advice,
        "sort_order": mood.sort_order,
        "active": mood.active,
    }


def _entry_to_dict(entry):
    return {
        "id": entry.id,
        "date": entry.date.isoformat(),
        "mood": _mood_to_dict(entry.mood),
        "note": entry.note,
        "created_at": entry.created_at.isoformat(),
        "updated_at": entry.updated_at.isoformat(),
    }


def _song_to_dict(song):
    return {
        "id": song.id,
        "title": song.title,
        "artist": song.artist,
        "duration": song.duration,
        "url": song.url,
        "note": song.note,
        "mood": _mood_to_dict(song.mood) if song.mood else None,
    }


@require_GET
def api_home(request):
    return JsonResponse(
        {
            "app": "Mood Tracker API",
            "version": "1.1",
            "endpoints": {
                "health": "/api/health/",
                "moods": "/api/moods/",
                "entries": "/api/entries/",
                "songs": "/api/songs/?mood=happy",
                "summary": "/api/summary/",
                "ai_mood_insight": "/api/ai/mood-insight/",
            },
        }
    )


@require_GET
def api_health(request):
    return JsonResponse({"status": "ok", "message": "Mood Tracker API aktif."})


@require_GET
def api_moods(request):
    moods = Mood.objects.filter(active=True).order_by("sort_order", "name")
    return JsonResponse({"results": [_mood_to_dict(mood) for mood in moods]})


@csrf_exempt
@require_http_methods(["GET", "POST"])
def api_entries(request):
    if request.method == "GET":
        entries = MoodEntry.objects.select_related("mood")[:60]
        return JsonResponse({"results": [_entry_to_dict(entry) for entry in entries]})

    data = _read_json(request)
    if data is None:
        return JsonResponse({"error": "Body harus JSON yang valid."}, status=400)

    mood_slug = data.get("mood_slug")
    note = (data.get("note") or "").strip()
    entry_date = parse_date(data.get("date", "")) or date.today()

    mood = Mood.objects.filter(slug=mood_slug, active=True).first()
    if not mood:
        return JsonResponse({"error": "Mood tidak ditemukan atau tidak aktif."}, status=404)

    entry, created = MoodEntry.objects.update_or_create(
        date=entry_date,
        defaults={"mood": mood, "note": note},
    )
    status_code = 201 if created else 200
    return JsonResponse({"created": created, "entry": _entry_to_dict(entry)}, status=status_code)


@require_GET
def api_songs(request):
    mood_slug = request.GET.get("mood")
    songs = Song.objects.filter(is_active=True).select_related("mood")
    if mood_slug:
        songs = songs.filter(mood__slug=mood_slug)
    return JsonResponse({"results": [_song_to_dict(song) for song in songs]})


@require_GET
def api_summary(request):
    total_entries = MoodEntry.objects.count()
    total_moods = Mood.objects.filter(active=True).count()
    total_songs = Song.objects.filter(is_active=True).count()
    total_ai = AIInsight.objects.count()
    return JsonResponse(
        {
            "total_entries": total_entries,
            "total_moods": total_moods,
            "total_songs": total_songs,
            "total_ai_insights": total_ai,
        }
    )


@csrf_exempt
@require_http_methods(["POST"])
def api_ai_mood_insight(request):
    data = _read_json(request)
    if data is None:
        return JsonResponse({"error": "Body harus JSON yang valid."}, status=400)

    mood_slug = data.get("mood_slug")
    note = (data.get("note") or "").strip()
    mood = Mood.objects.filter(slug=mood_slug, active=True).first()
    if not mood:
        return JsonResponse({"error": "Mood tidak ditemukan atau tidak aktif."}, status=404)

    recent_entries = list(MoodEntry.objects.select_related("mood")[:7])
    prompt = build_prompt(mood, note, recent_entries)
    result = generate_mood_insight(mood, note, recent_entries)

    insight = AIInsight.objects.create(
        mood=mood,
        note=note,
        user_prompt=prompt,
        ai_response=result.text,
        provider=result.provider,
        model_name=result.model_name,
        is_fallback=result.is_fallback,
    )

    return JsonResponse(
        {
            "id": insight.id,
            "mood": _mood_to_dict(mood),
            "ai_response": result.text,
            "provider": result.provider,
            "model_name": result.model_name,
            "is_fallback": result.is_fallback,
            "error": result.error,
            "created_at": insight.created_at.isoformat(),
        }
    )
