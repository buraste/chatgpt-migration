#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import os
import sys
import math
from datetime import datetime


def extract_timestamp(conversation: dict) -> float:
    """
    Returns update_time if present; otherwise create_time.
    If neither is found, defaults to 0.0 (epoch).
    """
    update_time = conversation.get("update_time")
    if update_time is not None:
        return update_time
    create_time = conversation.get("create_time")
    return create_time if create_time is not None else 0.0


def format_date_from_timestamp(ts: float) -> str:
    """
    Given a Unix timestamp in seconds (float),
    return a string in 'DD.MM.YYYY' format.
    """
    dt = datetime.utcfromtimestamp(ts)
    return dt.strftime("%d.%m.%Y")


def load_conversations(input_json_path: str):
    """
    Loads conversations from the given JSON path.
    Supports:
      - A top-level list of conversations, or
      - An object with a 'conversations' list.
    """
    with open(input_json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        # Common export formats often wrap under 'conversations'
        if "conversations" in data and isinstance(data["conversations"], list):
            return data["conversations"]

    raise ValueError("Unsupported conversations.json format: expected a list or an object with a 'conversations' list.")


def main():
    # Default file to read from
    input_json_path = "conversations.json"

    # If the user supplies a different input file, use it
    if len(sys.argv) > 1:
        input_json_path = sys.argv[1]

    conversations = load_conversations(input_json_path)

    # Sort conversations in reverse chronological order (newest first)
    conversations.sort(key=extract_timestamp, reverse=True)

    n = len(conversations)
    if n == 0:
        print("No conversations found.")
        return

    # Compute chunk size so that total files <= 10
    # If n <= 10 => chunk_size = 1 (one conversation per file, <=10 files)
    # If n > 10  => chunk_size = ceil(n / 10), ensuring <=10 files
    chunk_size = 1 if n <= 10 else math.ceil(n / 10)
    total_parts = math.ceil(n / chunk_size)

    # Create the output folder "conversations" in the same directory as the script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_folder = os.path.join(script_dir, "conversations")
    os.makedirs(output_folder, exist_ok=True)

    # Write each chunk to its own file
    for part_idx in range(total_parts):
        start = part_idx * chunk_size
        end = min(start + chunk_size, n)
        chunk = conversations[start:end]

        # Date range for this chunk (newest at index 0)
        newest_ts = extract_timestamp(chunk[0])
        oldest_ts = extract_timestamp(chunk[-1])
        newest_date = format_date_from_timestamp(newest_ts)
        oldest_date = format_date_from_timestamp(oldest_ts)

        filename = f"conversations_part_{part_idx + 1:02d}_of_{total_parts:02d}_{newest_date}_to_{oldest_date}.json"
        filepath = os.path.join(output_folder, filename)

        with open(filepath, 'w', encoding='utf-8') as outfile:
            json.dump(chunk, outfile, ensure_ascii=False, indent=2)

        print(f"Saved: {filename} ({end - start} items)")

if __name__ == "__main__":
    main()