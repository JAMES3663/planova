

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import urllib.request

class PlanovaHandler(BaseHTTPRequestHandler):

    def send_json(self, status, data):
        output = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(output)))
        self.end_headers()
        self.wfile.write(output)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        if self.path != "/chat":
            self.send_json(404, {"error": "Not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))
            message = data.get("message", "").strip()

            if not message:
                self.send_json(400, {"error": "Message is empty"})
                return

            payload = json.dumps({
                "model": "llama3.2",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are Planova, a helpful personal assistant. Be clear, organised, polite and concise."
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                "stream": False
            }).encode("utf-8")

            request = urllib.request.Request(
                "http://127.0.0.1:11434/api/chat",
                data=payload,
                headers={"Content-Type": "application/json"}
            )

            with urllib.request.urlopen(request, timeout=120) as response:
                result = json.loads(response.read())

            self.send_json(200, {
                "reply": result["message"]["content"]
            })

        except Exception as error:
            self.send_json(500, {"error": str(error)})


server = HTTPServer(("127.0.0.1", 8000), PlanovaHandler)

print("Planova AI server running at http://127.0.0.1:8000")

server.serve_forever()
