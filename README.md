# MultiSaver Bot 📥

Professional Telegram media downloader bot for **Instagram**, **TikTok**, **Pinterest** and **Snapchat**.

- 🎬 Video download  
- 🎵 Audio extraction (MP3)  
- 📸 Photo / carousel download  
- 🇺🇿 English / 🇷🇺 Russian / 🇺🇿 Uzbek  
- SQLite history & statistics  
- Admin panel  

Built with **Python 3.11+**, **Aiogram 3**, **yt-dlp** and **FFmpeg**.

> **Important**: Only publicly accessible media is supported. The bot respects platform terms and does **not** bypass authentication, DRM or private content.

---

## Features

| Feature              | Description                                      |
|----------------------|--------------------------------------------------|
| Video Downloader     | Best quality video, progress, size info          |
| Music Downloader     | Extract audio → MP3 via FFmpeg                   |
| Photo Downloader     | Single images, carousels, media groups           |
| Multilingual         | Uzbek, English, Russian (selectable anytime)     |
| Download History     | Per-user history stored in SQLite                |
| Admin Panel          | `/admin` — stats, broadcast, recent activity     |
| Security             | Rate limits, file size limits, temp cleanup      |

---

## Requirements

- Windows 10 / Windows 11
- Python 3.11 or newer
- FFmpeg (must be in PATH)
- Telegram Bot Token (from @BotFather)

---

## Installation (Windows PowerShell)

### 1. Install Python

1. Download Python 3.11+ from https://www.python.org/downloads/
2. During installation **check** “Add python.exe to PATH”
3. Verify:

```powershell
python --version
```

### 2. Install FFmpeg

**Option A – winget (recommended):**

```powershell
winget install FFmpeg
```

**Option B – manual:**

1. Download from https://www.gyan.dev/ffmpeg/builds/ (essentials build)
2. Extract to `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to System PATH
4. Restart PowerShell and verify:

```powershell
ffmpeg -version
```

### 3. Download / Clone the project

Place the `MultiSaver_Bot` folder anywhere, e.g. `C:\Projects\MultiSaver_Bot`.

Open PowerShell in that folder:

```powershell
cd C:\Projects\MultiSaver_Bot
```

### 4. Create virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If you get an execution policy error:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 5. Install dependencies

```powershell
pip install -r requirements.txt
```

### 6. Configure environment

```powershell
copy .env.example .env
notepad .env
```

Edit the values:

```
BOT_TOKEN=123456:ABC-DEF...          # from @BotFather
ADMIN_IDS=123456789                  # your Telegram user ID (get from @userinfobot)
DATABASE_PATH=database.db
MAX_FILE_SIZE_MB=49
MAX_CONCURRENT_DOWNLOADS=3
```

Save and close.

### 7. Create Telegram Bot

1. Open Telegram → search **@BotFather**
2. Send `/newbot`
3. Choose name and username
4. Copy the token into `.env`

### 8. Run the bot

```powershell
python main.py
```

You should see:

```
[INFO] Database connected
[INFO] Bot started: @YourBotUsername
```

### 9. Stop the bot

Press `Ctrl + C` in the PowerShell window.

---

## Project Structure

```
MultiSaver_Bot/
├── main.py                 # Entry point
├── config.py               # Settings from .env
├── requirements.txt
├── .env.example
├── README.md
├── .gitignore
├── handlers/               # Message & callback handlers
│   ├── start.py
│   ├── language.py
│   ├── video.py
│   ├── music.py
│   ├── photo.py
│   ├── settings.py
│   ├── history.py
│   └── admin.py
├── keyboards/
├── services/               # Download & media logic
├── database/
├── locales/                # uz.json, en.json, ru.json
├── utils/
├── logs/
└── downloads/              # Temporary files (auto-cleaned)
```

---

## Usage

1. Start the bot with `/start`
2. Select language
3. Choose **Download Video / Music / Photo**
4. Send a public link from supported platforms
5. Receive the media

Admin commands (only for IDs listed in `ADMIN_IDS`):

- `/admin` — open admin panel

---

## Troubleshooting

| Problem                        | Solution                                              |
|--------------------------------|-------------------------------------------------------|
| `BOT_TOKEN is not set`         | Create `.env` from `.env.example` and set token       |
| `FFmpeg is not available`      | Install FFmpeg and add it to PATH, restart PowerShell |
| `ModuleNotFoundError`          | Activate venv and run `pip install -r requirements.txt` |
| Bot doesn’t respond            | Check token, internet, and that the script is running |
| “Private media” error          | Only public links are supported                       |
| File too large                 | Telegram limit ≈ 50 MB for bots                       |
| Download fails                 | Link may be region-restricted or temporarily blocked  |

Logs are written to `logs/bot.log`.

---

## Notes on Platforms

- **Instagram / TikTok / Pinterest** — public posts, reels, pins via yt-dlp
- **Snapchat** — limited support for public stories
- Private accounts, age-restricted or login-walled content **cannot** be downloaded

---

## License

This project is provided for educational and personal use.  
Users are responsible for complying with the Terms of Service of the respective platforms and local copyright laws.

---

Made with ❤️ using Aiogram 3
