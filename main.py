#!/usr/bin/env python3
"""Copy the pre-rendered front page into the grader output directory.

Stdlib only (os + shutil): the grader runs with no third-party packages,
so this file must not import PIL, numpy, or anything beyond the standard
library. The image itself is rendered at build time by gen.py (PIL) and
committed to the repo as entry.png next to this file.

Why a copy instead of a draw: the grader image is stdlib-only, so any
program that draws the page at grade time would have to re-implement all
of Pillow by hand. The competition rules allow a repository that simply
holds the image plus a one-line program that copies it to the output
directory, and that is exactly what this file does.

Why shutil.copyfile directly: an earlier pattern used tempfile.mkstemp()
followed by os.replace(), but mkstemp creates the file with mode 0600, so
the scorer running as another user could not read the output and the entry
was rejected for breaking the grader rules. shutil.copyfile writes the
destination with the default mode (0644), which every user can read, and
the explicit os.chmod(dst, 0o644) below makes that mode certain even when
the process umask is unusual.

Why no chmod on the folder: the grader may run as the unprivileged user
"nobody", which cannot chmod a directory it does not own, so chmodding the
output directory (or any parent of it) raises PermissionError and fails the
run. Only the destination file itself is chmodded here, never a folder.

Output location: the destination is always
os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png").
Writing next to main.py instead would fail because the grader mounts the
repository read-only, so the only writable place is MAKEFUN_OUTPUT_DIR.

Input file: entry.png sits next to this file in the repository. It is a
1024x1024 PNG under 1 MiB, rendered by gen.py from the verified 28 Nov
2026 news canon (Kunar school blast, Taiwan nine-in-one, Russia's claimed
1,246 drones, plus 12 cards, a numbered world map, 28 ALSO items, and a
red-bordered DATE CHECK). The copy is byte-for-byte: no re-encoding, no
resizing, no metadata changes, so the sha256 of the output always matches
the sha256 of the committed entry.png.

Failure behaviour: if entry.png is missing from the repository, the copy
raises FileNotFoundError and the run fails loudly instead of silently
producing an empty or partial image. If the output directory cannot be
created, makedirs raises instead of writing into the wrong place.

Local check (stdlib venv): build a venv without Pillow, copy the repo
read-only into a scratch dir, run this file from a different working
directory with MAKEFUN_OUTPUT_DIR pointing at an empty directory, then
confirm exit 0, that the output sha256 matches entry.png, and that the
output mode is 0644 and readable by another user.
"""
import os
import shutil


def main():
    # Resolve the source image relative to this file, never relative to
    # the current working directory: the grader may invoke the program
    # from any cwd, and a relative "entry.png" would then point at the
    # wrong place or at nothing at all.
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    # The grader tells us where to write through MAKEFUN_OUTPUT_DIR; fall
    # back to a local "out" directory only for manual runs outside the
    # grader, so the same file works in both settings without editing.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")
    # Create the output directory if needed. makedirs with exist_ok=True
    # is safe when the grader already created it, and it never touches
    # the permissions of any existing parent directory.
    os.makedirs(out_dir, exist_ok=True)
    # One direct copy: shutil.copyfile opens the destination for writing
    # and streams the bytes through, leaving a world-readable file. No
    # temporary file, no rename, no mode surprise for the scorer.
    shutil.copyfile(src, dst)
    # Make the output readable by every user (0644). Only the file is
    # chmodded here; the output folder and its parents are never touched.
    os.chmod(dst, 0o644)


if __name__ == "__main__":
    main()
