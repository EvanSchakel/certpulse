import ssl
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, format: str, *args: object) -> None:
        return


def serve(port: int, cert_name: str) -> None:
    httpd = HTTPServer(("0.0.0.0", port), Handler)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(f"/certs/{cert_name}.crt", f"/certs/{cert_name}.key")
    httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
    httpd.serve_forever()


if __name__ == "__main__":
    threads = [
        threading.Thread(target=serve, args=(8443, "healthy"), daemon=True),
        threading.Thread(target=serve, args=(8444, "expiring"), daemon=True),
        threading.Thread(target=serve, args=(8445, "expired"), daemon=True),
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
