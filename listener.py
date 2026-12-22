from config import PORT
from webhook import WebhookHandler
from http.server import HTTPServer

def main():
    with HTTPServer(("0.0.0.0", PORT), WebhookHandler) as server:
        print(f"Listening on port {PORT}. Press Ctrl+C to stop.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Shutting down listener.")

if __name__ == "__main__":
    main()
