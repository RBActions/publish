"""Puts a built package into Roblox places. The rest of each place stays as it is.

Usage: python deploy.py Agents.rbxm BUILD release|games|test

"release" uses the files in .github/universe, but a game with a test universe gets it only there. "games" uses the same
files without the test universes. "test" uses the environment: the universe UNIVERSE_TEST_ID, and the
places in PLACE_TEST_ID and PLACE_TEST_GLOBAL_ID, which can each be several with commas between them. BUILD is
written on the object in the place. The key is ROBLOX_API_KEY.
"""

import base64
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import universes

API = "https://apis.roblox.com/cloud/v2"
UNIVERSES = ".github/universe"
SCRIPT = Path(__file__).parent / "install.luau"
SCRIPT_LIMIT = 4_000_000  # bytes that Roblox accepts
TASK_TIMEOUT = "240s"
POLL_SECONDS = 3
POLLS = 100
# Roblox starts five tasks per minute for one key, and all packages share it.
RETRY_SECONDS = 20
RETRIES = 15

HELP = {
    403: " The key needs luau-execution-sessions with write for this universe.",
    404: " Check the id of the universe and of the place.",
}
SAVE_HELP = (
    'The place needs "Allow place to be updated using Save Place API" in its settings, and nobody in it with Team '
    'Create. "Form data is null" means that the place is over 8 MB, which is the most that a script can save.'
)


class DeployError(Exception):
    pass


def test_targets(environment):
    universe = environment.get("UNIVERSE_TEST_ID", "").strip()
    places = f'{environment.get("PLACE_TEST_ID", "")},{environment.get("PLACE_TEST_GLOBAL_ID", "")}'.split(",")
    return [("test", *universes.parse(json.dumps({"universe-id": universe, "place-id": places})))]


def targets_of(kind):
    if kind == "test":
        return test_targets(os.environ)
    choose = {"release": universes.for_release, "games": universes.for_games}[kind]
    return choose(universes.read(UNIVERSES))


def list_places(targets):
    """Return each (name, universe, place) once."""
    found = {}
    for name, universe, places in targets:
        for place in places if universe else []:
            found.setdefault((universe, place), name)
    return [(name, universe, place) for (universe, place), name in found.items()]


def write_script(model, build):
    values = {"PACKAGE": model.stem, "BUILD": build, "MODEL": base64.b64encode(model.read_bytes()).decode()}
    head = "".join(f"local {name} = {json.dumps(value)}\n" for name, value in values.items())
    script = head + SCRIPT.read_text(encoding="utf-8")
    if len(script) > SCRIPT_LIMIT:
        raise DeployError(f"{model.name} is too big to send: {len(script)} bytes with the script.")
    return script


def call(key, path, content=None):
    """Return the answer. A busy or failing server is asked again."""
    body = json.dumps(content).encode() if content else None
    request = urllib.request.Request(f"{API}/{path}", body, {"x-api-key": key, "Content-Type": "application/json"})
    for attempt in range(RETRIES):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            text = error.read().decode(errors="replace")
            if error.code != 429 and error.code < 500:
                raise DeployError(f"Roblox answered HTTP {error.code}: {text}{HELP.get(error.code, '')}") from error
            reason = f"HTTP {error.code}"
        except OSError as error:
            reason = str(error)
        print(f"Roblox is not ready ({reason}), trying again.", flush=True)
        time.sleep(RETRY_SECONDS * random.uniform(0.5, 1.5))
    raise DeployError(f"Roblox did not accept the request: {reason}")


def run(key, universe, place, script):
    """Run the script in the place and return what it returns."""
    path = f"universes/{universe}/places/{place}/luau-execution-session-tasks"
    task = call(key, path, {"script": script, "timeout": TASK_TIMEOUT})
    for _ in range(POLLS):
        if task["state"] == "COMPLETE":
            return task["output"]["results"][0]
        if task["state"] in ("FAILED", "CANCELLED"):
            raise DeployError(f'{task.get("error", {}).get("message", task["state"])}. {SAVE_HELP}')
        time.sleep(POLL_SECONDS)
        task = call(key, task["path"])
    raise DeployError("Roblox did not finish in time. Look at the version history of the place before a new try.")


def install(key, universe, place, script):
    for _ in range(RETRIES):
        if run(key, universe, place, script) == "saved":
            return
        print("Another package saved the place meanwhile, trying again.", flush=True)
        time.sleep(RETRY_SECONDS * random.uniform(0.5, 1.5))
    raise DeployError("Other packages kept saving the place. Run this again later.")


def main(model_path, build, kind):
    model = Path(model_path)
    places = list_places(targets_of(kind))
    if not places:
        where = "the secrets UNIVERSE_TEST_ID and PLACE_TEST_ID" if kind == "test" else UNIVERSES
        print(f"::notice::No place has {model.stem} yet: {where} has no ids.")
        return
    key = os.environ.get("ROBLOX_API_KEY", "").strip()
    if not key:
        raise DeployError("The secret ROBLOX_API_KEY is not set in this repository.")

    script = write_script(model, build)
    failed = False
    for name, universe, place in places:
        try:
            install(key, universe, place, script)
            print(f"{model.stem} {build} is in {name}, place {place}.", flush=True)
        except DeployError as error:
            print(f"::error::{name}, place {place}: {error}", flush=True)
            failed = True
    if failed:
        raise DeployError(f"{model.stem} is not in every place.")


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (OSError, DeployError, universes.UniverseError) as error:
        sys.exit(f"::error::{error}")
