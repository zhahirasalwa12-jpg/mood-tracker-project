# Generated manually for the Mood Tracker learning project.
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Mood",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slug", models.SlugField(help_text="Contoh: happy, anxious, tired", unique=True)),
                ("name", models.CharField(help_text="Nama mood yang tampil ke pengguna", max_length=50)),
                ("emoji", models.CharField(default="🙂", max_length=10)),
                ("color", models.CharField(default="#9b5de5", help_text="Kode warna HEX", max_length=20)),
                ("short_description", models.CharField(blank=True, max_length=120)),
                ("advice", models.TextField(blank=True, help_text="Saran singkat setelah pengguna memilih mood ini")),
                ("sort_order", models.PositiveIntegerField(default=0)),
                ("active", models.BooleanField(default=True)),
            ],
            options={"verbose_name": "Mood", "verbose_name_plural": "Mood", "ordering": ["sort_order", "name"]},
        ),
        migrations.CreateModel(
            name="MoodEntry",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date", models.DateField(unique=True)),
                ("note", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("mood", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="entries", to="tracker.mood")),
            ],
            options={"verbose_name": "Catatan Mood", "verbose_name_plural": "Catatan Mood", "ordering": ["-date"]},
        ),
        migrations.CreateModel(
            name="Song",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=120)),
                ("artist", models.CharField(blank=True, max_length=120)),
                ("duration", models.CharField(blank=True, max_length=12)),
                ("url", models.URLField(blank=True, help_text="Link YouTube/Spotify/lainnya")),
                ("note", models.CharField(blank=True, help_text="Alasan lagu ini direkomendasikan", max_length=160)),
                ("sort_order", models.PositiveIntegerField(default=0)),
                ("is_active", models.BooleanField(default=True)),
                ("mood", models.ForeignKey(blank=True, help_text="Kosongkan jika lagu berlaku untuk semua mood", null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="songs", to="tracker.mood")),
            ],
            options={"verbose_name": "Rekomendasi Musik", "verbose_name_plural": "Rekomendasi Musik", "ordering": ["sort_order", "title"]},
        ),
    ]
