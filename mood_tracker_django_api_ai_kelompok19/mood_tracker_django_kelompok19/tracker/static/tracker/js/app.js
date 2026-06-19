// JavaScript vanilla kecil untuk memilih kartu mood.
// Tidak memakai React/Vue/Next/Vite agar sesuai ketentuan tugas.
document.addEventListener("DOMContentLoaded", function () {
    const moodInput = document.getElementById("moodInput");
    const moodButtons = document.querySelectorAll("[data-mood]");

    moodButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            moodButtons.forEach(function (item) {
                item.classList.remove("selected");
            });
            button.classList.add("selected");
            if (moodInput) {
                moodInput.value = button.dataset.mood;
            }
        });
    });
});
