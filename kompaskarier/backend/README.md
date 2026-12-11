# KompasKarier — Backend (Python FastAPI + SQL)

```
cd backend
pip install -r requirements.txt
export KOMPASKARIER_JWT_SECRET="rahasia-panjang"
uvicorn main:app --reload --port 8000
```
Dokumentasi API otomatis: http://localhost:8000/docs. Database SQLite dibuat dari `database/schema.sql` dan diisi dari `config/seed_data.json` saat pertama kali dijalankan. Admin awal: admin@kompaskarier.id / admin123 (segera ganti).
