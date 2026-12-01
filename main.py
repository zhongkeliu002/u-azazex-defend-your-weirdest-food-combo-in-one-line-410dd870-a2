"""Write one fixed line to ``entry.txt`` and verify it on disk.

The output directory comes from ``MAKEFUN_OUTPUT_DIR`` (falling back to
``/output`` when the variable is unset or empty). The entry is written to a
temporary file first, flushed to disk, and then renamed into place, so a
reader never sees a half-written file. Only the standard library is used;
there is no network access and nothing random.
"""
import os


ENTRY = 'Pickles in a milkshake is not a mistake, it is a salad and a dessert that finally stopped pretending to hate each other and eloped in my blender.'


MAX_CHARS = 199


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Stage the write in a sibling temp file so the final rename is atomic.
    tmp_name = ".entry.txt.tmp.%d" % os.getpid()
    tmp_path = os.path.join(out_dir, tmp_name)
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(ENTRY)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, path)
    # Read the file back and check it matches exactly: valid UTF-8,
    # non-empty, and no longer than the allowed character limit.
    with open(path, encoding="utf-8") as f:
        written = f.read()
    if written != ENTRY:
        raise SystemExit("entry.txt read-back mismatch")
    if not written or not written.strip() or len(written) > MAX_CHARS:
        raise SystemExit("entry.txt failed read-back check")


if __name__ == "__main__":
    main()
