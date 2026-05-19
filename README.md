# 🎵 TuneRip — YouTube Music Playlist Downloader

A **local-only** web app that downloads every song from a YouTube Music (or regular YouTube) playlist and packages them as a ZIP of MP3s — powered by yt-dlp + FFmpeg.

---

> [!CAUTION]
> ## ⚠️ STRICT HOSTING WARNING — READ BEFORE DEPLOYING
>
> **DO NOT host this application on a public server, cloud platform (Heroku, Railway, Render, VPS, etc.), or share it as a public URL.**
>
> Hosting this app publicly:
> - **Violates YouTube's Terms of Service** — Section 5.B explicitly prohibits circumventing access controls or downloading content without YouTube's written permission.
> - **Violates YouTube Music's licensing agreements** with record labels and artists.
> - **May result in DMCA takedown notices** or legal action from rights holders.
> - **May cause your IP / hosting provider to be banned** by Google/YouTube.
> - **Exposes your server to abuse** — anyone could use it to mass-download copyrighted content.
>
> ✅ **This tool is designed exclusively for personal, local use on your own machine.**

---

## 📋 Requirements

| Tool | Version |
|------|---------|
| Python | 3.9+ |
| ffmpeg | Latest |
| yt-dlp | Latest (auto-installed via requirements.txt) |

---

## 🚀 Quick Start

### 1. Install ffmpeg

**Windows:**
```bash
winget install ffmpeg
```

**Mac:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt install ffmpeg
```

Verify: `ffmpeg -version`

### 2. Set Up Python Environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Mac/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Run

```bash
python app.py
```

Open **http://localhost:5000** in your browser.

---

## 🎧 Usage

1. Go to **YouTube Music** or **YouTube** and open any public playlist
2. Copy the URL from the address bar:
   - YouTube Music: `https://music.youtube.com/playlist?list=PLxxxxxx`
   - YouTube: `https://www.youtube.com/playlist?list=PLxxxxxx`
3. Paste the URL into the app and click **Download**
4. Wait for all tracks to download and convert to MP3
5. Click **Download ZIP** — files are auto-deleted from disk after download

---

## 📁 Project Structure

```
ytdl/
├── app.py              # Flask server + yt-dlp download engine
├── templates/
│   └── index.html      # Web UI
├── downloads/          # Temporary download directory (auto-cleaned)
├── requirements.txt
└── .gitignore
```

---

## 🛠 Troubleshooting

**"No MP3s were produced"**
→ FFmpeg is missing or not on PATH. Run `winget install ffmpeg` and restart your terminal.

**"Could not read playlist"**
→ Make sure the playlist is **public** and the URL is correct. Private playlists cannot be accessed.

**Download is slow**
→ yt-dlp fetches and converts each track sequentially. Large playlists may take several minutes.

**yt-dlp errors**
→ Update yt-dlp: `pip install -U yt-dlp` — YouTube frequently changes their internals.

---

## ⚖️ Legal Disclaimer

This tool is intended **strictly for personal use** — downloading content you are legally entitled to access. The author is not responsible for any misuse, copyright infringement, or Terms of Service violations. Always respect copyright law and YouTube's Terms of Service.
