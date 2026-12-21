# AI TABRIK BOT

Professional o‘zbek Telegram tabrik platformasi: tashqi AI API ishlatmaydigan shablon asosidagi matn generatori, Pillow rasm generatori, lokal pyttsx3 TTS, FFmpeg video generatori, PostgreSQL, SQLAlchemy, Aiogram 3 va Super Admin panel.

## Imkoniyatlar

- 28+ tayyor kategoriya va boshlang‘ich shablonlar
- Matn uslubi, uzunligi, ism, munosabat va qo‘shimcha tilaklarni e’tiborga oluvchi generator
- Telegram, kvadrat, Instagram post/story o‘lchamlari uchun rasm
- Windows SAPI5 orqali lokal ovoz (internet yoki ovoz API talab qilmaydi)
- FFmpeg bilan 720p/1080p MP4 video
- Kunlik limit, Premium, Telegram Payments integratsiyasi
- Super admin statistika, bloklash, Premium, kategoriya, reklama va shaxsiy xabarlar
- Faylni 2 kundan keyin avtomatik tozalash
- PostgreSQL migratsiyalari, logging, Redis sozlamasi

## Talablar

- Python 3.11+
- PostgreSQL 14+
- FFmpeg (rasm generatori uchun o‘rtacha majburiy emas, video uchun majburiy)
- Internet faqat Telegram/Bot API va kutubxona o‘rnatish uchun

## Windows PowerShell o‘rnatish

```powershell
cd "d:\bahromov behruz\tabrik1\ai_tabrik_bot"
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

## .env

`.env` ichiga bot tokenini qo‘ying:

```env
BOT_TOKEN=telegram_bot_token
SUPER_ADMIN_ID=123456789
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/ai_tabrik_bot
TELEGRAM_PROVIDER_TOKEN=
TTS_ENABLED=true
VIDEO_ENABLED=true
```

Hech qanday token yoki provider kalitini GitHubga yuklamang.

## PostgreSQL

```powershell
# PostgreSQL'da bazani yarating
psql -U postgres -c "CREATE DATABASE ai_tabrik_bot;"
```

Keyin `.env` ichidagi DATABASE_URL ni to‘g‘rilang.

## Database migratsiyasi

Loyiha SQLite bilan tez sinovda ishga tushishi mumkin. PostgreSQL uchun:

```powershell
alembic upgrade head
```

`main.py` ishga tushganda modellar `create_all()` orqali bazani ham tayyorlaydi.

## FFmpeg

### Windows

1. winget orqali: `winget install Gyan.FFmpeg`
2. Terminalni qayta oching.
3. Tekshirish: `ffmpeg -version`

## Lokal TTS

Loyiha Windows uchun `pyttsx3` va SAPI5'dan foydalanadi:

```powershell
pip install pyttsx3
python -c "import pyttsx3; e=pyttsx3.init(); print(e.getProperty('voices'))"
```

Agar Windowsda ovoz ro‘yxati bo‘sh bo‘lsa, Windows Settings → Time & language → Speech orqali lokalli ovoz o‘rnating. TTS uchun hech qanday OpenAI/Gemini API talab qilinmaydi.

O‘zbekcha ovoz yo‘qligida inglizcha SAPI5 ovozi mavjud bo‘lishi mumkin. `TTS_ENABLED=false` TTS funksiyasini o‘chiradi. Ishlaydigan ovoz yetishmasa bot bu holatni aniq xabar bilan bildiradi.

## Ishga tushirish

```powershell
python main.py
```

Telegramda `/start` bilan botni ishga tushiring. Super admin `/admin` buyrug‘ini ishlatadi.

## Docker

```powershell
docker compose up --build -d
docker compose logs -f bot
```

To‘liq ishga tushirishdan oldin `.env` ichiga `BOT_TOKEN` va `SUPER_ADMIN_ID` qo‘ying.

## Serverga joylashtirish

- Linux serverda Python 3.11, PostgreSQL va FFmpeg o‘rnating.
- Systemd yoki Docker ishlating.
- Webhook kerak bo‘lsa reverse proxy (Nginx), TLS va 443 port sozlang.
- Polling server uchun oddiyroq; production'da webhook tavsiya qilinadi.
- Har kuni storage papkasini tekshirib turing.

## Testlar

```powershell
pip install pytest pytest-asyncio
pytest -q
```

## Admin buyruqlar

- `/admin` — admin panel
- `/catadd slug | nom | emoji` — kategoriya qo‘shish
- `/premiumadd TELEGRAM_ID 30` — Premium berish
- `/premiumcancel TELEGRAM_ID` — Premium bekor qilish
- `/block TELEGRAM_ID sabab` — bloklash
- `/unblock TELEGRAM_ID` — blokni olib tashlash
- `/msg TELEGRAM_ID matn` — shaxsiy xabar

## Muammolar

- `BOT_TOKEN .env'da belgilanmagan` — `.env` da tokenni to‘ldiring.
- `FFmpeg topilmadi` — FFmpeg ni PATH ga qo‘shing.
- `Database connection` — PostgreSQL ishlayotganini va DATABASE_URL ni tekshiring.
- `TTS ovozi yaratilmagan` — pyttsx3/SAPI5 ovozini tekshiring.
- `Telegram upload error` — video uchun Telegram limitini va storage disk hajmini tekshiring.
