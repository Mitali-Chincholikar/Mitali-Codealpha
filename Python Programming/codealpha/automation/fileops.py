"""Moving files around safely.

The naive version of this script is four lines and loses data the first time
two folders contain a photo with the same name. This one plans every move up
front, refuses to overwrite anything, and supports a dry run so you can see
what would happen before anything actually moves.
"""

import shutil
from dataclasses import dataclass, field
from pathlib import Path

IMAGE_EXTS = (".jpg", ".jpeg")
DEFAULT_DEST_NAME = "jpgs_only"


@dataclass
class MoveResult:
    moved: list = field(default_factory=list)      # (source, destination)
    skipped: list = field(default_factory=list)    # (source, reason)
    dry_run: bool = False
    dest: Path = None

    @property
    def moved_count(self):
        return len(self.moved)

    @property
    def skipped_count(self):
        return len(self.skipped)


def find_images(source, recursive=False, exclude=None):
    """Every .jpg/.jpeg in source (or under it), sorted for stable output.

    ``exclude`` skips a folder - normally the destination - so running the
    script twice doesn't try to move files it already moved.
    """
    source = Path(source).resolve()
    if not source.is_dir():
        raise NotADirectoryError("not a folder: %s" % source)

    exclude = Path(exclude).resolve() if exclude else None
    candidates = source.rglob("*") if recursive else source.iterdir()

    images = []
    for path in candidates:
        if not path.is_file():
            continue
        if path.suffix.lower() not in IMAGE_EXTS:
            continue
        if exclude and exclude in path.parents:
            continue
        images.append(path)

    return sorted(images)


def plan_moves(sources, dest_dir):
    """Work out every source -> destination pair, resolving name clashes.

    Collisions are tracked in memory as well as on disk, because two source
    files with the same name must not both be planned onto one destination.
    """
    dest_dir = Path(dest_dir)
    taken = set()
    plan = []

    for source in sources:
        source = Path(source)
        candidate = dest_dir / source.name
        counter = 1
        while candidate.exists() or candidate in taken:
            candidate = dest_dir / ("%s_%d%s" % (source.stem, counter, source.suffix))
            counter += 1
        taken.add(candidate)
        plan.append((source, candidate))

    return plan


def move_images(source, dest=None, dry_run=False, recursive=False):
    """Move matching images into dest and report what happened."""
    source = Path(source).resolve()
    dest_dir = Path(dest).resolve() if dest else source / DEFAULT_DEST_NAME

    sources = find_images(source, recursive=recursive, exclude=dest_dir)
    result = MoveResult(dry_run=dry_run, dest=dest_dir)

    if not sources:
        return result

    plan = plan_moves(sources, dest_dir)

    if not dry_run:
        dest_dir.mkdir(parents=True, exist_ok=True)

    for src, dst in plan:
        if dry_run:
            result.moved.append((src, dst))
            continue
        try:
            shutil.move(str(src), str(dst))
        except (OSError, shutil.Error) as exc:
            result.skipped.append((src, str(exc)))
        else:
            result.moved.append((src, dst))

    return result


def human_size(num_bytes):
    """Format a byte count for a summary line."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB"):
        if size < 1024:
            return ("%.0f %s" if unit == "B" else "%.1f %s") % (size, unit)
        size /= 1024
    return "%.1f GB" % size
