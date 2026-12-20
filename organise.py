"""organise.py: sort the loose files in a folder into sub-folders by type, and log every move.

    python make_practice_copy.py                            a fresh copy of the practice folder to work on
    python organise.py practice/messy_folder --dry-run      show what would happen; move nothing
    python organise.py practice/messy_folder                move the files and add them to the log

Only the files directly inside the folder are sorted. Sub-folders, and everything in them, stay as they
are. Hidden files (the name starts with a dot) are left alone. Nothing is ever overwritten: a name that is
taken gets a number, such as logo (2).png. Each run adds its lines to organiser-log.txt.

Done for you: CATEGORIES, check_safe(), describe(), Log and main().
Yours: TODO 1 to TODO 5. Run "python check.py" after each one.
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

LOG_NAME = 'organiser-log.txt'
OTHER = 'Other'             # the sub-folder for files with no extension, or one not in CATEGORIES

# Each sub-folder and the extensions that go into it, in lowercase. Add your own.
CATEGORIES = {
    'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp', '.heic'],
    'Documents': ['.pdf', '.doc', '.docx', '.txt', '.md', '.csv', '.xlsx', '.pptx', '.odt'],
    'Audio': ['.mp3', '.wav', '.m4a', '.aac', '.ogg', '.flac'],
    'Videos': ['.mp4', '.mov', '.mkv', '.avi', '.webm'],
    'Code': ['.py', '.html', '.css', '.js', '.json', '.ipynb'],
    'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz'],
}


class UnsafeFolder(Exception):
    """A folder the organiser must not touch."""


def check_safe(folder: Path) -> Path:
    """Refuse the folders where a mistake would hurt, and return the full path. Done for you."""
    folder = folder.expanduser().resolve()
    if not folder.is_dir():
        raise UnsafeFolder(f'there is no folder called {folder.name!r} here.')
    home = Path.home().resolve()
    personal = {home} | {home / name for name in ('Desktop', 'Documents', 'Downloads', 'Pictures', 'Music',
                                                  'Videos', 'OneDrive')}
    if folder in personal or folder.parent == folder:
        raise UnsafeFolder(f'{folder.name or folder} holds your own files. Practise on a copy of the practice '
                           'folder: python make_practice_copy.py')
    if (folder / Path(__file__).name).exists():
        raise UnsafeFolder('that is the project folder itself. Give the folder to tidy, such as '
                           'practice/messy_folder')
    return folder


def describe(source: Path, target: Path) -> str:
    """'app.js -> Code', or 'LOGO.PNG -> Images/LOGO (2).PNG' when the name had to change. Done for you."""
    where = target.parent.name if target.name == source.name else f'{target.parent.name}/{target.name}'
    return f'{source.name} -> {where}'


class Log:
    """Adds time-stamped lines to the log file, one line at a time. Done for you."""

    def __init__(self, path: Path):
        self.path = path

    def write(self, kind: str, text: str):
        with self.path.open('a', encoding='utf-8') as log:
            log.write(f'{datetime.now():%Y-%m-%d %H:%M:%S}  {kind:<6} {text}\n')


# ------------------------------------------------------------------------------ TODO 1: which sub-folder?
def category_for(path: Path) -> str:
    """The sub-folder for a file, from its extension in lowercase: LOGO.PNG and logo.png both go to Images.
    A file with no extension, or with one that is not in CATEGORIES, goes to OTHER."""
    extension = path.suffix.lower()

    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category

    return OTHER


# ------------------------------------------------------------------------------ TODO 2: what to sort
def files_to_sort(folder: Path) -> list[Path]:
    """The files directly inside folder, sorted by name with capitals ignored. Leave out sub-folders and
    hidden files (the name starts with a dot)."""
    return sorted(
        [
            p for p in folder.iterdir()
            if p.is_file() and not p.name.startswith('.')
        ],
        key=lambda p: p.name.lower()
    )


# ------------------------------------------------------------------------------ TODO 3: never overwrite
def free_name(folder: Path, name: str, taken: set[str]) -> str:
    """A name nobody uses yet in folder: name itself if it is free, or else 'logo (2).png', 'logo (3).png'
    and so on. Compare names in lowercase: Windows treats logo.png and LOGO.PNG as the same file.
    folder may not exist yet. taken holds the lowercase names this run has already given out in that
    folder; add the name you choose to it."""
    candidate = name
    original = Path(name)
    stem = original.stem
    suffix = original.suffix
    number = 2

    while candidate.lower() in taken or (folder / candidate).exists():
        candidate = f"{stem} ({number}){suffix}"
        number += 1

    taken.add(candidate.lower())
    return candidate


# ------------------------------------------------------------------------------ TODO 4: the plan
def plan_moves(folder: Path) -> list[tuple[Path, Path]]:
    """A list of (file, where it goes) for every file to sort: folder / category / a free name.
    Plan only: nothing is moved here."""
    moves = []
    taken_by_folder = {}

    for source in files_to_sort(folder):
        category = category_for(source)
        destination_folder = folder / category

        if category not in taken_by_folder:
            taken_by_folder[category] = {
                p.name.lower() for p in destination_folder.iterdir()
            } if destination_folder.is_dir() else set()

        taken = taken_by_folder[category]
        available_name = free_name(destination_folder, source.name, taken)
        target = destination_folder / available_name

        moves.append((source, target))

    return moves


# ------------------------------------------------------------------------------ TODO 5: move and log
def apply_moves(moves: list[tuple[Path, Path]], log: Log | None) -> tuple[int, int]:
    """Carry out the plan and return (files moved, errors).
    log is None for a dry run: print '  would move  ' and describe(file, target) for each file, and change
    nothing. Otherwise make the sub-folder if it is missing, move the file, then print '  moved       ' and
    the description and write a MOVED line to the log. A move that fails (an OSError, such as a file that
    is open in another program) is printed and logged as ERROR with the reason, and the rest still move."""
    moved = 0
    errors = 0

    for source, target in moves:
        if log is None:
            print(f"  would move  {describe(source, target)}")
            continue

        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            source.rename(target)

            moved += 1
            description = describe(source, target)
            print(f"  moved       {description}")
            log.write("MOVED", description)

        except OSError as err:
            errors += 1
            message = f"{source.name}: {err}"
            print(f"  ERROR       {message}")
            log.write("ERROR", message)

    return moved, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Sort the loose files in a folder into sub-folders by type.')
    parser.add_argument('folder', help='the folder to tidy; practise on a copy, such as practice/messy_folder')
    parser.add_argument('--dry-run', action='store_true', help='only show what would happen; move nothing')
    parser.add_argument('--log', default=LOG_NAME, help=f'the log file (default: {LOG_NAME})')
    args = parser.parse_args(argv)
    try:
        folder = check_safe(Path(args.folder))
    except UnsafeFolder as err:
        print(f'Not organised: {err}')
        return 1
    hidden = sorted(p.name for p in folder.iterdir() if p.is_file() and p.name.startswith('.'))
    moves = plan_moves(folder)
    if not moves:
        print(f'Nothing to sort: {args.folder} has no loose files.')
        return 0
    counts = ', '.join(f'{name} {n}' for name, n in Counter(t.parent.name for _, t in moves).most_common())
    if args.dry_run:
        print(f'Dry run for {args.folder}: nothing is moved and nothing is logged.')
        apply_moves(moves, None)
        print(f'Would move {len(moves)} files: {counts}.')
    else:
        log = Log(Path(args.log))
        log.write('START', f'organising {args.folder}')
        print(f'Organising {args.folder}')
        moved, errors = apply_moves(moves, log)
        log.write('END', f'{moved} moved, {errors} errors')
        print(f'Moved {moved} of {len(moves)} files with {errors} errors: {counts}.')
        print(f'Every move is in {args.log}')
        if errors:
            return 1
    if hidden:
        print('Left alone: ' + ', '.join(hidden) + ' (hidden)')
    return 0


if __name__ == '__main__':
    sys.exit(main())





