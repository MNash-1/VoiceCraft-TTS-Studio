"""Lightweight HTTP server for Text-to-Speech Web Frontend and API with Auth."""

import http.server
import socketserver
import os
import json
import tempfile
import urllib.parse
from tts.edge_engine import EdgeEngine
from tts.gtts_engine import GttsEngine
try:
    from tts.sapi_engine import SapiEngine
except Exception:
    SapiEngine = None

import auth

PORT = int(os.environ.get("PORT", 8000))
WEB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")


class TtsRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    def _send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()
        self.wfile.write(body)

    def _get_auth_user(self):
        auth_header = self.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ", 1)[1].strip()
            return auth.get_user_by_token(token), token
        return None, None

    def _read_json_body(self):
        content_len = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_len)
        try:
            return json.loads(post_data.decode("utf-8"))
        except Exception:
            return None

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/health":
            self._send_json({"status": "ok", "version": "2.0"})
            return

        if path == "/api/auth/me":
            user, _ = self._get_auth_user()
            if not user:
                self._send_json({"error": "Unauthorized"}, 401)
                return
            self._send_json({"user": user})
            return

        if path == "/api/scripts":
            user, _ = self._get_auth_user()
            if not user:
                self._send_json({"error": "Unauthorized"}, 401)
                return
            scripts = auth.get_user_scripts(user["id"])
            self._send_json({"scripts": scripts})
            return

        super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        # 1. Auth: Register
        if path == "/api/auth/register":
            data = self._read_json_body()
            if not data:
                self._send_json({"error": "Invalid request body"}, 400)
                return
            res = auth.register_user(data.get("email", ""), data.get("password", ""))
            status = 200 if "success" in res else 400
            self._send_json(res, status)
            return

        # 2. Auth: Login
        if path == "/api/auth/login":
            data = self._read_json_body()
            if not data:
                self._send_json({"error": "Invalid request body"}, 400)
                return
            res = auth.login_user(data.get("email", ""), data.get("password", ""))
            status = 200 if "success" in res else 400
            self._send_json(res, status)
            return

        # 3. Auth: Logout
        if path == "/api/auth/logout":
            _, token = self._get_auth_user()
            if token:
                auth.logout_user(token)
            self._send_json({"success": True})
            return

        # 4. Save Script
        if path == "/api/scripts":
            user, _ = self._get_auth_user()
            if not user:
                self._send_json({"error": "Sign in required to save scripts"}, 401)
                return
            data = self._read_json_body()
            if not data:
                self._send_json({"error": "Invalid request body"}, 400)
                return
            res = auth.save_user_script(
                user_id=user["id"],
                title=data.get("title", "Untitled Script"),
                content=data.get("content", ""),
                voice=data.get("voice", "")
            )
            status = 200 if "success" in res else 400
            self._send_json(res, status)
            return

        # 5. Delete Script (via POST /api/scripts/delete or DELETE)
        if path.startswith("/api/scripts/delete/"):
            user, _ = self._get_auth_user()
            if not user:
                self._send_json({"error": "Unauthorized"}, 401)
                return
            try:
                script_id = int(path.split("/")[-1])
                success = auth.delete_user_script(user["id"], script_id)
                self._send_json({"success": success})
            except Exception as e:
                self._send_json({"error": str(e)}, 400)
            return

        # 6. Audio Generation
        if path == "/api/tts":
            data = self._read_json_body()
            if not data:
                self.send_error(400, "Invalid JSON payload")
                return

            text = data.get("text", "").strip()
            if not text:
                self.send_error(400, "No text provided")
                return

            engine_type = data.get("engine", "edge").lower()
            voice = data.get("voice", EdgeEngine.DEFAULT_VOICE)
            rate = data.get("rate", "+0%")

            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3" if engine_type != "sapi" else ".wav") as tmp:
                temp_path = tmp.name

            try:
                if engine_type == "gtts":
                    engine = GttsEngine(lang=data.get("lang", "en"))
                    engine.save_to_file(text, temp_path)
                    mime = "audio/mpeg"
                elif engine_type == "sapi" and SapiEngine:
                    engine = SapiEngine()
                    engine.save_to_file(text, temp_path)
                    mime = "audio/wav"
                else:
                    # Edge Neural TTS (default)
                    engine = EdgeEngine(voice=voice, rate=rate)
                    engine.save_to_file(text, temp_path)
                    mime = "audio/mpeg"

                with open(temp_path, "rb") as f:
                    audio_bytes = f.read()

                self.send_response(200)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(len(audio_bytes)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(audio_bytes)
            except Exception as e:
                self.send_error(500, f"Speech generation error: {e}")
            finally:
                if os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                    except Exception:
                        pass
            return

        super().do_POST()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS, DELETE")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()


import socket

class DualStackServer(http.server.ThreadingHTTPServer):
    def server_bind(self):
        try:
            self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        except Exception:
            pass
        super().server_bind()


def run_server():
    DualStackServer.allow_reuse_address = True
    server_address = ("", PORT)
    try:
        DualStackServer.address_family = socket.AF_INET6
        httpd = DualStackServer(server_address, TtsRequestHandler)
    except Exception:
        DualStackServer.address_family = socket.AF_INET
        httpd = DualStackServer(server_address, TtsRequestHandler)

    with httpd:
        print(f"\n[VoiceCraft TTS Studio Web Server running at http://127.0.0.1:{PORT}]", flush=True)
        print(f"Available at http://localhost:{PORT} and http://127.0.0.1:{PORT}", flush=True)
        print("Press Ctrl+C to stop.\n", flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")


if __name__ == "__main__":
    run_server()
