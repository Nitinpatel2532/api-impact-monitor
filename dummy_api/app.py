"""A small API for the demo. Change its response and see what the monitor finds.

GET  /products   the current response
PUT  /products   replace the response with the JSON you send
PUT  /status     {"status": 500} makes GET /products fail, 200 makes it work again
POST /reset      go back to the first response and status

Everything is kept in memory, so a restart also resets it.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DEFAULT_RESPONSE = {
    "data": {
        "price": 100,
        "currency": "INR",
        "email": "shop@example.com",
        "items": [
            {"name": "Pen", "price": 10, "qty": 5},
            {"name": "Notebook", "price": 40, "qty": 2},
        ],
    }
}

state = {"status": 200, "response": DEFAULT_RESPONSE}


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length))

    def do_GET(self):
        if self.path != "/products":
            self.send_json(404, {"error": "Not found"})
        elif state["status"] == 200:
            self.send_json(200, state["response"])
        else:
            self.send_json(state["status"], {"error": "The API is down"})

    def do_PUT(self):
        try:
            data = self.read_json()
        except ValueError:
            self.send_json(400, {"error": "Body must be valid JSON"})
            return

        if self.path == "/products":
            state["response"] = data
            self.send_json(200, data)
        elif self.path == "/status":
            status = data.get("status") if isinstance(data, dict) else None
            if type(status) is not int or not 200 <= status <= 599:
                self.send_json(400, {"error": "status must be a number from 200 to 599"})
                return
            state["status"] = status
            self.send_json(200, {"status": status})
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/reset":
            self.send_json(404, {"error": "Not found"})
            return
        state.update(status=200, response=DEFAULT_RESPONSE)
        self.send_json(200, DEFAULT_RESPONSE)


if __name__ == "__main__":
    print("Dummy API is running on port 9000")
    ThreadingHTTPServer(("0.0.0.0", 9000), Handler).serve_forever()
