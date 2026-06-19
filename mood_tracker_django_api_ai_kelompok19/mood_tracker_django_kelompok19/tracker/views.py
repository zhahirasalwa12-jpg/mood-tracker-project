import calendar as py_calendar
from datetime import date, timedelta

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from .models import AIInsight, Mood, MoodEntry, Song

MONTH_NAMES_ID = [
    "Januari",
    "Februari",
    "Maret",
    "April",
    "Mei",
    "Juni",
    "Juli",
    "Agustus",
    "September",
    "Oktober",
    "November",
    "Desember",
]
DAY_NAMES_ID = ["Min", "Sen", "Sel", "Rab", "Kam", "Jum", "Sab"]


def active_moods():
    return Mood.objects.filter(active=True).order_by("sort_order", "name")


def count_streak():
    """Menghitung berapa hari berturut-turut pengguna mencatat mood sampai hari ini."""
    streak = 0
    current_day = date.today()
    while MoodEntry.objects.filter(date=current_day).exists():
        streak += 1
        current_day -= timedelta(days=1)
    return streak


def log(request):
    today = date.today()
    today_entry = MoodEntry.objects.filter(date=today).select_related("mood").first()
    recent_entries = MoodEntry.objects.select_related("mood")[:5]
    return render(
        request,
        "tracker/log.html",
        {
            "moods": active_moods(),
            "today": today,
            "today_entry": today_entry,
            "recent_entries": recent_entries,
        },
    )


@require_POST
def save_mood(request):
    mood_slug = request.POST.get("mood_slug")
    note = request.POST.get("note", "").strip()
    entry_date = parse_date(request.POST.get("entry_date", "")) or date.today()

    mood = Mood.objects.filter(slug=mood_slug, active=True).first()
    if not mood:
        messages.error(request, "Pilih salah satu mood terlebih dahulu.")
        return redirect("log")

    MoodEntry.objects.update_or_create(
        date=entry_date,
        defaults={"mood": mood, "note": note},
    )
    messages.success(request, f"Mood {mood.name} untuk {entry_date.strftime('%d-%m-%Y')} berhasil disimpan.")
    return redirect(f"/music/?mood={mood.slug}")


def calendar_view(request):
    today = date.today()
    year = int(request.GET.get("year", today.year))
    month = int(request.GET.get("month", today.month))

    if month < 1 or month > 12:
        year, month = today.year, today.month

    if month == 1:
        prev_year, prev_month = year - 1, 12
    else:
        prev_year, prev_month = year, month - 1

    if month == 12:
        next_year, next_month = year + 1, 1
    else:
        next_year, next_month = year, month + 1

    entries = MoodEntry.objects.filter(date__year=year, date__month=month).select_related("mood")
    entry_by_day = {entry.date.day: entry for entry in entries}

    first_weekday, total_days = py_calendar.monthrange(year, month)  # Senin=0, Minggu=6
    first_weekday = (first_weekday + 1) % 7  # ubah agar Minggu=0

    weeks = []
    day_number = 1
    blanks = first_weekday
    while day_number <= total_days:
        week = []
        for _ in range(7):
            if blanks > 0:
                week.append(None)
                blanks -= 1
            elif day_number <= total_days:
                current_date = date(year, month, day_number)
                week.append(
                    {
                        "day": day_number,
                        "date": current_date,
                        "is_today": current_date == today,
                        "entry": entry_by_day.get(day_number),
                    }
                )
                day_number += 1
            else:
                week.append(None)
        weeks.append(week)

    return render(
        request,
        "tracker/calendar.html",
        {
            "weeks": weeks,
            "day_names": DAY_NAMES_ID,
            "month_name": MONTH_NAMES_ID[month - 1],
            "year": year,
            "month": month,
            "prev_year": prev_year,
            "prev_month": prev_month,
            "next_year": next_year,
            "next_month": next_month,
        },
    )


def stats(request):
    moods = list(active_moods().annotate(total_entries=Count("entries")))
    total_entries = MoodEntry.objects.count()
    max_count = max([mood.total_entries for mood in moods] or [1]) or 1

    bars = []
    for mood in moods:
        count = mood.total_entries
        bars.append(
            {
                "mood": mood,
                "count": count,
                "percent": round((count / max_count) * 100) if max_count else 0,
                "share": round((count / total_entries) * 100) if total_entries else 0,
            }
        )

    top_mood = max(moods, key=lambda item: item.total_entries) if total_entries and moods else None

    segments = []
    start = 0.0
    for item in bars:
        if item["count"] == 0 or total_entries == 0:
            continue
        end = start + (item["count"] / total_entries * 100)
        segments.append(f"{item['mood'].color} {start:.1f}% {end:.1f}%")
        start = end
    donut_gradient = f"conic-gradient({', '.join(segments)})" if segments else "#e9ecef"

    last_7_days = []
    max_daily = 1
    raw_days = []
    for i in range(6, -1, -1):
        current_date = date.today() - timedelta(days=i)
        count = MoodEntry.objects.filter(date=current_date).count()
        max_daily = max(max_daily, count)
        raw_days.append((current_date, count))
    for current_date, count in raw_days:
        last_7_days.append(
            {
                "label": current_date.strftime("%a"),
                "date": current_date.strftime("%d/%m"),
                "count": count,
                "height": max(8, round((count / max_daily) * 100)) if count else 8,
            }
        )

    return render(
        request,
        "tracker/stats.html",
        {
            "total_entries": total_entries,
            "streak": count_streak(),
            "top_mood": top_mood,
            "bars": bars,
            "donut_gradient": donut_gradient,
            "last_7_days": last_7_days,
        },
    )


def music(request):
    moods = active_moods()
    selected_slug = request.GET.get("mood", "all")
    selected_mood = Mood.objects.filter(slug=selected_slug, active=True).first()

    songs = Song.objects.filter(is_active=True).select_related("mood")
    if selected_mood:
        songs = songs.filter(mood=selected_mood)

    return render(
        request,
        "tracker/music.html",
        {
            "moods": moods,
            "selected_slug": selected_slug,
            "selected_mood": selected_mood,
            "songs": songs,
        },
    )


def ai_page(request):
    """Halaman frontend untuk mencoba AI Mood Insight.

    Halaman ini memakai fetch JavaScript ke endpoint /api/ai/mood-insight/,
    jadi fitur API dan AI terlihat jelas saat presentasi.
    """
    recent_insights = AIInsight.objects.select_related("mood")[:5]
    today_entry = MoodEntry.objects.filter(date=date.today()).select_related("mood").first()
    return render(
        request,
        "tracker/ai.html",
        {
            "moods": active_moods(),
            "today_entry": today_entry,
            "recent_insights": recent_insights,
        },
    )


def history(request):
    entries = MoodEntry.objects.select_related("mood")[:60]
    return render(request, "tracker/history.html", {"entries": entries})


@require_POST
def delete_entry(request, pk):
    entry = get_object_or_404(MoodEntry, pk=pk)
    entry.delete()
    messages.success(request, "Catatan mood berhasil dihapus.")
    return redirect("history")


@staff_member_required
def dashboard(request):
    total_entries = MoodEntry.objects.count()
    total_songs = Song.objects.filter(is_active=True).count()
    total_moods = Mood.objects.filter(active=True).count()
    total_ai = AIInsight.objects.count()
    recent_entries = MoodEntry.objects.select_related("mood")[:8]
    mood_counts = active_moods().annotate(total_entries=Count("entries"))
    return render(
        request,
        "tracker/dashboard.html",
        {
            "total_entries": total_entries,
            "total_songs": total_songs,
            "total_moods": total_moods,
            "total_ai": total_ai,
            "recent_entries": recent_entries,
            "mood_counts": mood_counts,
        },
    )
