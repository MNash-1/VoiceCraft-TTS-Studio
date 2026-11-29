"""Vercel entrypoint serving VoiceCraft TTS Studio."""

import os
import mimetypes

WEB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")


def app(environ, start_response):
    path = environ.get("PATH_INFO", "/").lstrip("/")
    if not path or path == "":
        path = "index.html"

    # API health check
    if path == "api/health":
        body = b'{"status": "ok", "platform": "vercel"}'
        start_response("200 OK", [
            ("Content-Type", "application/json"),
            ("Content-Length", str(len(body))),
            ("Access-Control-Allow-Origin", "*")
        ])
        return [body]

    file_path = os.path.join(WEB_DIR, path)

    # Security check: prevent directory traversal
    if not os.path.abspath(file_path).startswith(WEB_DIR):
        file_path = os.path.join(WEB_DIR, "index.html")

    # If file doesn't exist, fallback to index.html (SPA routing)
    if not os.path.isfile(file_path):
        file_path = os.path.join(WEB_DIR, "index.html")

    mime_type, _ = mimetypes.guess_type(file_path)
    if not mime_type:
        mime_type = "text/html"
    if file_path.endswith(".css"):
        mime_type = "text/css"
    elif file_path.endswith(".js"):
        mime_type = "application/javascript"

    try:
        with open(file_path, "rb") as f:
            content = f.read()

        start_response("200 OK", [
            ("Content-Type", mime_type),
            ("Content-Length", str(len(content))),
            ("Access-Control-Allow-Origin", "*"),
            ("Cache-Control", "public, max-age=3600")
        ])
        return [content]
    except Exception as e:
        err_body = f"Internal Server Error: {e}".encode("utf-8")
        start_response("500 Internal Server Error", [
            ("Content-Type", "text/plain"),
            ("Content-Length", str(len(err_body)))
        ])
        return [err_body]


# For local execution testing
if __name__ == "__main__":
    from wsgiref.simple_server import make_server
    port = 8000
    with make_server("", port, app) as httpd:
        print(f"Serving at http://localhost:{port}")
        httpd.serve_forever()
