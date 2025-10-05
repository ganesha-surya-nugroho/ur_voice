import tensorflowjs as tfjs
import tensorflow as tf
import os
from tensorflow.keras.layers import InputLayer
# PERBAIKAN: Import 'Policy' karena 'DTypePolicy' adalah nama kelas internal
from tensorflow.keras.mixed_precision import Policy

print("--- Memulai Proses Konversi Model ---")

# Tentukan path input dan output
path_input_model_h5 = 'model_bisindo_final.h5'
path_output_model_tfjs = 'static/tfjs_model'

# Pastikan folder output sudah ada
if not os.path.exists('static'):
    os.makedirs('static')
if not os.path.exists(path_output_model_tfjs):
    os.makedirs(path_output_model_tfjs)

# --- PERBAIKAN LAMA: Buat kelas palsu untuk menangani argumen 'batch_shape' ---
class CustomInputLayer(InputLayer):
    def __init__(self, batch_shape=None, **kwargs):
        # Abaikan argumen 'batch_shape' yang tidak dikenali
        super(CustomInputLayer, self).__init__(**kwargs)

try:
    # 1. Muat model Keras (.h5) Anda
    print(f"Memuat model dari: {path_input_model_h5}")
    # PERBAIKAN: Map 'DTypePolicy' (nama lama di file model) ke kelas 'Policy' yang benar
    model = tf.keras.models.load_model(
        path_input_model_h5,
        custom_objects={
            'InputLayer': CustomInputLayer,
            'DTypePolicy': Policy
        },
        compile=False
    )
    print("Model Keras berhasil dimuat.")

    # 2. Lakukan konversi
    print(f"Mengonversi model ke format TensorFlow.js di: {path_output_model_tfjs}")
    tfjs.converters.save_keras_model(model, path_output_model_tfjs)
    
    print("\n-------------------------------------------")
    print("✅ KONVERSI BERHASIL!")
    print(f"Model Anda sekarang siap digunakan di folder '{path_output_model_tfjs}'")
    print("-------------------------------------------")

except Exception as e:
    print("\n-------------------------------------------")
    print(f"❌ TERJADI ERROR: {e}")
    print("-------------------------------------------")
    print("Pastikan file 'model_bisindo_final.h5' berada di folder yang sama dengan skrip ini.")

