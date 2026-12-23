"""Reads the files that say in which places a package goes.

Usage: python universes.py .github/universe

Each file is one universe, named {universe name}.json:

    {"universe-id": "123", "place-id": ["456", "789"]}

A file named {universe name}-test.json is the test universe of that game. The game then gets a release only when someone
asks for it.

An empty id is skipped, so a file can wait for its ids. The usage above checks the files.
"""

import json
import sys
from pathlib import Path

FIELDS = {"universe-id", "place-id"}
TEST = "-test"  # the end of the name of a test universe


class UniverseError(Exception):
    pass


def parse(text):
    """Return the universe and its places, without the empty ids."""
    try:
        content = json.loads(text)
    except ValueError as error:
        raise UniverseError(f"it is not valid JSON: {error}") from error
    if not isinstance(content, dict) or set(content) != FIELDS or not isinstance(content["place-id"], list):
        raise UniverseError('it needs exactly "universe-id" with one id and "place-id" with a list of ids')
    universe, *places = [str(value).strip() for value in (content["universe-id"], *content["place-id"])]
    for value in filter(None, [universe, *places]):
        if not (value.isascii() and value.isdigit()):
            raise UniverseError(f'"{value}" is not an id, which has only digits')
    return universe, [place for place in places if place]


def read(folder):
    """Return (name, universe, places) for every file, in the order of their names."""
    found = []
    for path in sorted(Path(folder).glob("*.json")):
        try:
            found.append((path.stem, *parse(path.read_text(encoding="utf-8"))))
        except UniverseError as error:
            raise UniverseError(f"{path}: {error}") from error
    return found


def for_release(found):
    """The test universes, and the games without one."""
    names = {name for name, _, _ in found}
    return [entry for entry in found if entry[0] + TEST not in names]


def for_games(found):
    """The games, without their test universes."""
    return [entry for entry in found if not entry[0].endswith(TEST)]


if __name__ == "__main__":
    try:
        for name, universe, places in read(sys.argv[1]):
            print(f"{name}: {len(places)} places" if universe else f"{name}: no universe-id yet, so it is skipped")
    except UniverseError as error:
        sys.exit(f"::error::{error}")
