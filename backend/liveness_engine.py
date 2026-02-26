import os
import cv2
import numpy as np

# --- PASTIKAN PUSTAKA INI TERINSTAL: pip install torch transformers opencv-python ---
import torch 
from transformers import AutoImageProcessor, AutoModelForImageClassification

# --- KONFIGURASI MODEL (Diambil dari struktur folder Anda) ---
# PENTING: Gunakan NAMA FOLDER, BUKAN NAMA FILE .safetensors.
HUGGINGFACE_MODEL_NAME = "molkaatb" 
MODEL_FRAMEWORK = "PYTORCH" 
REAL_INPUT_SIZE = (224, 224) 
LIVENESS_THRESHOLD = 0.5 # Ambang batas kepercayaan untuk klasifikasi LIVE

class LivenessDetector:
    """
    Kelas untuk mengelola dan menjalankan model Face Liveness Detection menggunakan PyTorch/Transformers.
    Mode MOCK dihilangkan. Jika gagal memuat model, program akan berhenti.
    """
    
    def __init__(self):
        """Memuat model AI saat inisiasi."""
        self.model = None
        self.processor = None
        self.input_size = REAL_INPUT_SIZE
        # Tentukan device (CPU atau GPU)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        try:
            # --- TITIK INTEGRASI HUGGING FACE / PYTORCH NYATA ---
            if MODEL_FRAMEWORK == "PYTORCH":
                print(f"ATTEMPTING REAL LOAD: {HUGGINGFACE_MODEL_NAME} (PyTorch) on {self.device}")
                
                # 1. Muat processor/feature extractor (mengambil 'preprocessor_config.json' dan 'config.json')
                self.processor = AutoImageProcessor.from_pretrained(HUGGINGFACE_MODEL_NAME)
                
                # 2. Muat model (mengambil 'model.safetensors' dan 'config.json')
                self.model = AutoModelForImageClassification.from_pretrained(HUGGINGFACE_MODEL_NAME)
                self.model.to(self.device) # Pindahkan model ke CPU/GPU
                self.model.eval()         # Set model ke mode evaluasi
                
                print("SUCCESS: Real PyTorch model loaded and ready for analysis.")
            else:
                raise Exception("Non-PyTorch framework not supported.")
                
        except Exception as e:
            # Jika ada kesalahan saat memuat model (termasuk error utf-8 yang lalu), HENTIKAN program
            print(f"FATAL ERROR: Failed to initialize Liveness Detector due to: {e}")
            raise RuntimeError("Model initialization failed. Cannot proceed without a loaded model.") from e

    def preprocess_video(self, filepath):
        """
        Memproses video: mengambil satu frame kunci dan menyesuaikan ukuran.
        """
        cap = cv2.VideoCapture(filepath)
        if not cap.isOpened():
            return None
        
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            return None

        # Ubah ukuran frame. Normalisasi akan ditangani oleh self.processor
        processed_frame = cv2.resize(frame, self.input_size)
        
        # Kembalikan frame (NumPy array H, W, C - BGR)
        return processed_frame

    def analyze(self, filepath):
        """
        Menjalankan prediksi liveness pada video yang diberikan MENGGUNAKAN MODEL NYATA.
        """
        frame = self.preprocess_video(filepath)
        if frame is None:
             return {
                 "is_live": False,
                 "confidence_score": 0.0,
                 "status_message": "Error: Video file not readable or no frames found."
             }

        # 2. INFERENSI/PREDIKSI NYATA MENGGUNAKAN MODEL AI
        try:
            # a. Proses frame menggunakan processor Hugging Face
            # Prosesor akan mengubah NumPy array menjadi Tensor, mengubah BGR ke RGB, normalisasi, dan menambah dimensi batch.
            inputs = self.processor(images=frame, return_tensors="pt") 
            
            # Pindahkan input ke device yang sama dengan model
            input_tensor = inputs['pixel_values'].to(self.device)
            
            # b. Jalankan prediksi (Inferensi)
            with torch.no_grad():
                outputs = self.model(input_tensor)
            
            # c. Ekstrak skor kepercayaan
            # Softmax mengubah logits (output mentah) menjadi probabilitas [0, 1]
            probabilities = torch.nn.functional.softmax(outputs.logits, dim=1)
            # Asumsi: Indeks 1 adalah kelas 'LIVE'
            prediction = probabilities[0][1].item() 
            
            status_suffix = "REAL Score"
            
        except Exception as e:
            # Jika terjadi error di tahap inferensi, hentikan program
            print(f"FATAL ERROR: Inference failed: {e}")
            raise RuntimeError("Inference failed.") from e

        # 3. INTERPRETASI DAN OUTPUT HASIL
        is_live = prediction > LIVENESS_THRESHOLD

        if is_live:
             status = f"LIVE ({HUGGINGFACE_MODEL_NAME} {status_suffix})."
        else:
             status = f"SPOOF ({HUGGINGFACE_MODEL_NAME} {status_suffix})."

        return {
            "is_live": bool(is_live),
            "confidence_score": float(prediction),
            "status_message": status
        }

# --- PENGGUNAAN ---
# Inisiasi Detector di luar fungsi Flask. Jika gagal di sini, program berhenti.
try:
    liveness_detector = LivenessDetector()
except RuntimeError as e:
    print(f"Application startup failed. Exiting.")
    # Di aplikasi nyata, Anda akan menangani keluarnya program di sini
    exit()


def run_liveness_check(filepath):
    """Fungsi pembungkus untuk memanggil analisis dari liveness_engine."""
    return liveness_detector.analyze(filepath)

# Contoh penggunaan (Anda perlu mengganti ini dengan fungsi Flask API Anda)
# if __name__ == "__main__":
#     # Ganti 'path/to/your/video.mp4' dengan file video yang sebenarnya
#     # hasil = run_liveness_check("path/to/your/video.mp4")
#     # print(hasil)
#     pass