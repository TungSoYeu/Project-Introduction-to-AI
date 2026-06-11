# 🔧 Tài liệu Kỹ thuật (Technical Specification)

## Hệ thống QBH - Query by Humming

---

## 1. Kiến trúc Hệ thống

```mermaid
graph TB
    subgraph "Frontend - React + Vite"
        A[Web Audio API] --> B[WAV Encoder]
        B --> C[HTTP Client - Axios]
        D[Waveform Visualizer]
    end

    subgraph "Backend - Node.js/Express"
        E[API Gateway] --> F[Multer - File Upload]
        F --> G[Temp Storage]
        G --> H[HTTP Proxy to AI]
    end

    subgraph "AI Microservice - Python/Flask"
        I[Audio Preprocessor] --> J[Pitch Extractor - pYIN/librosa]
        J --> K[DTW Engine]
        K --> L[Result Ranker]
        M[(Melody DB - MIDI pitch contours)]
    end

    C -->|POST multipart/form-data| E
    H -->|POST file| I
    K --> M
    L -->|Top-N results JSON| E
    E -->|JSON response| C
```

---

## 2. Tech Stack Chi tiết

| Layer | Công nghệ | Phiên bản | Vai trò |
|---|---|---|---|
| **Frontend** | React | 18.x | UI Framework |
| | Vite | 5.x | Build tool |
| | Web Audio API | Native | Thu âm microphone |
| | Axios | 1.x | HTTP client |
| **Backend** | Node.js | 20.x LTS | Runtime |
| | Express | 4.x | Web framework |
| | Multer | 1.x | File upload middleware |
| | node-fetch/axios | - | Gọi AI service |
| **AI Service** | Python | 3.10+ | Runtime |
| | Flask | 3.x | Micro web framework |
| | librosa | 0.10.x | Audio analysis |
| | numpy | 1.24+ | Numerical computing |
| | scipy | 1.11+ | DTW computation |
| | mido | 1.3+ | MIDI file parsing |
| **Database** | PostgreSQL | 16+ | Song metadata + pitch contours |
| | pg (node-postgres) | 8.x | Node.js PostgreSQL client |
| | psycopg2 | 2.9+ | Python PostgreSQL client |

---

## 3. Cấu trúc Thư mục

```
project-root/
├── frontend/                   # React + Vite
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── AudioRecorder.jsx      # Nút thu âm + logic ghi âm
│   │   │   ├── WaveformVisualizer.jsx # Hiển thị sóng âm
│   │   │   ├── ResultList.jsx         # Hiển thị kết quả
│   │   │   └── SearchStatus.jsx       # Trạng thái xử lý
│   │   ├── hooks/
│   │   │   └── useAudioRecorder.js    # Custom hook thu âm
│   │   ├── services/
│   │   │   └── api.js                 # Axios instance
│   │   ├── utils/
│   │   │   └── wavEncoder.js          # PCM → WAV encoder
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
│
├── backend/                    # Node.js + Express
│   ├── src/
│   │   ├── routes/
│   │   │   └── searchRoutes.js
│   │   ├── middleware/
│   │   │   └── upload.js              # Multer config
│   │   ├── services/
│   │   │   └── aiService.js           # Gọi Python service
│   │   └── app.js
│   ├── uploads/                       # Temp storage (auto-clean)
│   └── package.json
│
├── ai-service/                 # Python + Flask
│   ├── app.py                         # Flask entry point
│   ├── core/
│   │   ├── pitch_extractor.py         # Trích xuất pitch contour
│   │   ├── dtw_matcher.py             # DTW algorithm
│   │   ├── melody_database.py         # Load & manage MIDI DB
│   │   └── preprocessor.py            # Audio preprocessing
│   ├── data/
│   │   └── midi/                      # MIDI files (ground truth)
│   ├── requirements.txt
│   └── config.py
│
├── database/
│   ├── schema.sql                     # PostgreSQL schema
│   └── seed.py                        # Seed MIDI → DB
│
└── docs/
    ├── Requirement.md
    └── Technical.md
```

---

## 4. Chi tiết Thuật toán

### 4.1 Pitch Extraction (Trích xuất Cao độ)

**Thuật toán: pYIN (probabilistic YIN)**

```
Input:  audio signal x[n], sample_rate = 16000 Hz
Output: pitch_contour = [f1, f2, ..., fN] (Hz)

Bước 1: Chia audio thành các frame
  - frame_length = 2048 samples (~128ms)
  - hop_length = 512 samples (~32ms)

Bước 2: Với mỗi frame, tính autocorrelation
  - Xác định tần số cơ bản (F0)
  - Loại bỏ các frame unvoiced (im lặng/nhiễu)

Bước 3: Smoothing
  - Áp dụng median filter để loại bỏ outliers
  - Interpolate các giá trị bị thiếu

Bước 4: Normalization
  - Chuyển đổi Hz → MIDI note number
  - midi_note = 12 * log2(freq / 440) + 69
  - Normalize về relative pitch (trừ mean)
```

**Sử dụng librosa:**
```python
import librosa
import numpy as np

def extract_pitch(audio_path, sr=16000):
    y, sr = librosa.load(audio_path, sr=sr)
    
    # pYIN pitch tracking
    f0, voiced_flag, voiced_probs = librosa.pyin(
        y, fmin=60, fmax=600,
        sr=sr, frame_length=2048, hop_length=512
    )
    
    # Loại bỏ unvoiced frames
    f0_voiced = f0[voiced_flag]
    
    # Chuyển sang MIDI note
    midi_notes = librosa.hz_to_midi(f0_voiced)
    
    # Normalize (relative pitch)
    midi_notes -= np.mean(midi_notes)
    
    return midi_notes
```

### 4.2 Dynamic Time Warping (DTW)

**Mô tả Thuật toán:**

DTW tìm đường đi tối ưu (warping path) giữa hai chuỗi thời gian, cho phép co giãn trục thời gian.

```
Input:  query Q = [q1, q2, ..., qM]  (pitch contour từ humming)
        reference R = [r1, r2, ..., rN]  (pitch contour từ database)
Output: DTW distance (càng nhỏ = càng giống)

Bước 1: Xây dựng ma trận chi phí D[M×N]
  - D[i][j] = |Q[i] - R[j]|  (khoảng cách Euclidean)

Bước 2: Xây dựng ma trận tích lũy C[M×N] (Quy hoạch động)
  - C[0][0] = D[0][0]
  - C[i][j] = D[i][j] + min(
      C[i-1][j],      // insertion
      C[i][j-1],      // deletion
      C[i-1][j-1]     // match
    )

Bước 3: DTW distance = C[M-1][N-1]

Bước 4: Normalize
  - normalized_distance = C[M-1][N-1] / (M + N)
```

**Pseudocode:**
```
function DTW(Q[1..M], R[1..N]):
    // Khởi tạo ma trận tích lũy
    C[0..M, 0..N] = ∞
    C[0, 0] = 0

    for i = 1 to M:
        for j = 1 to N:
            cost = |Q[i] - R[j]|
            C[i, j] = cost + min(
                C[i-1, j],       // đi xuống (insertion)
                C[i, j-1],       // đi phải (deletion)
                C[i-1, j-1]      // đi chéo (match)
            )

    return C[M, N] / (M + N)    // normalized distance
```

**Độ phức tạp:**
- **Thời gian:** O(M × N) với M, N là độ dài hai chuỗi
- **Bộ nhớ:** O(M × N) — có thể tối ưu xuống O(N) nếu chỉ cần distance

**Implementation Python:**
```python
import numpy as np

def dtw_distance(query, reference):
    M, N = len(query), len(reference)
    
    # Ma trận tích lũy
    C = np.full((M + 1, N + 1), np.inf)
    C[0, 0] = 0.0
    
    for i in range(1, M + 1):
        for j in range(1, N + 1):
            cost = abs(query[i-1] - reference[j-1])
            C[i, j] = cost + min(
                C[i-1, j],      # insertion
                C[i, j-1],      # deletion
                C[i-1, j-1]     # match
            )
    
    # Normalized distance
    return C[M, N] / (M + N)
```

---

## 5. API Specification

### 5.1 Backend API (Express)

#### `POST /api/search`
Upload file thu âm và tìm bài hát.

| Thuộc tính | Giá trị |
|---|---|
| **URL** | `/api/search` |
| **Method** | POST |
| **Content-Type** | multipart/form-data |
| **Body** | `audio`: file WAV |

**Response (200):**
```json
{
  "success": true,
  "results": [
    {
      "rank": 1,
      "songName": "Twinkle Twinkle Little Star",
      "distance": 0.123,
      "confidence": 87.7
    },
    {
      "rank": 2,
      "songName": "Happy Birthday",
      "distance": 0.456,
      "confidence": 54.4
    }
  ],
  "processingTime": 1.23
}
```

### 5.2 AI Service API (Flask)

#### `POST /analyze`
Phân tích file audio và trả kết quả matching.

**Request:**
```json
{
  "audioPath": "/path/to/temp/file.wav"
}
```

**Response:**
```json
{
  "results": [
    { "songId": "song_001", "songName": "...", "distance": 0.123 }
  ],
  "pitchContour": [60.1, 62.3, 64.5, ...],
  "processingTime": 0.89
}
```

---

## 6. Xử lý MIDI Database

### 6.1 Tiền xử lý MIDI → Pitch Contour

```python
import mido
import numpy as np

def midi_to_pitch_contour(midi_path):
    mid = mido.MidiFile(midi_path)
    notes = []
    
    for track in mid.tracks:
        for msg in track:
            if msg.type == 'note_on' and msg.velocity > 0:
                notes.append(msg.note)
    
    # Normalize (relative pitch)
    contour = np.array(notes, dtype=float)
    contour -= np.mean(contour)
    
    return contour
```

### 6.2 Cấu trúc Database

```python
# melody_database.py
database = {
    "song_001": {
        "name": "Twinkle Twinkle Little Star",
        "midi_file": "twinkle.mid",
        "pitch_contour": np.array([...])  # Pre-computed
    },
    # ...
}
```

---

## 7. Luồng Dữ liệu Chi tiết

```mermaid
flowchart LR
    A["🎤 Audio WAV\n16kHz, mono"] 
    -->|"librosa.load()"| B["Signal\nnp.array"]
    -->|"librosa.pyin()"| C["Raw Pitch\n[Hz values]"]
    -->|"Filter unvoiced"| D["Voiced Pitch\n[Hz values]"]
    -->|"hz_to_midi()"| E["MIDI Notes\n[0-127]"]
    -->|"Normalize\n(subtract mean)"| F["Relative Pitch\nContour"]
    -->|"DTW vs DB"| G["Distance\nScores"]
    -->|"Sort ascending"| H["🎵 Top-N\nResults"]
```

---

## 8. Cấu hình & Ports

| Service | Port | URL |
|---|---|---|
| Frontend (Vite) | 5173 | http://localhost:5173 |
| Backend (Express) | 3000 | http://localhost:3000 |
| AI Service (Flask) | 5000 | http://localhost:5000 |
