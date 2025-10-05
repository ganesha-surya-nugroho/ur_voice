document.addEventListener('DOMContentLoaded', () => {
    // === ELEMEN PENTING ===
    const cardContainer = document.getElementById('card-container');
    const addCardBtn = document.getElementById('add-card-btn');

    // === DATA AWAL ===
    // Anda bisa menambah atau mengubah daftar kalimat awal di sini
    let phrases = [
        "Antarkan saya ke seberang",
        "Saya izin ke toilet",
        "Tolong ambilkan saya minum",
        "Terima kasih banyak"
    ];

    // === FUNGSI UTAMA ===

    /**
     * Fungsi untuk mengucapkan teks menggunakan API browser (Text-to-Speech)
     * @param {string} text - Teks yang akan diucapkan
     */
    const speakText = (text) => {
        // Hentikan suara yang sedang berjalan (jika ada)
        window.speechSynthesis.cancel();

        // Buat objek ucapan baru
        const utterance = new SpeechSynthesisUtterance(text);
        
        // Atur bahasa ke Bahasa Indonesia
        utterance.lang = 'id-ID';
        
        // Atur parameter lain jika perlu (kecepatan, nada)
        utterance.rate = 0.9; // Kecepatan bicara (0.1 - 10)
        utterance.pitch = 1; // Nada (0 - 2)

        // Ucapkan teks
        window.speechSynthesis.speak(utterance);
    };

    /**
     * Fungsi untuk membuat elemen kartu HTML baru
     * @param {string} text - Teks untuk ditampilkan di kartu
     */
    const createCard = (text) => {
        const card = document.createElement('div');
        card.className = 'card';

        // Tombol Play
        const playButton = document.createElement('button');
        playButton.className = 'card-button card-play';
        playButton.innerHTML = '<i class="ri-play-fill"></i>';
        playButton.addEventListener('click', () => {
            speakText(text);
        });

        // Teks Kalimat
        const cardText = document.createElement('h3');
        cardText.textContent = text;

        // Tombol Hapus
        const deleteButton = document.createElement('button');
        deleteButton.className = 'card-button card-delete';
        deleteButton.innerHTML = '<i class="ri-delete-bin-line"></i>';
        deleteButton.addEventListener('click', () => {
            // Hapus kartu dari tampilan
            card.remove();
            // Hapus data dari array (opsional, untuk konsistensi data)
            phrases = phrases.filter(p => p !== text);
        });

        // Gabungkan semua elemen ke dalam kartu
        card.appendChild(playButton);
        card.appendChild(cardText);
        card.appendChild(deleteButton);

        // Tambahkan kartu ke dalam kontainer
        cardContainer.appendChild(card);
    };

    /**
     * Fungsi untuk menampilkan semua kartu dari data array `phrases`
     */
    const renderAllCards = () => {
        cardContainer.innerHTML = ''; // Kosongkan kontainer dulu
        phrases.forEach(text => createCard(text));
    };

    // === EVENT LISTENER ===

    // Event listener untuk tombol tambah kartu
    addCardBtn.addEventListener('click', () => {
        const newText = prompt("Masukkan kalimat baru yang ingin Anda tambahkan:");
        
        if (newText && newText.trim() !== '') {
            // Jika pengguna memasukkan teks, buat kartu baru
            createCard(newText.trim());
            // Tambahkan ke array data (opsional)
            phrases.push(newText.trim());
        }
    });

    // === INISIALISASI ===
    // Tampilkan semua kartu saat halaman pertama kali dimuat
    renderAllCards();
});