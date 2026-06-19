from django.db import models


class Mood(models.Model):
    """Daftar mood yang tampil sebagai kartu/emoji di halaman Log."""

    slug = models.SlugField(unique=True, help_text="Contoh: happy, anxious, tired")
    name = models.CharField(max_length=50, help_text="Nama mood yang tampil ke pengguna")
    emoji = models.CharField(max_length=10, default="🙂")
    color = models.CharField(max_length=20, default="#9b5de5", help_text="Kode warna HEX")
    short_description = models.CharField(max_length=120, blank=True)
    advice = models.TextField(blank=True, help_text="Saran singkat setelah pengguna memilih mood ini")
    sort_order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "Mood"
        verbose_name_plural = "Mood"

    def __str__(self):
        return f"{self.emoji} {self.name}"


class MoodEntry(models.Model):
    """Catatan mood harian.

    Untuk aplikasi sederhana ini, satu tanggal hanya boleh memiliki satu mood.
    Jika pengguna menyimpan ulang di tanggal yang sama, data lama diperbarui.
    """

    date = models.DateField(unique=True)
    mood = models.ForeignKey(Mood, on_delete=models.PROTECT, related_name="entries")
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date"]
        verbose_name = "Catatan Mood"
        verbose_name_plural = "Catatan Mood"

    def __str__(self):
        return f"{self.date} - {self.mood.name}"


class Song(models.Model):
    """Rekomendasi musik berdasarkan mood.

    URL bisa diisi link YouTube/Spotify. Tidak memakai Spotify API agar aplikasi mudah dijalankan.
    """

    mood = models.ForeignKey(
        Mood,
        on_delete=models.SET_NULL,
        related_name="songs",
        null=True,
        blank=True,
        help_text="Kosongkan jika lagu berlaku untuk semua mood",
    )
    title = models.CharField(max_length=120)
    artist = models.CharField(max_length=120, blank=True)
    duration = models.CharField(max_length=12, blank=True)
    url = models.URLField(blank=True, help_text="Link YouTube/Spotify/lainnya")
    note = models.CharField(max_length=160, blank=True, help_text="Alasan lagu ini direkomendasikan")
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "title"]
        verbose_name = "Rekomendasi Musik"
        verbose_name_plural = "Rekomendasi Musik"

    def __str__(self):
        return f"{self.title} - {self.artist}" if self.artist else self.title


class AIInsight(models.Model):
    """Riwayat jawaban AI agar penggunaan DeepSeek bisa dibuktikan di admin.

    Data ini juga berguna saat presentasi karena dosen bisa melihat bahwa fitur AI
    bukan hanya tampilan, tetapi benar-benar tersimpan di backend.
    """

    mood = models.ForeignKey(
        Mood,
        on_delete=models.SET_NULL,
        related_name="ai_insights",
        null=True,
        blank=True,
    )
    note = models.TextField(blank=True, help_text="Catatan pengguna saat meminta insight AI")
    user_prompt = models.TextField(blank=True)
    ai_response = models.TextField()
    provider = models.CharField(max_length=40, default="deepseek")
    model_name = models.CharField(max_length=80, blank=True)
    is_fallback = models.BooleanField(default=False, help_text="True jika token AI belum dipasang atau API gagal")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Riwayat AI"
        verbose_name_plural = "Riwayat AI"

    def __str__(self):
        mood_name = self.mood.name if self.mood else "Tanpa mood"
        return f"{mood_name} - {self.created_at:%d-%m-%Y %H:%M}"
