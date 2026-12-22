from config import PORT
from webhook import WebhookHandler
from http.server import HTTPServer

def main():
    server = HTTPServer(("0.0.0.0", PORT), WebhookHandler)
    server.serve_forever()

if __name__ == "__main__":
    main()
