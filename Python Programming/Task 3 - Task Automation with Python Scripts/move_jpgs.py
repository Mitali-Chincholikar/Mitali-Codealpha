"""
Move all .jpg files into a new folder - CodeAlpha Python Task 3
(Idea 1 of the three the PDF gave)

My Downloads folder is a mess, so this is the one I actually wanted to write.

Run it:
    python move_jpgs.py
    python move_jpgs.py path/to/some/folder
"""

import os
import shutil
import sys

# Any of these extensions counts as a jpg.
JPG_EXTS = (".jpg", ".jpeg")


def move_jpgs(source):
    if not os.path.isdir(source):
        print("'%s' isn't a folder I can find." % source)
        return

    # The new folder sits inside the source folder, and we skip it while
    # scanning so the script can be run twice without any trouble.
    dest = os.path.join(source, "jpgs_only")

    files = [
        f for f in os.listdir(source)
        if os.path.isfile(os.path.join(source, f))
        and f.lower().endswith(JPG_EXTS)
    ]

    if not files:
        print("No .jpg files in '%s'. Nothing to do." % source)
        return

    os.makedirs(dest, exist_ok=True)

    moved = 0
    for name in files:
        src_path = os.path.join(source, name)
        dst_path = os.path.join(dest, name)

        # Don't silently overwrite a photo that's already there.
        if os.path.exists(dst_path):
            base, ext = os.path.splitext(name)
            n = 1
            while os.path.exists(os.path.join(dest, "%s_%d%s" % (base, n, ext))):
                n += 1
            dst_path = os.path.join(dest, "%s_%d%s" % (base, n, ext))

        shutil.move(src_path, dst_path)
        print("  moved %s" % name)
        moved += 1

    print("\nMoved %d file%s to %s"
          % (moved, "" if moved == 1 else "s", dest))


def main():
    if len(sys.argv) > 1:
        source = sys.argv[1]
    else:
        # Just pressing Enter uses the folder the script is sitting in.
        default = os.path.dirname(os.path.abspath(__file__))
        typed = input("Which folder? [Enter = this folder]\n> ").strip()
        source = typed if typed else default

    move_jpgs(os.path.expanduser(source))


if __name__ == "__main__":
    main()
