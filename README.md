# Zumrad — o'quvchilar va o'qituvchilar uchun o'yin platformasi

```
backend/    Django REST API (auth + Telegram tasdiqlash, o'yinlar, Game Creator, sinflar, natijalar)
frontend/   React + Vite SPA (o'zbekcha interfeys)
```

## Ishga tushirish (lokal)

**1. Backend**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # TELEGRAM_BOT_TOKEN ni yangi token bilan to'ldiring
python manage.py migrate
python manage.py fix_plaintext_passwords   # faqat eski bazadan kelgan bo'lsangiz, BIR MARTA
python manage.py runserver        # http://127.0.0.1:8000  (Swagger shu manzilda)
```
Telegramsiz sinash uchun `.env` da: `REQUIRE_TELEGRAM_VERIFICATION=False`.

**2. Frontend**
```bash
cd frontend
npm install
npm run dev                       # http://localhost:5173  (/api va /media avtomatik 8000 ga proksilanadi)
```

## Production
* `npm run build` → `frontend/dist`. Har qanday statik serverda, **barcha yo'llar `index.html` ga qaytarilishi** kerak (SPA).
* Frontend va API turli domenlarda bo'lsa: `frontend/.env` da `VITE_API_URL=https://api.example.com/api/v1`,
  backend `.env` da `CORS_ALLOWED_ORIGINS=https://app.example.com`, `DEBUG=False`, `ALLOWED_HOSTS`, `SECRET_KEY`.
* Telegram bot alohida jarayon: `python manage.py run_telegram_bot`.
* Parol tiklash tugmasi uchun ixtiyoriy: `VITE_TELEGRAM_BOT_URL=https://t.me/<bot_username>`.
* `DEBUG=False` da yuklangan rasmlarni (`/media`) web-server (nginx) tarqatishi kerak — Django faqat DEBUG da tarqatadi.

## Frontend tuzilmasi
```
src/api/        fetch klient: JWT, yagona-uchuvchi refresh, xato tarjimasi (ru/en → uz)
src/auth/       AuthContext, rol himoyasi
src/games/      registry.js — o'yin turi = Renderer + Editor + validatsiya (yangi tur shu yerda qo'shiladi)
                Player.jsx — holat mashinasi: ready → playing → submitting → feedback → completing
src/pages/      public / student / teacher (har biri alohida chunk)
src/ui/         dizayn tizimi komponentlari (Zumi maskoti, avatarlar, modal, toast, ...)
src/styles/     tokens → base → components → layout → pages/games/creator
```
Yangi o'yin turi: backendda `games/question_types.py` ga klass, frontendda `games/registry.js` + `renderers/` + `editors/` ga yozuv.
