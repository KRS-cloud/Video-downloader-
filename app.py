"""Simple web page. Run: python app.py, then open http://127.0.0.1:5000"""
from flask import Flask, abort, render_template, request, send_from_directory

from downloader import download, UnsafeURLError
from downloader.core import DEFAULT_DIR

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/")
def start():
    url = request.form.get("url", "")
    mode = "audio" if request.form.get("mode") == "audio" else "video"
    try:
        path = download(url, mode, DEFAULT_DIR)
    except UnsafeURLError as e:
        return render_template("index.html", error=f"Blocked: {e}", url=url), 400
    except Exception as e:  # noqa: BLE001
        return render_template("index.html", error=f"Failed: {e}", url=url), 500
    return render_template("index.html", filename=path.name)


@app.get("/file/<path:name>")
def get_file(name):
    # send_from_directory refuses names that leave the downloads folder.
    if "/" in name or "\\" in name:
        abort(404)
    return send_from_directory(DEFAULT_DIR, name, as_attachment=True)


if __name__ == "__main__":
    # 127.0.0.1 = only reachable from this computer.
    app.run(host="127.0.0.1", port=5000)
