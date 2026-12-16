"""Command line: python cli.py <link> [--audio] [--out folder] [--max-mb 500]"""
import argparse
import sys

from downloader import download, UnsafeURLError
from downloader.core import DEFAULT_DIR, DEFAULT_MAX_MB

REMINDER = "Reminder: only download your own videos or ones you have permission to save."


def main(argv=None):
    p = argparse.ArgumentParser(description="Save a video as MP4, or its sound as MP3.")
    p.add_argument("url", help="Link to the video, Short or Reel")
    p.add_argument("--audio", action="store_true", help="Save sound only (MP3)")
    p.add_argument("--out", default=str(DEFAULT_DIR), help="Folder to save into")
    p.add_argument("--max-mb", type=int, default=DEFAULT_MAX_MB, help="Size limit in MB")
    args = p.parse_args(argv)

    print(REMINDER)
    try:
        path = download(args.url, "audio" if args.audio else "video", args.out, args.max_mb)
    except UnsafeURLError as e:
        print(f"Blocked: {e}", file=sys.stderr)
        return 2
    except Exception as e:  # noqa: BLE001 - show a simple message
        print(f"Failed: {e}", file=sys.stderr)
        return 1
    print(f"Saved: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
