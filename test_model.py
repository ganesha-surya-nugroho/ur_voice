import cv2
import numpy as np
import tensorflow as tf
from cvzone.HandTrackingModule import HandDetector
import math

# --- Inisialisasi Kamera dan Detektor Tangan ---
cap = cv2.VideoCapture(3) # '0' untuk webcam internal
if not cap.isOpened():
    print("Error: Tidak bisa membuka kamera.")
    exit()

detector = HandDetector(detectionCon=0.8, maxHands=2)

# --- Muat Model dan Konfigurasi ---
try:
    model = tf.keras.models.load_model("model_bisindo_final.h5")
    print("Model berhasil dimuat.")
except Exception as e:
    print(f"Error saat memuat model: {e}")
    exit()

# Urutan nama kelas harus sama persis dengan saat training
CLASS_NAMES = sorted(['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'Halo', 'I', 'K', 'L', 'M', 'N', 'O', 'P', 'Perkenalkan', 'Q', 'S', 'Saya', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z'])

# --- Parameter untuk Prediksi & Tampilan ---
margin = 20
IMG_SIZE = (224, 224)
font = cv2.FONT_HERSHEY_SIMPLEX

# --- Loop Utama untuk Aplikasi Real-time ---
while True:
    success, img = cap.read()
    if not success:
        print("Gagal membaca frame dari kamera.")
        break
        
    # Salin frame untuk menampilkan output agar frame asli tidak termodifikasi
    img_output = img.copy()

    # Deteksi tangan pada frame
    hands, img = detector.findHands(img, draw=False)

    if hands:
        # Cari bounding box gabungan untuk satu atau dua tangan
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
        
        # Potong gambar tangan dari frame asli
        img_crop = img_output[y_final:y_final + h_final, x_final:x_final + w_final]

        if img_crop.shape[0] > 0 and img_crop.shape[1] > 0:
            # Pra-pemrosesan gambar untuk model
            img_resized = cv2.resize(img_crop, IMG_SIZE)
            img_input = np.expand_dims(img_resized, axis=0) / 255.0
            
            # Lakukan prediksi
            prediction = model.predict(img_input)
            predicted_class_index = np.argmax(prediction)
            predicted_class_name = CLASS_NAMES[predicted_class_index]
            confidence = np.max(prediction) * 100
            
            # Gambar bounding box di sekitar tangan
            cv2.rectangle(img_output, (x_final, y_final), (x_final + w_final, y_final + h_final), (255, 0, 255), 4)
            
            # Tampilkan hasil prediksi di atas bounding box
            text = f"{predicted_class_name} ({confidence:.2f}%)"
            cv2.putText(img_output, text, (x_final, y_final - 10), font, 1.2, (0, 255, 0), 3, cv2.LINE_AA)

    # Tampilkan frame yang sudah diproses
    cv2.imshow("Deteksi Bahasa Isyarat Real-time", img_output)

    # Hentikan program jika tombol 'q' ditekan
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break

# --- Selesai ---
print("Menutup aplikasi.")
cap.release()
cv2.destroyAllWindows()