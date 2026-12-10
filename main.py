"""Run a college group chat demo with a min-heap and a dictionary."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path
import sys

from feed import ChatFeed, Message


def parse_time(value):
    """Convert an HH:MM:SS clock reading to seconds since midnight."""
    if not isinstance(value, str):
        raise ValueError("Use a send time like 10:00:09.")
    fields = value.split(":")
    if len(fields) != 3 or any(len(f) != 2 or not f.isascii() or
                               not f.isdigit() for f in fields):
        raise ValueError("Use a send time like 10:00:09.")
    hours, minutes, seconds = map(int, fields)
    if hours > 23 or minutes > 59 or seconds > 59:
        raise ValueError("Enter a valid time of day.")
    return hours * 3600 + minutes * 60 + seconds


def clock(seconds):
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}"


def chat_line(message):
    return f"{clock(message.time)}  {message.sender}: {message.text}"


def read_messages(lines):
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("Expected a message object.")
            message = Message(id=row["id"], time=parse_time(row["time"]),
                              text=row["text"], sender=row["sender"])
        except (ValueError, KeyError) as error:
            raise ValueError(f"Line {number}: {error}") from error
        yield message


def show_arrival(feed, message):
    decision, ready = feed.receive(message)
    print(f"\nReceived {message.id} | {chat_line(message)}")
    if decision == "duplicate":
        print(f"  Skipped. The hash map already contains {message.id}.")
    elif decision == "late":
        print(f"  Too late. The feed has already closed times before {clock(feed.cutoff)}.")
    else:
        print(f"  Stored {message.id} in the hash map and added it to the heap.")
    for item in ready:
        print(f"  Published  {chat_line(item)}")
    first = feed.next_message()
    if first:
        print(f"  Earliest waiting message: {first.id} at {clock(first.time)}")
    return ready


def show_final_chat(feed, published):
    published.extend(feed.finish())
    print("\nCLASS CHAT  |  end of input")
    for item in published:
        print(chat_line(item))
    if not published:
        print("(No messages)")


def demo(feed):
    print(f"MCA class group | reorder window: {feed.window} seconds")
    published = []
    with Path(__file__).with_name("class_chat.jsonl").open(encoding="utf-8") as source:
        for message in read_messages(source):
            published.extend(show_arrival(feed, message))
    show_final_chat(feed, published)


def live(feed):
    print("MCA class group | live console")
    print("Commands: add, peek, find ID, end")
    published = []
    while True:
        try:
            parts = input("\nchat> ").strip().split(maxsplit=1)
            if parts == ["end"]:
                break
            if parts == ["add"]:
                message = Message(id=input("Message ID: ").strip(),
                                  time=parse_time(input("Time sent (HH:MM:SS): ").strip()),
                                  sender=input("Sender: ").strip(),
                                  text=input("Message: ").strip())
                published.extend(show_arrival(feed, message))
            elif parts == ["peek"]:
                first = feed.next_message()
                print(chat_line(first) if first else "No messages are waiting.")
            elif len(parts) == 2 and parts[0] == "find":
                print(f"{parts[1]} is {feed.status(parts[1])}.")
            elif parts:
                print("Use add, peek, find ID, or end.")
        except ValueError as error:
            print(f"Input error: {error}")
        except EOFError:
            break
    show_final_chat(feed, published)


def stream(feed):
    def write_message(message):
        row = asdict(message)
        row["time"] = clock(message.time)
        print(json.dumps(row, ensure_ascii=False), flush=True)

    for message in read_messages(sys.stdin):
        decision, ready = feed.receive(message)
        if decision != "accepted":
            print(f"{message.id}: {decision}", file=sys.stderr)
        for item in ready:
            write_message(item)
    for item in feed.finish():
        write_message(item)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["demo", "live", "stream"],
                        default="demo", nargs="?")
    parser.add_argument("--window", type=int, default=5,
                        help="Reordering window in message-time seconds (default: 5)")
    args = parser.parse_args()
    try:
        feed = ChatFeed(args.window)
        {"demo": demo, "live": live, "stream": stream}[args.mode](feed)
    except ValueError as error:
        parser.exit(2, f"Input error: {error}\n")


if __name__ == "__main__":
    main()
