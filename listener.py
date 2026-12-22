from config import PORT
from webhook import WebhookHandler
from http.server import HTTPServer

def main():
    with HTTPServer(("0.0.0.0", PORT), WebhookHandler) as server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Shutting down listener.")

if __name__ == "__main__":
    main()
