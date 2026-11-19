from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

class RedirectHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(302)
        self.send_header('Location', 'http://127.0.0.1:3000')
        self.end_headers()
    def log_message(self, format, *args):
        return

def run():
    print("Dashboard portal running on http://127.0.0.1:8000 -> redirecting to port 3000")
    server = HTTPServer(('127.0.0.1', 8000), RedirectHandler)
    server.serve_forever()

if __name__ == '__main__':
    run()
