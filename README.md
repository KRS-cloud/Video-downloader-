# Video Downloader

Paste a link to a video, Short or Reel and save it as **MP4 video** or **MP3 sound**.
Works with the many sites supported by [yt-dlp](https://github.com/yt-dlp/yt-dlp).

> **Please be fair:** only download your own videos, or ones you have permission to save.
> Many sites (for example YouTube and Instagram) do not allow downloading in their terms.

## Setup (one time)

1. Install **Python 3.10+** and **ffmpeg** (ffmpeg joins video + sound and makes MP3s).
   - Windows: `winget install ffmpeg` · Mac: `brew install ffmpeg` · Linux: `sudo apt install ffmpeg`
2. In this folder:
   ```
   python -m venv .venv
   .venv\Scripts\activate        (Windows)
   source .venv/bin/activate     (Mac / Linux)
   pip install -r requirements.txt
   ```

## Use it

**Web page**
```
python app.py
```
Open http://127.0.0.1:5000, paste a link, click **Download video** or **Download sound**.

**Command line**
```
python cli.py "https://link-to-video"            # MP4 video
python cli.py "https://link-to-video" --audio    # MP3 sound
```
Files are saved in the `downloads` folder.

## Safety built in

- Only `http://` and `https://` links are accepted. Links to your own computer or home network are blocked.
- Files are saved only inside the `downloads` folder, with plain, safe file names.
- Downloads bigger than 500 MB are refused (change with `--max-mb`).
- Only one video at a time, never a whole playlist.
- The web page only runs on your own computer (127.0.0.1), not on the internet.
- Keep it updated: `pip install -U yt-dlp` (sites change often).

## Tests
```
pip install pytest
python -m pytest tests
```
