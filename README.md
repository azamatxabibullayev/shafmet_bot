Qurilish mollari do'koni ishchilarini nazorat qilish uchun Telegram WebApp bot.

## 📦 Texnologiyalar

- **Bot**: aiogram v3 (polling rejimi)
- **Backend**: FastAPI (async)
- **Database**: PostgreSQL + SQLAlchemy 2.0 (async, asyncpg)
- **Frontend**: Vanilla HTML/CSS/JS (Telegram WebApp SDK), Figma dizaynga mos
- **Deploy**: Docker + docker-compose, nginx + Let's Encrypt

## 📁 Loyiha strukturasi

```
shafmet_bot/
├── app/
│   ├── config.py              # .env dan sozlamalar
│   ├── bot/
│   │   ├── run_bot.py          # bot ishga tushirish nuqtasi
│   │   ├── handlers/start.py   # /start, ro'yxatdan o'tish
│   │   ├── keyboards/          # webapp tugmasi
│   │   └── middlewares/        # DB session middleware
│   ├── database/
│   │   ├── engine.py            # async engine, session
│   │   └── models/              # User, Attendance, Task, Transaction, Notification
│   ├── services/                # biznes-logika (user, attendance, balance, task)
│   └── webapp/
│       ├── main.py               # FastAPI app
│       ├── api.py                # barcha /api endpointlar
│       ├── deps.py               # Telegram initData auth dependency
│       ├── telegram_auth.py      # HMAC tekshiruv
│       ├── schemas.py            # Pydantic modellar
│       ├── templates/index.html  # SPA shell (barcha sahifalar)
│       └── static/
│           ├── css/style.css     # figma dizaynga mos uslublar
│           ├── js/{api,camera,app}.js
│           └── uploads/          # Face ID va topshiriq rasm-otchotlari
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── nginx.conf.example
├── .env.example
└── README.md
```

## 🚀 Ishga tushirish (VPS, Docker bilan)

### 1. Repo'ni serverga ko'chiring va `.env` tayyorlang

```bash
cp .env.example .env
nano .env
```

`.env` faylida quyidagilarni to'ldiring:
- `BOT_TOKEN` — @BotFather'dan olingan token
- `ADMIN_IDS` — sizning Telegram ID'ingiz (vergul orqali bir nechta bo'lishi mumkin)
- `WEBAPP_URL` — **HTTPS** domeningiz (masalan `https://shafmet.yourdomain.uz`). Telegram WebApp faqat HTTPS bilan ishlaydi!
- `POSTGRES_*` — bazaviy ma'lumotlar, xohlasangiz o'zgartiring

### 2. Docker bilan ishga tushirish

```bash
docker compose up -d --build
```

Bu uchta konteyner ko'taradi: `postgres`, `bot`, `webapp` (8000-portda).

### 3. Nginx + SSL sozlash (HTTPS shart!)

```bash
sudo apt install nginx certbot python3-certbot-nginx -y
sudo cp nginx.conf.example /etc/nginx/sites-available/shafmet
# domeningizni nginx.conf ichida almashtiring
sudo ln -s /etc/nginx/sites-available/shafmet /etc/nginx/sites-enabled/
sudo certbot --nginx -d your-domain.com
sudo nginx -t && sudo systemctl reload nginx
```

### 4. BotFather'da WebApp tugmasini sozlash

1. @BotFather ga boring → `/mybots` → botingizni tanlang
2. **Bot Settings** → **Menu Button** → **Edit Menu Button URL**
3. `.env`dagi `WEBAPP_URL` bilan bir xil HTTPS manzilni kiriting

Shundan keyin botga `/start` yuborganda ham, pastdagi menyu tugmasi orqali ham WebApp ochiladi.

## 🧪 Lokal test (Docker'siz, tezkor tekshirish uchun)

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# PostgreSQL lokalda ishlab turishi kerak (yoki docker compose up postgres -d)

# Terminal 1:
python -m app.bot.run_bot

# Terminal 2:
uvicorn app.webapp.main:app --reload --port 8000
```

Brauzerda `http://localhost:8000` ochilganda, kod avtomatik **dev_mode_bypass** orqali test foydalanuvchisi bilan ishlaydi (Telegram tashqarisida ham frontendni ko'rish mumkin). Kamera faqat HTTPS yoki `localhost`da ishlaydi (brauzer talabi).

## ✅ MVP (1-kun) doirasida nima qilingan

- [x] Splash screen (logo + loader)
- [x] Asosiy sahifa: profil card, davomat holati, topshiriqlar ro'yxati
- [x] Face ID oqimi: **faqat kamera** (galereya yo'q) → rasmga olish → tasdiqlash → muvaffaqiyat sahifasi
- [x] Topshiriq detail sahifasi + kamera orqali bajarish + avtomatik bonus
- [x] Ish kunlari kalendari (joriy oy, dam kunlari belgilangan)
- [x] Profil sahifasi: balans, oylik jami bonus/jarima, tranzaksiyalar tarixi
- [x] Bildirishnomalar sahifasi (bonus/jarima xabarlari)
- [x] `/start` → avtomatik ro'yxatdan o'tish → Telegram orqali login/parol kutish xabari
- [x] PostgreSQL: 3 rol (admin/manager/worker), Attendance, Task, BalanceTransaction, Notification
- [x] Balans avtomatik hisoblanadi (topshiriq bajarilganda +bonus, kelajakda admin -jarima bera oladi)
- [x] Telegram orqali bonus/jarima haqida avtomatik xabar (notify_service)
- [x] `.env` orqali to'liq konfiguratsiya (bot token, DB, admin ID, webapp URL)

## 🔜 Keyingi bosqich (admin panel + to'liq versiya uchun reja)

- Admin panel (FastAPI + alohida frontend yoki Jinja2 dashboard): ishchilarni tasdiqlash, login/parol berish, jarima/bonus qo'lda berish, topshiriq yaratish
- Haqiqiy geolokatsiya tekshiruvi (`SHOP_LATITUDE/LONGITUDE/RADIUS` config tayyor turibdi)
- Real Face ID (yuz tanish, masalan `face_recognition` kutubxonasi yoki tashqi API)
- Ish kunlari kalendari — haqiqiy Attendance asosida hisoblash
- Alembic migratsiyalar (hozir `init_models()` orqali avtomatik yaratiladi, productionda Alembic'ga o'tish kerak)
- Manager uchun alohida ko'rinish/ruxsatlar

## ⚠️ Eslatma

- `app/webapp/deps.py` ichidagi `dev_mode_bypass` faqat **test uchun**. Production'ga chiqarishdan oldin bu qismni olib tashlash yoki environment flag bilan o'chirish tavsiya etiladi.
- Hozircha rasm-otchotlar lokal diskka (`static/uploads/`) saqlanadi. Yuk ko'paysa S3/MinIO'ga o'tish tavsiya etiladi (`utils.py` ichidagi `save_base64_photo` funksiyasini almashtirish kifoya).
