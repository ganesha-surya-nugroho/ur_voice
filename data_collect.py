import cv2
import os
import time
import numpy as np
from cvzone.HandTrackingModule import HandDetector

# ===============================================================
# --- PENGATURAN YANG PERLU ANDA SESUAIKAN ---

# 1. Pilih folder kelas mana yang ingin Anda kumpulkan datanya saat ini
NAMA_KELAS = "Halo"  # Ganti ini ke "B", "C", dll. sesuai kebutuhan

# 2. Path ke folder utama tempat data akan disimpan
PATH_UTAMA = "Data_Bisindo2"

# 3. Jumlah gambar yang ingin dikumpulkan untuk kelas ini
JUMLAH_GAMBAR_TARGET = 200

# 4. (BARU) Jumlah foto yang diambil dalam satu kali tekan 's'
JUMLAH_FOTO_PER_BURST = 50

# 5. (BARU) Jeda waktu antar foto dalam detik (misal: 0.2 = 5 foto per detik)
JEDA_ANTAR_FOTO = 0.2

# ===============================================================

# --- Inisialisasi Kamera dan Detektor Tangan ---
cap = cv2.VideoCapture(3)
if not cap.isOpened():
    print("Error: Tidak bisa membuka kamera.")
    exit()

detector = HandDetector(detectionCon=0.8, maxHands=2)

# --- Persiapan Folder Penyimpanan ---
PATH_KELAS = os.path.join(PATH_UTAMA, NAMA_KELAS)
os.makedirs(PATH_KELAS, exist_ok=True)
print(f"Data akan disimpan di: {PATH_KELAS}")

list_gambar = os.listdir(PATH_KELAS)
jumlah_gambar_tersimpan = len(list_gambar)
print(f"Sudah ada {jumlah_gambar_tersimpan} gambar di folder ini.")

# --- Variabel Baru untuk Mode Burst ---
margin = 20
ukuran_output = 300
is_capturing_burst = False
burst_count = 0
last_capture_time = 0

# --- Loop Utama untuk Pengumpulan Data ---
while jumlah_gambar_tersimpan < JUMLAH_GAMBAR_TARGET:
    success, img = cap.read()
    if not success:
        print("Gagal membaca frame dari kamera.")
        break

    img_out = img.copy()
    hands, _ = detector.findHands(img, draw=False)
    img_white_to_save = None

    if hands:
        # Logika untuk mendapatkan bounding box gabungan (tidak berubah)
        x_min, y_min = float('inf'), float('inf')
        x_max, y_max = float('-inf'), float('-inf')
        for hand in hands:
            x, y, w, h = hand['bbox']
            x_min, y_min = min(x_min, x), min(y_min, y)
            x_max, y_max = max(x_max, x + w), max(y_max, y + h)

        x_final = max(0, x_min - margin)
        y_final = max(0, y_min - margin)
        w_final = (x_max + margin) - x_final
        h_final = (y_max + margin) - y_final

        cv2.rectangle(img_out, (x_final, y_final), (x_final + w_final, y_final + h_final), (255, 0, 255), 4)

        img_white = np.ones((ukuran_output, ukuran_output, 3), np.uint8) * 255
        img_crop = img[y_final:y_final + h_final, x_final:x_final + w_final]

        if img_crop.shape[0] > 0 and img_crop.shape[1] > 0:
            # Logika resize gambar (tidak berubah)
            aspect_ratio = h_final / w_final
            if aspect_ratio > 1:
                k = ukuran_output / h_final
                w_calc = int(k * w_final)
                img_resize = cv2.resize(img_crop, (w_calc, ukuran_output))
                w_gap = (ukuran_output - w_calc) // 2
                img_white[:, w_gap:w_calc + w_gap] = img_resize
            else:
                k = ukuran_output / w_final
                h_calc = int(k * h_final)
                img_resize = cv2.resize(img_crop, (ukuran_output, h_calc))
                h_gap = (ukuran_output - h_calc) // 2
                img_white[h_gap:h_calc + h_gap, :] = img_resize

            cv2.imshow("Preview Potongan", img_white)
            img_white_to_save = img_white.copy()


    # --- LOGIKA BARU UNTUK BURST CAPTURE ---
    key = cv2.waitKey(1) & 0xFF

    if key == ord('s') and not is_capturing_burst:
        is_capturing_burst = True
        burst_count = 0
        last_capture_time = time.time() # Mulai timer
        print(f"Mulai mengambil {JUMLAH_FOTO_PER_BURST} gambar...")

    if is_capturing_burst:
        # Cek apakah sudah waktunya mengambil gambar berikutnya
        if (time.time() - last_capture_time > JEDA_ANTAR_FOTO):
            # Cek apakah ada tangan dan gambar untuk disimpan
            if img_white_to_save is not None:
                last_capture_time = time.time()
                timestamp = int(time.time() * 1000) # Gunakan milidetik untuk nama unik
                nama_file = f'{NAMA_KELAS}_{timestamp}.jpg'
                cv2.imwrite(os.path.join(PATH_KELAS, nama_file), img_white_to_save)
                
                jumlah_gambar_tersimpan += 1
                burst_count += 1
                print(f"Gambar disimpan: {nama_file} | Total: {jumlah_gambar_tersimpan}")
            
        # Hentikan mode burst jika sudah mencapai target
        if burst_count >= JUMLAH_FOTO_PER_BURST:
            is_capturing_burst = False
            print("Pengambilan beruntun selesai.")


    # --- Tampilkan Informasi di Layar ---
    cv2.putText(img_out, f'Kelas: {NAMA_KELAS}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
    cv2.putText(img_out, f'Gambar: {jumlah_gambar_tersimpan}/{JUMLAH_GAMBAR_TARGET}', (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
    
    if is_capturing_burst:
        cv2.putText(img_out, f"Mengambil Gambar... ({burst_count}/{JUMLAH_FOTO_PER_BURST})", (10, 450), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
    else:
        cv2.putText(img_out, "Tekan 'S' untuk memulai pengambilan beruntun", (10, 450), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    cv2.imshow("Kamera - Koleksi Data", img_out)

    if key == ord('q'):
        break

# --- Selesai ---
print("Pengumpulan data selesai.")
cap.release()
cv2.destroyAllWindows()