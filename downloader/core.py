"""Core downloader: save a video as MP4 or its sound as MP3.

Safety rules kept here, so the command line and the web page share them:
- only http/https links to public internet hosts are accepted
- files are saved only inside one downloads folder, with safe names
- downloads above a size limit are refused
- one video at a time (no whole playlists)
"""
import ipaddress
import socket
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp

DEFAULT_DIR = Path(__file__).resolve().parent.parent / "downloads"
DEFAULT_MAX_MB = 500
MODES = ("video", "audio")


class UnsafeURLError(ValueError):
    """The link is not a safe public web link."""


def check_url(url: str) -> str:
    """Return the cleaned link, or raise UnsafeURLError."""
    url = (url or "").strip()
    if len(url) > 2000:
        raise UnsafeURLError("Link is too long.")
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise UnsafeURLError("Only http:// or https:// links are allowed.")
    host = parsed.hostname
    if not host:
        raise UnsafeURLError("The link has no website name.")
    try:
        addresses = {info[4][0] for info in socket.getaddrinfo(host, None)}
    except socket.gaierror:
        raise UnsafeURLError(f"Could not find the website '{host}'.")
    for addr in addresses:
        ip = ipaddress.ip_address(addr.split("%")[0])
        if not ip.is_global:
            # Blocks localhost and home/office network addresses.
            raise UnsafeURLError("Links to local or private network addresses are not allowed.")
    return url


def download(url: str, mode: str = "video", out_dir: Path | str = DEFAULT_DIR,
             max_mb: int = DEFAULT_MAX_MB) -> Path:
    """Download one video (mode='video', MP4) or its sound (mode='audio', MP3).

    Returns the path of the saved file.
    """
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    url = check_url(url)
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    opts = {
        "outtmpl": str(out_dir / "%(title).80s_%(id)s.%(ext)s"),
        "restrictfilenames": True,   # plain, safe file names
        "windowsfilenames": True,
        "noplaylist": True,          # one video only
        "max_filesize": max_mb * 1024 * 1024,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
    }
    if mode == "video":
        opts["format"] = "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b"
        opts["merge_output_format"] = "mp4"
        opts["postprocessors"] = [{"key": "FFmpegVideoRemuxer", "preferedformat": "mp4"}]
    else:
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [{"key": "FFmpegExtractAudio",
                                   "preferredcodec": "mp3", "preferredquality": "192"}]

    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        if info is None:
            raise RuntimeError("Nothing was downloaded.")
        if info.get("_type") == "playlist":
            entries = [e for e in info.get("entries") or [] if e]
            if not entries:
                raise RuntimeError("Nothing was downloaded.")
            info = entries[0]
        path = Path(ydl.prepare_filename(info))

    path = path.with_suffix(".mp4" if mode == "video" else ".mp3")
    if not path.exists():
        raise RuntimeError("The file was larger than the size limit, or the download failed.")
    # Make sure the file really is inside the downloads folder.
    if out_dir not in path.resolve().parents:
        path.unlink(missing_ok=True)
        raise RuntimeError("Unsafe file location.")
    return path
