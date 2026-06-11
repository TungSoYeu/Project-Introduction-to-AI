# 🎵 MelodyFind: Query By Lyrics System (Speech-to-Text)

Hệ thống Tìm kiếm bài hát qua Lời (Query-By-Lyrics) sử dụng AI Nhận diện Giọng nói (Speech-to-Text) của Google để chuyển lời hát/đọc của bạn thành văn bản. Sau đó, hệ thống dùng thuật toán So sánh Chuỗi (Fuzzy String Matching) để tìm ra bài hát khớp nhất trong Database.

Dự án bao gồm 3 thành phần chính: Frontend (React/Vite), Backend (Node.js/Express), và AI Service (Python/Flask) cùng cơ sở dữ liệu PostgreSQL.

---

## 🛠️ Yêu cầu hệ thống (Prerequisites)
- **Node.js** (phiên bản 18.x trở lên)
- **Python** (phiên bản 3.9 trở lên)
- **PostgreSQL** (cài đặt và chạy server PostgreSQL)

---

## 1️⃣ Cài đặt và Chuẩn bị Cơ sở dữ liệu (Database)

1. Mở công cụ quản lý PostgreSQL (như pgAdmin hoặc terminal psql).
2. Tạo một database mới, ví dụ: `music` hoặc `melodyfind`.
3. Mở terminal, di chuyển vào thư mục `database` và chạy script sau để tự động tạo bảng và thêm dữ liệu lời bài hát mẫu:
   ```bash
   cd database
   python seed.py --db "postgresql://postgres:mat_khau_cua_ban@localhost:5432/ten_database_cua_ban"
   ```
   *(Nhớ thay đổi username, password và tên database cho đúng với máy của bạn nhé)*

---

## 2️⃣ Khởi chạy AI Service (Python)

AI Service chịu trách nhiệm nhận diện giọng nói và tìm kiếm bài hát.
**⚠️ QUAN TRỌNG:** Bạn bắt buộc phải chạy trong môi trường ảo (virtual environment) để hệ thống nhận diện được các thư viện như `SpeechRecognition`, `thefuzz`...

```bash
# Di chuyển vào thư mục ai-service
cd ai-service

# Tạo môi trường ảo (nếu chưa có)
python -m venv venv

# Kích hoạt môi trường ảo (Dành cho Windows)
.\venv\Scripts\activate

# Cài đặt các thư viện phụ thuộc (Chỉ cần làm 1 lần)
pip install -r requirements.txt

# Khởi chạy Flask server
python app.py
```
*Mặc định AI Service sẽ chạy tại: `http://localhost:5000`*

---

## 3️⃣ Khởi chạy Backend API Gateway (Node.js)

Backend xử lý giao tiếp giữa Frontend và AI Service.

```bash
# Mở một terminal mới, di chuyển vào thư mục backend
cd backend

# Cài đặt các thư viện phụ thuộc
npm install

# Khởi chạy server
npm run dev
```
*Mặc định Backend sẽ chạy tại: `http://localhost:3000`*

---

## 4️⃣ Khởi chạy Frontend (React / Vite)

Frontend là giao diện người dùng để thu âm và hiển thị kết quả.

```bash
# Mở một terminal mới, di chuyển vào thư mục frontend
cd frontend

# Cài đặt các thư viện phụ thuộc
npm install

# Khởi chạy Vite dev server
npm run dev
```
*Mặc định Frontend sẽ chạy tại: `http://localhost:5173`*

---

## 📝 Lưu ý Cấu hình `.env`
Đảm bảo bạn đã tạo file `.env` trong thư mục `ai-service` và `backend` với nội dung phù hợp. 

Ví dụ file `ai-service/.env`:
```env
DATABASE_URL=postgresql://postgres:mat_khau_cua_ban@localhost:5432/ten_database_cua_ban
AI_SERVICE_PORT=5000
FLASK_DEBUG=true
```
