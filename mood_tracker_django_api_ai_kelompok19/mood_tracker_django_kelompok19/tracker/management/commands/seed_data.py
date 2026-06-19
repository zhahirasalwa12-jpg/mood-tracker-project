from django.core.management.base import BaseCommand
from tracker.models import Mood, Song


class Command(BaseCommand):
    help = "Mengisi mood dan rekomendasi musik awal. Jalankan setelah migrate."

    def handle(self, *args, **options):
        moods = [
            ("amazing", "Amazing", "🤩", "#ff8a65", "Luar biasa", "Pertahankan energi positifmu dan bagikan kebaikan hari ini."),
            ("happy", "Happy", "😊", "#9be7a1", "Senang", "Nikmati rasa syukur hari ini. Catat hal kecil yang membuatmu tersenyum."),
            ("good", "Good", "🙂", "#ffd166", "Baik", "Hari yang cukup baik. Lanjutkan rutinitas yang membuatmu nyaman."),
            ("okay", "Okay", "😐", "#ffe5b4", "Biasa saja", "Tidak apa-apa merasa biasa. Ambil jeda kecil dan tarik napas pelan."),
            ("bad", "Bad", "😔", "#f8c8dc", "Kurang baik", "Validasi perasaanmu. Tuliskan penyebabnya dan lakukan satu hal kecil yang menenangkan."),
            ("anxious", "Anxious", "😰", "#d9c2ff", "Cemas", "Coba napas 4-4-4: tarik 4 detik, tahan 4 detik, hembuskan 4 detik."),
            ("tired", "Tired", "😴", "#cde8ff", "Lelah", "Tubuhmu butuh istirahat. Kurangi beban sejenak dan minum air putih."),
            ("energetic", "Energetic", "⚡", "#ffb3c7", "Berenergi", "Gunakan energimu untuk menyelesaikan satu tugas penting hari ini."),
        ]
        mood_objects = {}
        for index, (slug, name, emoji, color, desc, advice) in enumerate(moods, start=1):
            mood, _ = Mood.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "emoji": emoji,
                    "color": color,
                    "short_description": desc,
                    "advice": advice,
                    "sort_order": index,
                    "active": True,
                },
            )
            mood_objects[slug] = mood

        songs = [
            ("amazing", "Good Life", "OneRepublic", "4:13", "https://www.youtube.com/results?search_query=Good+Life+OneRepublic", "Cocok untuk menjaga mood sangat positif."),
            ("amazing", "On Top of the World", "Imagine Dragons", "3:12", "https://www.youtube.com/results?search_query=On+Top+of+the+World+Imagine+Dragons", "Nuansa cerah dan penuh semangat."),
            ("happy", "Happy", "Pharrell Williams", "3:53", "https://www.youtube.com/results?search_query=Happy+Pharrell+Williams", "Beat ringan untuk suasana senang."),
            ("happy", "Walking on Sunshine", "Katrina and the Waves", "3:58", "https://www.youtube.com/results?search_query=Walking+on+Sunshine+Katrina+and+the+Waves", "Lagu ceria untuk mempertahankan rasa bahagia."),
            ("good", "Best Day of My Life", "American Authors", "3:14", "https://www.youtube.com/results?search_query=Best+Day+of+My+Life+American+Authors", "Positif, ringan, dan mudah dinikmati."),
            ("good", "Lovely Day", "Bill Withers", "4:15", "https://www.youtube.com/results?search_query=Lovely+Day+Bill+Withers", "Vokal hangat untuk hari yang terasa baik."),
            ("okay", "Count on Me", "Bruno Mars", "3:17", "https://www.youtube.com/results?search_query=Count+on+Me+Bruno+Mars", "Lembut dan menenangkan untuk mood biasa saja."),
            ("okay", "Sunflower", "Rex Orange County", "4:12", "https://www.youtube.com/results?search_query=Sunflower+Rex+Orange+County", "Santai untuk menemani aktivitas ringan."),
            ("bad", "Fix You", "Coldplay", "4:55", "https://www.youtube.com/results?search_query=Fix+You+Coldplay", "Lagu pelan untuk membantu memproses perasaan kurang baik."),
            ("bad", "The Scientist", "Coldplay", "5:09", "https://www.youtube.com/results?search_query=The+Scientist+Coldplay", "Tenang dan reflektif."),
            ("anxious", "Weightless", "Marconi Union", "8:08", "https://www.youtube.com/results?search_query=Weightless+Marconi+Union", "Ambient lembut untuk meredakan ketegangan."),
            ("anxious", "Clair de Lune", "Claude Debussy", "5:00", "https://www.youtube.com/results?search_query=Clair+de+Lune+Debussy", "Instrumen klasik yang menenangkan."),
            ("tired", "River Flows in You", "Yiruma", "3:10", "https://www.youtube.com/results?search_query=River+Flows+in+You+Yiruma", "Piano lembut untuk suasana lelah."),
            ("tired", "Nuvole Bianche", "Ludovico Einaudi", "5:57", "https://www.youtube.com/results?search_query=Nuvole+Bianche+Ludovico+Einaudi", "Cocok untuk istirahat dan relaksasi."),
            ("energetic", "Can't Stop the Feeling", "Justin Timberlake", "3:56", "https://www.youtube.com/results?search_query=Can%27t+Stop+the+Feeling+Justin+Timberlake", "Beat cepat untuk mood berenergi."),
            ("energetic", "Believer", "Imagine Dragons", "3:24", "https://www.youtube.com/results?search_query=Believer+Imagine+Dragons", "Energi kuat untuk aktivitas produktif."),
        ]
        for index, (slug, title, artist, duration, url, note) in enumerate(songs, start=1):
            Song.objects.update_or_create(
                title=title,
                artist=artist,
                defaults={
                    "mood": mood_objects[slug],
                    "duration": duration,
                    "url": url,
                    "note": note,
                    "sort_order": index,
                    "is_active": True,
                },
            )

        self.stdout.write(self.style.SUCCESS("Data mood dan rekomendasi musik berhasil dibuat/diperbarui."))
