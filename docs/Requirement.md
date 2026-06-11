# 📋 Tài liệu Yêu cầu (Requirement Specification)

## Hệ thống Tìm kiếm Bài hát qua Lời (Query by Lyrics / Speech-to-Text)

---

## 1. Tổng quan Dự án

### 1.1 Mô tả
Xây dựng một ứng dụng web cho phép người dùng thu âm trực tiếp lời bài hát (bằng cách hát hoặc đọc) và hệ thống sẽ dùng AI nhận diện giọng nói (Speech-to-Text) để chuyển thành văn bản, sau đó trả về tên bài hát gốc có lời khớp nhất.

### 1.2 Đối tượng sử dụng
- Người dùng phổ thông muốn tìm bài hát qua lời hát nhớ được.
- Không yêu cầu kiến thức âm nhạc chuyên sâu.

### 1.3 Phạm vi
- Ứng dụng web chạy trên trình duyệt hiện đại (Chrome, Firefox, Edge, Safari)
- Hỗ trợ thu âm trực tiếp từ microphone
- Cơ sở dữ liệu bài hát lưu trữ lời (lyrics) của các bài hát phổ biến.

---

## 2. Yêu cầu Chức năng (Functional Requirements)

### FR-01: Thu âm Lời bài hát
| Thuộc tính | Mô tả |
|---|---|
| **ID** | FR-01 |
| **Mô tả** | Người dùng có thể thu âm lời bài hát trực tiếp từ trình duyệt |
| **Đầu vào** | Âm thanh từ microphone |
| **Đầu ra** | File audio định dạng WAV |
| **Điều kiện** | Người dùng cho phép truy cập microphone |
| **Thời lượng** | Tối thiểu 3 giây, tối đa 15 giây |

### FR-02: Gửi yêu cầu Tìm kiếm
| Thuộc tính | Mô tả |
|---|---|
| **ID** | FR-02 |
| **Mô tả** | Hệ thống gửi file thu âm lên server để xử lý |
| **Đầu vào** | File WAV từ FR-01 |
| **Đầu ra** | Request HTTP chứa file audio |
| **Điều kiện** | Thu âm đã hoàn tất, file hợp lệ |

### FR-03: Chuyển đổi Giọng nói thành Văn bản (Speech-to-Text)
| Thuộc tính | Mô tả |
|---|---|
| **ID** | FR-03 |
| **Mô tả** | AI Microservice phân tích file audio và chuyển đổi giọng nói thành văn bản |
| **Đầu vào** | File WAV |
| **Đầu ra** | Văn bản (Text) chứa lời bài hát được nhận diện |
| **Thuật toán** | Google Speech Recognition (STT API) hoặc Whisper |

### FR-04: So sánh và Xếp hạng kết quả
| Thuộc tính | Mô tả |
|---|---|
| **ID** | FR-04 |
| **Mô tả** | So sánh văn bản nhận diện được với lời bài hát trong database |
| **Đầu vào** | Văn bản từ FR-03 + Database lyrics |
| **Đầu ra** | Danh sách Top-N bài hát khớp nhất (sắp xếp theo độ tương đồng chuỗi) |
| **Thuật toán** | Fuzzy String Matching (thefuzz / Levenshtein Distance) |

### FR-05: Hiển thị Kết quả
| Thuộc tính | Mô tả |
|---|---|
| **ID** | FR-05 |
| **Mô tả** | Hiển thị danh sách bài hát kết quả trên giao diện |
| **Đầu vào** | Top-N kết quả từ FR-04 |
| **Đầu ra** | UI hiển thị tên bài hát, độ khớp (%), thứ hạng |

### FR-06: Phát lại Bản thu âm
| Thuộc tính | Mô tả |
|---|---|
| **ID** | FR-06 |
| **Mô tả** | Người dùng có thể nghe lại đoạn thu âm của mình |
| **Đầu vào** | File WAV đã thu |
| **Đầu ra** | Phát audio trên trình duyệt |

### FR-07: Hiển thị Waveform Trực quan
| Thuộc tính | Mô tả |
|---|---|
| **ID** | FR-07 |
| **Mô tả** | Hiển thị biểu đồ sóng âm (waveform) realtime khi thu âm |
| **Đầu vào** | Audio stream từ microphone |
| **Đầu ra** | Canvas animation hiển thị waveform |

### FR-08: Upload File Audio
| Thuộc tính | Mô tả |
|---|---|
| **ID** | FR-08 |
| **Mô tả** | Người dùng có thể upload file audio có sẵn (WAV/MP3/WebM) để tìm bài hát |
| **Đầu vào** | File audio từ máy tính (drag & drop hoặc file picker) |
| **Đầu ra** | Gửi file lên server và hiển thị kết quả tìm kiếm |
| **Điều kiện** | File hợp lệ, dung lượng ≤ 10MB, thời lượng 3-30 giây |

---

## 3. Yêu cầu Phi chức năng (Non-Functional Requirements)

### NFR-01: Hiệu suất
- Thời gian xử lý và trả kết quả: **< 5 giây** cho mỗi truy vấn
- Hỗ trợ xử lý đồng thời tối thiểu **5 request**

### NFR-02: Khả năng Sử dụng (Usability)
- Giao diện trực quan, dễ sử dụng
- Responsive design (desktop + mobile)
- Hỗ trợ song ngữ (Tiếng Việt / English) *(tùy chọn)*
- Hiển thị trạng thái rõ ràng: đang thu âm → đang xử lý → kết quả

### NFR-03: Độ chính xác
- Top-5 accuracy >= **80%** với giọng đọc/hát rõ ràng, ít tạp âm.
- Nhận diện đúng ngôn ngữ bài hát (Tiếng Anh/Tiếng Việt).

### NFR-04: Tương thích
- Trình duyệt: Chrome 90+, Firefox 88+, Edge 90+, Safari 14+
- Yêu cầu HTTPS hoặc localhost để truy cập microphone

### NFR-05: Bảo mật
- File thu âm được xóa sau khi xử lý
- Không lưu trữ dữ liệu cá nhân người dùng

---

## 4. Ràng buộc Kỹ thuật

| Ràng buộc | Mô tả |
|---|---|
| **Audio Format** | WAV, mono, 16kHz sample rate, 16-bit |
| **Upload Formats** | WAV, MP3, WebM — tối đa 10MB |
| **Thời lượng thu âm** | 3-15 giây (thu trực tiếp), 3-30 giây (upload) |
| **Database** | PostgreSQL chứa metadata và lời bài hát (lyrics) |
| **Deployment** | Cloud: Vercel (FE) + Railway (BE/AI) + Neon (PostgreSQL) |

---

## 5. Use Case Diagram

```mermaid
graph TD
    A[👤 Người dùng] --> B[Mở ứng dụng web]
    B --> C[Nhấn nút Thu âm]
    C --> D[Hát hoặc đọc lời bài hát]
    D --> E[Nhấn Dừng thu âm]
    E --> F{Xác nhận gửi?}
    F -->|Có| G[Gửi audio lên server]
    F -->|Không| H[Thu âm lại]
    H --> C
    G --> I[⏳ Chờ xử lý...]
    I --> J[🎵 Hiển thị kết quả]
    J --> K[Xem Top-N bài hát]
    J --> L[Nghe lại bản thu]
    K --> M[Thử lại với bài khác]
    M --> C
```

---

## 6. Luồng Hoạt động Chính (Main Flow)

```mermaid
sequenceDiagram
    participant U as 👤 Người dùng
    participant FE as 🖥️ Frontend (React)
    participant BE as ⚙️ Backend (Express)
    participant AI as 🤖 AI Service (Python)
    participant DB as 💾 Database (Lyrics)

    U->>FE: Nhấn nút "Thu âm"
    FE->>FE: Bắt đầu ghi âm (Web Audio API)
    U->>FE: Nhấn "Dừng"
    FE->>FE: Encode WAV
    FE->>BE: POST /api/search (multipart/form-data)
    BE->>BE: Lưu file tạm (.wav)
    BE->>AI: POST /analyze (file path)
    AI->>AI: Nhận diện Speech-to-Text (STT)
    AI->>DB: Lấy danh sách lời bài hát
    AI->>AI: Tính Fuzzy Similarity cho từng bài
    AI->>AI: Sắp xếp kết quả theo độ khớp (%)
    AI-->>BE: Text nhận diện + Top-N kết quả
    BE->>BE: Xóa file tạm
    BE-->>FE: JSON response (text + danh sách bài hát)
    FE-->>U: Hiển thị kết quả
```

---

## 7. Ma trận Truy xuất Yêu cầu (Traceability Matrix)

| Yêu cầu | Module | Ưu tiên | Trạng thái |
|---|---|---|---|
| FR-01: Thu âm | Frontend | 🔴 Cao | Chưa triển khai |
| FR-02: Gửi request | Frontend + Backend | 🔴 Cao | Chưa triển khai |
| FR-03: Speech-to-Text | AI Microservice | 🔴 Cao | Chưa triển khai |
| FR-04: Fuzzy matching | AI Microservice | 🔴 Cao | Chưa triển khai |
| FR-05: Hiển thị kết quả | Frontend | 🔴 Cao | Chưa triển khai |
| FR-06: Phát lại bản thu | Frontend | 🟡 Trung bình | Chưa triển khai |
| FR-07: Waveform | Frontend | 🟡 Trung bình | Chưa triển khai |
| FR-08: Upload file audio | Frontend + Backend | 🟡 Trung bình | Chưa triển khai |
