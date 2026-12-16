import argparse
import json
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog

import requests
from PIL import Image

from config import DEFAULT_PROMPT
from image_utils import open_image


API_URL = "http://127.0.0.1:5000/analyze"


def select_image() -> Path | None:
    root = tk.Tk()
    try:
        root.withdraw()
        filename = filedialog.askopenfilename(
            parent=root,
            title="Select an image to analyze",
            filetypes=[
                (
                    "Image files",
                    ("*.png", "*.jpg", "*.jpeg", "*.webp", "*.gif", "*.bmp", "*.tif", "*.tiff"),
                ),
                ("All files", "*"),
            ],
        )
    finally:
        root.destroy()
    return Path(filename) if filename else None


def save_reconstructed(image: Image.Image, source: Path) -> Path:
    extensions = Image.registered_extensions()
    if image.format in Image.SAVE:
        extension = source.suffix.lower()
        if extensions.get(extension) != image.format:
            extension = next((ext for ext, fmt in extensions.items() if fmt == image.format), ".img")
        output_format = image.format
    else:
        extension = ".png"
        output_format = "PNG"

    output = Path(f"reconstructed_test{extension}")
    if output.resolve() == source.resolve():
        output = Path(f"reconstructed_test_copy{extension}")

    if output_format == "PNG" and image.format != "PNG":
        with image.convert("RGBA") as converted:
            converted.save(output, format=output_format)
    else:
        image.save(output, format=output_format)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description="Pick an image, reconstruct it, and send its raw bytes to Flask.")
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Prompt to send with the image")
    args = parser.parse_args()

    try:
        image_path = select_image()
    except tk.TclError as error:
        print(f"Could not open the image picker: {error}", file=sys.stderr)
        return 1

    if image_path is None:
        print("Image selection canceled.")
        return 0

    try:
        binary_data = image_path.read_bytes()
        with open_image(binary_data) as image:
            width, height = image.size
            print(f"Format: {image.format}, size: {width} x {height}, mode: {image.mode}")
            output_path = save_reconstructed(image, image_path)
        print(f"Reconstructed copy: {output_path}")
    except (OSError, ValueError) as error:
        print(f"Image round-trip failed: {error}", file=sys.stderr)
        return 1

    try:
        response = requests.post(
            API_URL,
            data=binary_data,
            headers={"Content-Type": "application/octet-stream"},
            params={"prompt": args.prompt},
            timeout=120,
        )
        print(f"HTTP status: {response.status_code}")
        print(json.dumps(response.json(), indent=2))
    except requests.exceptions.JSONDecodeError:
        print("The server returned a response that could not be decoded as JSON.", file=sys.stderr)
        return 1
    except requests.RequestException as error:
        print(f"API request failed: {error}", file=sys.stderr)
        return 1

    return 0 if response.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
