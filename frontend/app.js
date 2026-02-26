const videoFeed = document.getElementById('video-feed');
const startCameraButton = document.getElementById('start-camera');
const startRecordingButton = document.getElementById('start-recording');
const resetButton = document.getElementById('reset-button');
const instructionText = document.getElementById('instruction-text');
const jsonOutput = document.getElementById('json-output');
const livenessStatus = document.getElementById('liveness-status');
const loadingIndicator = document.getElementById('loading-indicator');
const resultsSection = document.getElementById('results-section');

// URL API Flask Anda
const API_URL = 'http://127.0.0.1:5000/api/v1/liveness-check'; 

// Konfigurasi Perekaman dan Challenge
const RECORDING_DURATION_MS = 13000; // Total durasi rekaman: 10 detik
let mediaRecorder;
let recordedChunks = [];
let stream = null; // Objek untuk menyimpan stream kamera

// Daftar instruksi (Challenge-Response)
const instructions = [
    { delay: 0, text: "Mulai Rekam! Tahan posisi wajah di tengah." },
    { delay: 3000, text: "SEKARANG: Tengok ke KIRI." }, // Instruksi pada detik ke-3
    { delay: 6000, text: "SEKARANG: Tengok ke KANAN." }, // Instruksi pada detik ke-6
    { delay: 8000, text: "SEKARANG: Tengok ke ATAS." }, // Instruksi pada detik ke-8
    { delay: 9000, text: "Tahan sebentar... Perekaman hampir selesai." } // Detik terakhir
];


// ===============================================
// 1. EVENT LISTENERS
// ===============================================

startCameraButton.addEventListener('click', startCamera);
startRecordingButton.addEventListener('click', startRecording);
resetButton.addEventListener('click', resetApp);

document.addEventListener('DOMContentLoaded', () => {
    resetApp();
});


// ===============================================
// 2. FUNGSI KAMERA DAN PEREKAMAN
// ===============================================

async function startCamera() {
    try {
        // Minta akses kamera depan (user) dengan resolusi yang efisien
        stream = await navigator.mediaDevices.getUserMedia({ 
            video: { 
                facingMode: "user", // Prioritaskan kamera depan (selfie)
                width: 360, 
                height: 640 
            }, 
            audio: false 
        });
        
        videoFeed.srcObject = stream;
        
        // Update UI
        startCameraButton.classList.add('hidden');
        startRecordingButton.classList.remove('hidden');
        startRecordingButton.disabled = false;
        instructionText.textContent = "Siap. Tekan 'Start Recording' untuk memulai verifikasi.";

    } catch (err) {
        console.error("Gagal mengakses kamera:", err);
        instructionText.textContent = "ERROR: Gagal mengakses kamera. Pastikan izin diizinkan.";
        startCameraButton.disabled = true;
    }
}

function startRecording() {
    recordedChunks = [];
    
    // Inisialisasi Media Recorder dengan codec yang efisien (WebM/VP8)
    mediaRecorder = new MediaRecorder(stream, { mimeType: 'video/webm; codecs=vp8' });

    mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
            recordedChunks.push(event.data);
        }
    };

    mediaRecorder.onstop = () => {
        // Buat Blob (file video) dari chunk yang direkam
        const videoBlob = new Blob(recordedChunks, { type: 'video/webm' });
        // Kirim Blob ke backend
        sendVideoToAPI(videoBlob);
    };

    // Mulai merekam
    mediaRecorder.start();
    startRecordingButton.disabled = true;
    videoFeed.classList.add('recording'); 
    
    // --- LOGIKA CHALLENGE-RESPONSE (Interval Instruksi) ---
    const startTime = Date.now();
    let instructionIndex = 0;

    const challengeInterval = setInterval(() => {
        const elapsedTime = Date.now() - startTime;
        
        // Cari dan tampilkan instruksi yang sesuai dengan waktu yang sudah berlalu
        if (instructionIndex < instructions.length && instructions[instructionIndex].delay <= elapsedTime) {
            instructionText.textContent = instructions[instructionIndex].text;
            instructionIndex++;
        }

        // Hentikan interval jika durasi rekaman sudah berakhir
        if (elapsedTime >= RECORDING_DURATION_MS) {
            clearInterval(challengeInterval);
        }

    }, 500); // Cek instruksi setiap 500ms
    
    // Hentikan perekaman secara otomatis setelah 10 detik
    setTimeout(() => {
        if (mediaRecorder.state === 'recording') {
            mediaRecorder.stop();
            instructionText.textContent = "Perekaman selesai. Menganalisis...";
        }
    }, RECORDING_DURATION_MS);
}


function stopCameraStream() {
    if (stream) {
        // Menghentikan semua track (video) dari stream
        stream.getTracks().forEach(track => track.stop());
        videoFeed.srcObject = null;
    }
}

// ===============================================
// 3. FUNGSI API DAN HASIL
// ===============================================

async function sendVideoToAPI(videoBlob) {
    // Sembunyikan kontrol dan tampilkan loading
    startRecordingButton.classList.add('hidden');
    loadingIndicator.classList.remove('hidden');
    
    // Hentikan stream kamera segera setelah perekaman selesai
    stopCameraStream(); 

    const formData = new FormData();
    // Kunci 'video' harus sesuai dengan backend Flask Anda
    formData.append('video', videoBlob, 'liveness_check.webm'); 

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error(`API Error: ${response.status} ${response.statusText}`);
        }

        const data = await response.json();
        
        // Tampilkan hasil
        jsonOutput.textContent = JSON.stringify(data, null, 4);
        updateLivenessStatus(data.data.is_live, data.data.confidence_score, data.data.status_message);

    } catch (error) {
        jsonOutput.textContent = `Error: ${error.message}`;
        livenessStatus.className = 'status-box status-spoof';
        livenessStatus.textContent = `ERROR KONEKSI/SERVER: ${error.message}`;
    } finally {
        loadingIndicator.classList.add('hidden');
        resultsSection.classList.remove('hidden');
        videoFeed.classList.remove('recording');
    }
}

function updateLivenessStatus(isLive, score, message) {
    livenessStatus.textContent = `${isLive ? '✅ LIVE' : '❌ SPOOF'} (Skor: ${score.toFixed(4)})`;
    
    // Atur warna status
    livenessStatus.className = 'status-box'; 
    if (isLive) {
        livenessStatus.classList.add('status-live');
    } else {
        livenessStatus.classList.add('status-spoof');
    }
}

// ===============================================
// 4. FUNGSI RESET
// ===============================================

function resetApp() {
    // Sembunyikan hasil dan kontrol, tampilkan tombol kamera
    resultsSection.classList.add('hidden');
    startCameraButton.classList.remove('hidden');
    startRecordingButton.classList.add('hidden');
    instructionText.textContent = "Tap 'Aktifkan Kamera' untuk memulai verifikasi.";
    
    // Matikan stream lama jika ada
    stopCameraStream(); 
}