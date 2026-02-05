"""
Legacy user data loader module.

This module provides functionality to load and filter user data from JSON files,
returning only active users for further processing.
"""

import json
from typing import Any


def loadUsers(file: str) -> list[dict[str, Any]]:
    """
    Load active users from a JSON file.

    Args:
        file: Path to the JSON file containing user data.

    Returns:
        A list of dictionaries representing active users. Returns an empty list
        if the file is not found or contains invalid JSON.

    Note:
        Only users with 'active' field set to True are included in the result.
    """
    try:
        with open(file, "r", encoding="utf-8") as f:
            users = json.load(f)  # Direct JSON parsing from file object
    except FileNotFoundError:
        print(f"File {file} not found.")
        return []
    except json.JSONDecodeError:
        print(f"Error decoding JSON from file {file}.")
        return []

    # Filter active users using list comprehension for better performance
    return [user for user in users if user.get("active") is True]