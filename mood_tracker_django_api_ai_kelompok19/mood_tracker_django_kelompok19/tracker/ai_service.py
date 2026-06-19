"""Service kecil untuk menghubungkan Django dengan DeepSeek AI.

File ini sengaja dipisah dari views.py agar pemula mudah memahami pembagian kerja:
- views.py/api.py menerima request dari pengguna
- ai_service.py khusus mengurus komunikasi ke DeepSeek
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import requests
from django.conf import settings

from .models import Mood, MoodEntry


@dataclass
class AIResult:
    text: str
    provider: str
    model_name: str
    is_fallback: bool
    error: str = ""


def _recent_summary(entries: Iterable[MoodEntry]) -> str:
    lines = []
    for entry in entries:
        note = (entry.note or "tanpa catatan").strip()
        lines.append(f"- {entry.date:%d-%m-%Y}: {entry.mood.name} ({note[:100]})")
    return "\n".join(lines) if lines else "Belum ada riwayat mood."


def _contains_risk_words(text: str) -> bool:
    text = (text or "").lower()
    risk_words = [
        "bunuh diri",
        "mengakhiri hidup",
        "ingin mati",
        "mati saja",
        "self harm",
        "menyakiti diri",
        "melukai diri",
    ]
    return any(word in text for word in risk_words)


def fallback_insight(mood: Mood | None, note: str = "") -> str:
    """Jawaban cadangan jika token DeepSeek belum dipasang atau API gagal.

    Tujuannya agar aplikasi tetap bisa didemokan meskipun belum punya token.
    """
    mood_name = mood.name if mood else "mood yang kamu pilih"

    if _contains_risk_words(note):
        return (
            "Saya menangkap catatan ini berisi tanda bahaya. Aplikasi ini bukan pengganti bantuan profesional. "
            "Segera hubungi orang tepercaya, keluarga, guru BK, atau layanan darurat setempat. "
            "Untuk saat ini, jauhkan benda yang dapat membahayakan diri, jangan sendirian, dan minta seseorang menemani."
        )

    base = {
        "amazing": "Pertahankan energi positif ini dengan aktivitas ringan yang membuatmu bersyukur.",
        "happy": "Bagus, nikmati momen bahagia ini dan catat hal yang membuatmu senang agar polanya terlihat.",
        "good": "Hari yang baik bisa menjadi kesempatan untuk menyelesaikan tugas kecil secara pelan-pelan.",
        "okay": "Mood yang biasa saja tetap valid. Coba istirahat sebentar dan lakukan satu hal kecil yang menenangkan.",
        "bad": "Tidak apa-apa merasa kurang baik. Ambil jeda, tarik napas, dan lakukan aktivitas sederhana yang aman.",
        "anxious": "Saat cemas, coba tulis hal yang bisa dikendalikan dan hal yang belum perlu dipikirkan sekarang.",
        "tired": "Tubuh mungkin butuh jeda. Minum air, rapikan jadwal, dan prioritaskan istirahat.",
        "energetic": "Energi tinggi bisa diarahkan ke olahraga ringan, belajar, atau tugas yang sempat tertunda.",
        "angry": "Saat marah, beri jarak dulu dari pemicu, tarik napas, lalu tulis penyebabnya sebelum mengambil keputusan.",
    }
    advice = base.get(getattr(mood, "slug", ""), "Coba tulis penyebab mood ini dan satu langkah kecil yang bisa kamu lakukan hari ini.")
    return (
        f"Insight sementara untuk mood {mood_name}: {advice} "
        "Rekomendasi: dengarkan musik yang sesuai, lakukan jeda 5 menit, dan catat kembali perasaanmu nanti. "
        "Catatan: ini jawaban cadangan karena token DeepSeek belum dipasang atau API sedang gagal."
    )


def build_prompt(mood: Mood | None, note: str, recent_entries: Iterable[MoodEntry]) -> str:
    mood_name = mood.name if mood else "belum dipilih"
    mood_advice = mood.advice if mood else ""
    recent = _recent_summary(recent_entries)
    return f"""Mood pengguna hari ini: {mood_name}
Catatan pengguna: {note or 'Tidak ada catatan tambahan.'}
Saran bawaan dari database: {mood_advice or '-'}

Riwayat mood terbaru:
{recent}

Tugasmu: berikan insight singkat dalam bahasa Indonesia yang ramah untuk aplikasi mood tracker.
Format jawaban maksimal 5 poin pendek:
1. Validasi perasaan pengguna
2. Kemungkinan pola ringan dari data
3. Saran aktivitas self-care sederhana
4. Rekomendasi jenis musik/suasana musik
5. Pengingat bahwa ini bukan diagnosis medis
"""


def generate_mood_insight(mood: Mood | None, note: str, recent_entries: Iterable[MoodEntry]) -> AIResult:
    prompt = build_prompt(mood, note, recent_entries)
    api_key = getattr(settings, "DEEPSEEK_API_KEY", "")
    model_name = getattr(settings, "DEEPSEEK_MODEL", "deepseek-v4-flash")

    if not api_key:
        return AIResult(
            text=fallback_insight(mood, note),
            provider="fallback",
            model_name="rule-based",
            is_fallback=True,
            error="DEEPSEEK_API_KEY belum diisi.",
        )

    system_prompt = (
        "Kamu adalah asisten AI untuk aplikasi Mood Tracker. "
        "Jawab dalam bahasa Indonesia yang empatik, singkat, aman, dan mudah dipahami siswa/pemula. "
        "Jangan memberi diagnosis medis, jangan mengklaim dapat menyembuhkan, dan jangan memberi instruksi berbahaya. "
        "Jika ada tanda bahaya menyakiti diri, arahkan pengguna untuk segera menghubungi orang tepercaya atau bantuan darurat."
    )

    payload = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "max_tokens": getattr(settings, "DEEPSEEK_MAX_TOKENS", 450),
    }

    thinking = getattr(settings, "DEEPSEEK_THINKING", "disabled")
    if thinking in {"enabled", "disabled"}:
        payload["thinking"] = {"type": thinking}

    base_url = getattr(settings, "DEEPSEEK_API_BASE_URL", "https://api.deepseek.com").rstrip("/")
    url = f"{base_url}/chat/completions"

    try:
        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=getattr(settings, "DEEPSEEK_TIMEOUT", 30),
        )
        response.raise_for_status()
        data = response.json()
        text = data["choices"][0]["message"]["content"].strip()
        if not text:
            raise ValueError("Respons DeepSeek kosong.")
        return AIResult(text=text, provider="deepseek", model_name=model_name, is_fallback=False)
    except Exception as exc:  # sengaja luas agar demo tidak berhenti total saat API bermasalah
        return AIResult(
            text=fallback_insight(mood, note),
            provider="fallback",
            model_name="rule-based",
            is_fallback=True,
            error=str(exc),
        )
