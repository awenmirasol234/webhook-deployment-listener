from datetime import datetime, timezone

def main():
    timestamp = datetime.now(timezone.utc)
    formatted_timestamp = (
        f"{timestamp.strftime('%B')} {timestamp.day}, {timestamp.year} - "
        f"{timestamp.strftime('%I:%M:%S %p').lstrip('0')}"
    )
    print(f"Test deployment executed at {formatted_timestamp}", flush=True)

if __name__ == "__main__":
    main()
