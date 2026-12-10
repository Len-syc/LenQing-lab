"""Sync Obsidian's Study/CS into the repository (Python 3.12+). Preview by default."""

import argparse
from collections import defaultdict
from pathlib import Path, PurePosixPath
import posixpath
import re
import sys
from tempfile import NamedTemporaryFile
from urllib.parse import quote


CS_PATH = Path("Study", "CS")
DEFAULT_SOURCE = Path("D:/Documentation/Obsidian Vault") / CS_PATH
DEFAULT_DESTINATION = Path(__file__).resolve().parents[1] / CS_PATH
IMAGE_SUFFIXES = {
    ".apng", ".avif", ".bmp", ".gif", ".ico", ".jpeg", ".jpg", ".png",
    ".svg", ".tif", ".tiff", ".webp",
}
FENCE = re.compile(r"^\ufeff? {0,3}(`{3,}|~{3,})(.*)")
INLINE = re.compile(
    r"(?<!`)(?P<ticks>`+)(?!`).*?(?<!`)(?P=ticks)(?!`)"
    r"|(?P<escaped>\\)?(?P<embed>!)?\[\[(?P<target>[^\[\]|\r\n]+)"
    r"(?:\|(?P<label>[^\[\]\r\n]*))?\]\]"
)
IMAGE_SIZE = re.compile(r"\d+(?:x\d+)?", re.IGNORECASE)


def resolve_image(reference, note, by_path, by_name):
    reference = reference.replace("\\", "/")
    path = posixpath.normpath(reference.lstrip("/"))
    vault_prefix = CS_PATH.as_posix() + "/"
    if path.casefold().startswith(vault_prefix.casefold()):
        path = path[len(vault_prefix):]
        reference = "/" + path

    candidates = [path]
    if not reference.startswith("/"):
        candidates.insert(0, posixpath.normpath(posixpath.join(note.parent, path)))
    for candidate in candidates:
        if image := by_path.get(candidate.casefold()):
            return image

    if not reference.startswith(("/", "./", "../")):
        suffix = "/" + path.casefold()
        matches = [
            image for image in by_name.get(PurePosixPath(path).name.casefold(), ())
            if ("/" + image.as_posix().casefold()).endswith(suffix)
        ]
        if len(matches) == 1:
            return matches[0]
        if matches:
            paths = ", ".join(image.as_posix() for image in matches)
            raise ValueError(f"ambiguous image: {reference} ({paths})")
    raise ValueError(f"image not found in Study/CS: {reference}")


def convert_markdown(text, note, by_path, by_name, errors):
    lines = []
    fence = None
    converted = 0

    for number, line in enumerate(text.splitlines(keepends=True), start=1):
        marker = FENCE.match(line)
        if fence:
            if marker:
                closing, tail = marker.groups()
                if closing[0] == fence[0] and len(closing) >= len(fence) and not tail.strip():
                    fence = None
            lines.append(line)
            continue
        if marker:
            fence = marker[1]
            lines.append(line)
            continue

        def replace_link(match):
            nonlocal converted
            reference = match["target"]
            if not reference or match["escaped"]:
                return match[0]
            reference = reference.strip()
            if PurePosixPath(reference).suffix.casefold() not in IMAGE_SUFFIXES:
                return match[0]
            try:
                image = resolve_image(reference, note, by_path, by_name)
            except ValueError as error:
                errors.append(f"{note.as_posix()}:{number}: {error}")
                return match[0]
            relative = posixpath.relpath(image, start=note.parent)
            label = (match["label"] or "").strip()
            if not label or (match["embed"] and IMAGE_SIZE.fullmatch(label)):
                label = image.stem
            label = re.sub(r"([\\\[\]])", r"\\\1", label)
            converted += 1
            return f"{match['embed'] or ''}[{label}]({quote(relative)})"

        lines.append(INLINE.sub(replace_link, line))
    return "".join(lines), converted


def write_file(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = NamedTemporaryFile(dir=path.parent, prefix=".sync-", delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(content)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def sync(source, destination, apply):
    source = source.resolve(strict=True)
    destination = destination.resolve()
    if not source.is_dir():
        raise ValueError(f"source must be a directory: {source}")
    if source.is_relative_to(destination) or destination.is_relative_to(source):
        raise ValueError("source and destination directories must be separate")

    files = []
    by_path = {}
    by_name = defaultdict(list)
    skipped_executables = 0

    def raise_walk_error(error):
        raise error

    for directory, subdirectories, names in source.walk(on_error=raise_walk_error):
        subdirectories[:] = [
            name for name in subdirectories if not (directory / name).is_junction()
        ]
        for name in names:
            file = directory / name
            if file.is_symlink() or not file.is_file():
                continue
            if file.suffix.casefold() == ".exe":
                skipped_executables += 1
                continue
            relative = file.relative_to(source)
            files.append(relative)
            if file.suffix.casefold() in IMAGE_SUFFIXES:
                image = PurePosixPath(relative.as_posix())
                by_path[image.as_posix().casefold()] = image
                by_name[image.name.casefold()].append(image)

    changes = []
    errors = []
    converted_links = 0
    for relative in sorted(files, key=lambda path: (path.suffix.casefold() == ".md", path)):
        target = destination / relative
        if target.resolve() != target or target.is_symlink():
            raise ValueError(f"linked destination path: {target}")
        content = (source / relative).read_bytes()
        if relative.suffix.casefold() == ".md":
            note = PurePosixPath(relative.as_posix())
            text, count = convert_markdown(content.decode("utf-8"), note, by_path, by_name, errors)
            content = text.encode("utf-8")
            converted_links += count
        exists = target.exists()
        if not exists or target.read_bytes() != content:
            changes.append((relative, content, exists))

    if errors:
        raise ValueError("\n".join(errors))

    print(f"{'Sync' if apply else 'Preview'}: {source} -> {destination}")
    for relative, content, exists in changes:
        if apply:
            write_file(destination / relative, content)
        print(f"{'Update' if exists else 'Add'} {relative.as_posix()}")
    updated = sum(exists for _, _, exists in changes)
    print(f"Files: {len(changes) - updated} added, {updated} updated, "
          f"{len(files) - len(changes)} unchanged, {skipped_executables} .exe skipped")
    print(f"Image links converted from source: {converted_links}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE, help="Obsidian CS directory")
    parser.add_argument("--destination", type=Path, default=DEFAULT_DESTINATION, help="target CS directory")
    parser.add_argument("--apply", action="store_true", help="write changes to the target directory")
    args = parser.parse_args()
    try:
        sync(args.source, args.destination, args.apply)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
