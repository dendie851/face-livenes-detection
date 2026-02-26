import os
import sys
from flask_cors import CORS
from flask import Flask, request, jsonify

# Import fungsi analisis dari file engine (asumsi file ini ada)
# Menggunakan try-except untuk health check bisa mendeteksi jika engine gagal di-import
try:
    from liveness_engine import run_liveness_check, liveness_detector
    AI_ENGINE_READY = True
except ImportError as e:
    print(f"ERROR: Could not import liveness_engine: {e}", file=sys.stderr)
    AI_ENGINE_READY = False
except FileNotFoundError as e:
    print(f"ERROR: AI Model file not found: {e}", file=sys.stderr)
    AI_ENGINE_READY = False
except Exception as e:
    print(f"ERROR: Failed to load Liveness Detector: {e}", file=sys.stderr)
    AI_ENGINE_READY = False


# Konfigurasi aplikasi Flask
app = Flask(__name__)
# CORS diaktifkan untuk semua origin untuk development
CORS(app) 
# Folder tempat menyimpan video yang diunggah
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Pastikan folder 'uploads' ada
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Set ukuran file maksimum 16MB
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint untuk memeriksa kesehatan server."""
    status = {
        "api_server": "OK",
        "timestamp": os.getenv("CURRENT_TIMESTAMP", "N/A"),
        "ai_engine": {
            "status": "READY" if AI_ENGINE_READY else "ERROR",
            "message": "AI Model is loaded and ready." if AI_ENGINE_READY else "AI Model/Engine failed to load."
        },
        "system_check": "OK"
    }

    if not AI_ENGINE_READY:
        return jsonify(status), 503
    
    return jsonify(status), 200

@app.route('/api/v1/liveness-check', methods=['POST'])
def liveness_check():
    if not AI_ENGINE_READY:
        return jsonify({
            "success": False, 
            "error": "Service Unavailable: AI Engine is not loaded or ready."
        }), 503
        
    if 'video' not in request.files:
        return jsonify({"error": "No 'video' file part in the request"}), 400

    video_file = request.files['video']

    if video_file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    if video_file:
        filename = video_file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        try:
            video_file.save(filepath)
        except Exception as e:
            return jsonify({"error": f"Failed to save file: {str(e)}"}), 500

        try:
            # Panggil fungsi dari liveness_engine.py
            liveness_result = run_liveness_check(filepath)
        except Exception as e:
            liveness_result = {"is_live": False, "confidence_score": 0.0, "status_message": f"Internal AI Error during analysis: {str(e)}"}
            
        # Hapus file setelah analisis selesai
        if os.path.exists(filepath):
            os.remove(filepath)

        # Kembalikan hasil ke front-end
        return jsonify({
            "success": True,
            "data": liveness_result
        }), 200

@app.route('/', methods=['GET'])
def home():
    return "Liveness Detection Backend (Flask + Keras Engine) is running."

if __name__ == '__main__':
     # 1. Tentukan path file sertifikat
    CERT_FILE = 'cert.pem'
    KEY_FILE = 'key.pem'
    
    if os.path.exists(CERT_FILE) and os.path.exists(KEY_FILE):
        print(f"\n✅ Menjalankan server HTTPS di https://127.0.0.1:5000")
        print("PERHATIAN: Gunakan 'https://127.0.0.1:5000' untuk API di frontend Anda.")
        
        # Jalankan server dengan konteks SSL
        app.run(
            debug=True, 
            port=5000,
            ssl_context=(CERT_FILE, KEY_FILE) 
        )
    else:
        print("\n⚠️ Peringatan: File sertifikat (cert.pem/key.pem) tidak ditemukan.")
        print("Menjalankan server dalam mode HTTP (Non-Secure) biasa di http://127.0.0.1:5000")
        
        # Jalankan server HTTP biasa jika file tidak ada
        app.run(debug=True, port=5000)