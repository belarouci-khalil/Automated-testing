import os
import struct
import zlib


def ensure_test_assets(base_dir: str) -> dict[str, str]:
    """Create minimal valid PNG and text files for upload tests."""
    os.makedirs(base_dir, exist_ok=True)
    png_path = os.path.join(base_dir, "avatar.png")
    if not os.path.exists(png_path):
        _create_minimal_png(png_path, width=64, height=64, rgb=(66, 133, 244))

    file1_path = os.path.join(base_dir, "attachment_1.txt")
    with open(file1_path, "w", encoding="utf-8") as f:
        f.write("OrangeHRM automated test attachment 1.\n")

    file2_path = os.path.join(base_dir, "attachment_2.txt")
    with open(file2_path, "w", encoding="utf-8") as f:
        f.write("OrangeHRM automated test attachment 2.\n")

    resume_path = os.path.join(base_dir, "candidate_resume.txt")
    with open(resume_path, "w", encoding="utf-8") as f:
        f.write("John Doe - QA Automation Engineer\nSkills: Python, Selenium, Pytest.\n")

    return {
        "image": os.path.abspath(png_path),
        "file1": os.path.abspath(file1_path),
        "file2": os.path.abspath(file2_path),
        "resume": os.path.abspath(resume_path),
    }


def _create_minimal_png(path: str, width: int, height: int, rgb: tuple[int, int, int]) -> None:
    """Write a valid RGB PNG without external dependencies like Pillow."""
    def chunk(chunk_type: bytes, data: bytes) -> bytes:
        c = chunk_type + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)

    r, g, b = rgb
    raw_rows = b"".join(b"\x00" + bytes([r, g, b]) * width for _ in range(height))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(raw_rows)
    png_bytes = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png_bytes)