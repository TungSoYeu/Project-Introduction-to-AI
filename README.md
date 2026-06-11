# Project-Introduction-to-AI: Query By Humming System

Hệ thống Query-By-Humming (Tìm kiếm bài hát qua tiếng ngân nga) bao gồm 3 thành phần chính: Frontend (React/Vite), Backend (Node.js/Express), và AI Service (Python/Flask) cùng cơ sở dữ liệu PostgreSQL.

Dưới đây là hướng dẫn cách cài đặt và chạy chương trình trên môi trường Local.

## Yêu cầu hệ thống (Prerequisites)

- **Node.js** (phiên bản 18.x trở lên)
- **Python** (phiên bản 3.9 trở lên)
- **PostgreSQL** (cài đặt và chạy server PostgreSQL)

## 1. Cài đặt Cơ sở dữ liệu (Database)

1. Mở công cụ quản lý PostgreSQL (pgAdmin hoặc psql terminal).
2. Tạo một database mới (ví dụ: `qbh_db`).
3. Chạy các lệnh SQL trong file `database/schema.sql` để tạo các bảng cần thiết.

## 2. Khởi chạy AI Service (Python)

AI Service xử lý trích xuất cao độ (Pitch Extraction) và thuật toán DTW.

```bash
# Di chuyển vào thư mục ai-service
cd ai-service

# (Tùy chọn) Tạo môi trường ảo (virtual environment)
python -m venv venv
# Kích hoạt môi trường ảo (Windows)
venv\Scripts\activate
# Kích hoạt môi trường ảo (Mac/Linux)
# source venv/bin/activate

# Cài đặt các thư viện phụ thuộc
venv\Scripts\activate

# Khởi chạy Flask server
python app.py
```

_Mặc định AI Service sẽ chạy tại: `http://localhost:5000`_

## 3. Khởi chạy Backend API Gateway (Node.js)

Backend xử lý API gateway và giao tiếp giữa Frontend và AI Service.

```bash
# Mở một terminal mới, di chuyển vào thư mục backend
cd backend

# Cài đặt các thư viện phụ thuộc
npm install

# Khởi chạy server ở chế độ dev
npm run dev
```

_Mặc định Backend sẽ chạy tại: `http://localhost:3000` (hoặc cổng được cấu hình trong file .env)_

## 4. Khởi chạy Frontend (React / Vite)

Frontend giao diện người dùng cho phép thu âm và upload file.

```bash
# Mở một terminal mới, di chuyển vào thư mục frontend
cd frontend

# Cài đặt các thư viện phụ thuộc
npm install

# Khởi chạy Vite dev server
npm run dev
```

_Mặc định Frontend sẽ chạy tại: `http://localhost:5173`_

---

**Lưu ý:** Đảm bảo cấu hình các biến môi trường (`.env`) trong `backend` và `ai-service` sao cho phù hợp với thông tin kết nối CSDL và các cổng (ports) đang sử dụng.
