import sys
import json
import shutil
import threading
import subprocess
import uuid
import zipfile
from flask import Flask, request, jsonify, send_file, render_template
from pathlib import Path

app = Flask(__name__)

DOWNLOAD_BASE = Path("downloads")
DOWNLOAD_BASE.mkdir(exist_ok=True)

jobs = {}

# Use python -m yt_dlp so it always works regardless of PATH
YT = [sys.executable, "-m", "yt_dlp"]


def fetch_tracks(url):
    """Get track list from playlist without downloading."""
    result = subprocess.run(
        YT + ["--flat-playlist", "--print", "%(title)s|||%(id)s", "--no-warnings", url],
        capture_output=True, text=True, timeout=60
    )
    tracks = []
    for line in result.stdout.strip().splitlines():
        if "|||" in line:
            title, vid_id = line.split("|||", 1)
            tracks.append({"title": title.strip(), "id": vid_id.strip()})
    return tracks


def run_download(job_id, playlist_url):
    job = jobs[job_id]
    job_dir = DOWNLOAD_BASE / job_id
    job_dir.mkdir(exist_ok=True)

    try:
        # Step 1: fetch track list
        job["status"] = "Fetching playlist..."
        job["progress"] = 3
        tracks = fetch_tracks(playlist_url)

        if not tracks:
            job["error"] = "Could not read playlist. Make sure it's a public YouTube Music playlist URL."
            job["done"] = True
            return

        job["songs"] = [t["title"] for t in tracks]
        job["total"] = len(tracks)
        job["status"] = f"Found {len(tracks)} tracks. Downloading..."
        job["progress"] = 8

        # Step 2: download and convert to mp3
        proc = subprocess.Popen(
            YT + [
                "--extract-audio",
                "--audio-format", "mp3",
                "--audio-quality", "0",
                "--output", str(job_dir / "%(playlist_index)s - %(title)s.%(ext)s"),
                "--no-warnings",
                "--newline",
                playlist_url
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True, bufsize=1,
            encoding="utf-8", errors="replace"
        )

        downloaded = 0
        total = job["total"] or 1

        for line in proc.stdout:
            line = line.strip()
            if "[ExtractAudio]" in line:
                downloaded += 1
                job["downloaded"] = downloaded
                job["progress"] = min(93, 8 + int((downloaded / total) * 85))
                job["status"] = f"Converting {downloaded}/{total}..."
                # Add song name to confirmed list
                job["done_songs"] = job.get("done_songs", []) + [job["songs"][downloaded - 1] if downloaded - 1 < len(job["songs"]) else ""]

        proc.wait()

        # Step 3: zip everything
        mp3_files = list(job_dir.glob("*.mp3"))
        if not mp3_files:
            job["error"] = "No MP3s were produced. ffmpeg might be missing — run: winget install ffmpeg"
            job["done"] = True
            return

        job["status"] = "Zipping files..."
        job["progress"] = 95

        zip_path = DOWNLOAD_BASE / f"{job_id}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for mp3 in sorted(mp3_files):
                zf.write(mp3, mp3.name)

        job["zip_path"] = str(zip_path)
        job["zip_size"] = round(zip_path.stat().st_size / (1024 * 1024), 1)
        job["track_count"] = len(mp3_files)
        job["progress"] = 100
        job["status"] = "Done!"
        job["done"] = True

    except subprocess.TimeoutExpired:
        job["error"] = "Timed out fetching playlist."
        job["done"] = True
    except Exception as e:
        job["error"] = str(e)
        job["done"] = True
    finally:
        if job_dir.exists():
            shutil.rmtree(job_dir, ignore_errors=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/start", methods=["POST"])
def start():
    data = request.json or {}
    url = data.get("url", "").strip()
    if not url or ("youtube.com" not in url and "music.youtube" not in url):
        return jsonify({"error": "Please enter a valid YouTube Music playlist URL"}), 400

    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {
        "status": "Starting...", "progress": 0,
        "songs": [], "done_songs": [],
        "total": 0, "downloaded": 0,
        "done": False, "error": None,
        "zip_path": None, "zip_size": None, "track_count": 0
    }
    threading.Thread(target=run_download, args=(job_id, url), daemon=True).start()
    return jsonify({"job_id": job_id})


@app.route("/api/status/<job_id>")
def status(job_id):
    job = jobs.get(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    return jsonify(job)


@app.route("/api/download/<job_id>")
def download(job_id):
    job = jobs.get(job_id)
    if not job or not job.get("zip_path"):
        return jsonify({"error": "Not ready"}), 404
    zip_path = Path(job["zip_path"])
    if not zip_path.exists():
        return jsonify({"error": "File not found"}), 404

    resp = send_file(zip_path, as_attachment=True, download_name="playlist.zip")

    @resp.call_on_close
    def cleanup():
        try:
            zip_path.unlink(missing_ok=True)
            jobs.pop(job_id, None)
        except Exception:
            pass

    return resp


if __name__ == "__main__":
    print(f"\n  PlayDrop running at http://localhost:5000\n")
    app.run(debug=False, port=5000)
