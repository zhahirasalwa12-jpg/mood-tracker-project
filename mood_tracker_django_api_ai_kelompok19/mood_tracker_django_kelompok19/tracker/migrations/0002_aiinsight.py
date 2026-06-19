# Generated manually for Mood Tracker AI feature

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("tracker", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="AIInsight",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("note", models.TextField(blank=True, help_text="Catatan pengguna saat meminta insight AI")),
                ("user_prompt", models.TextField(blank=True)),
                ("ai_response", models.TextField()),
                ("provider", models.CharField(default="deepseek", max_length=40)),
                ("model_name", models.CharField(blank=True, max_length=80)),
                ("is_fallback", models.BooleanField(default=False, help_text="True jika token AI belum dipasang atau API gagal")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("mood", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="ai_insights", to="tracker.mood")),
            ],
            options={
                "verbose_name": "Riwayat AI",
                "verbose_name_plural": "Riwayat AI",
                "ordering": ["-created_at"],
            },
        ),
    ]
