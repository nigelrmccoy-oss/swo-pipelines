"""Visual QA screenshot tool for SWO v06.
Usage: python3 tools/shoot_qa.py [prefix] [url]
  prefix: screenshot prefix (default: v06-qa)
  url: base URL (default: http://127.0.0.1:8770/?nohome)

Captures screenshots from the seven v06 QA views and optionally dumps console output.
"""
import time
import subprocess
import os
import re
import sys
from PIL import ImageGrab

def main():
    prefix = sys.argv[1] if len(sys.argv) > 1 else "v06-qa"
    url = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8770/?nohome"

    # Create shots directory if it doesn't exist
    os.makedirs("shots", exist_ok=True)

    # Set environment for display
    env = dict(os.environ, DISPLAY=os.environ.get("DISPLAY", ":0"))

    # Launch Firefox in a new window
    subprocess.run(
        ["setsid", "-f", "firefox", "--new-window", url],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    # Wait for page to load
    time.sleep(5)

    # Define the seven QA views
    views = [
        ("na", "na"),
        ("sarnia", "sarnia"),
        ("dawn", "dawn"),
        ("mtl", "mtl"),
        ("gulf", "gulf"),
        ("alberta", "alberta"),
        ("cushing", "cushing"),
    ]

    # Capture screenshots for each view
    for i, (name, view_id) in enumerate(views, 1):
        # Navigate to view using hash
        subprocess.run(
            ["xdotool", "search", "--name", "Mozilla Firefox", "windowfocus"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        subprocess.run(
            ["xdotool", "key", "Ctrl+L"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        subprocess.run(
            ["xdotool", "type", f"{url}#{view_id}"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        subprocess.run(
            ["xdotool", "key", "Return"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        # Wait for view to settle
        time.sleep(8)

        # Capture screenshot
        screenshot = ImageGrab.grab(xdisplay=env["DISPLAY"])
        screenshot.save(f"shots/{prefix}-{i:02d}-{name}.png")
        print(f"Captured {name} view ({i}/7)")
        time.sleep(2)

    print("All QA screenshots captured successfully.")

if __name__ == "__main__":
    main()
