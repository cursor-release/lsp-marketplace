"""Build or verify the marketplace index with Python's standard library."""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESERVED = {
    "sourcekit-lsp", "typescript-language-server", "rust-analyzer",
    "pyright", "clangd", "gopls",
}
REQUIRED = {"id", "name", "languages", "command", "arguments", "install"}
OPTIONAL = {"initializationOptions", "settings"}
NAME = r"[a-z0-9][a-z0-9._-]*"
NUMBER = r"(?:0|[1-9][0-9]*)"
NPM = re.compile(rf"(?:@{NAME}/)?{NAME}@{NUMBER}\.{NUMBER}\.{NUMBER}")


def require(valid, message):
    if not valid:
        raise ValueError(message)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate key {key!r}")
        result[key] = value
    return result


def matches(pattern, text):
    return isinstance(text, str) and re.fullmatch(pattern, text)


def validate(path):
    require(path.is_file() and not path.is_symlink(), "expected a regular file")
    require(path.stat().st_size <= 65536, "file exceeds 64 KiB")
    item = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    require(isinstance(item, dict), "expected a JSON object")
    fields = set(item)
    require(REQUIRED <= fields, f"missing fields {sorted(REQUIRED - fields)}")
    require(fields <= REQUIRED | OPTIONAL, f"unknown fields {sorted(fields - REQUIRED - OPTIONAL)}")
    require(matches(r"[a-z0-9][a-z0-9._-]{0,79}", item["id"]), "invalid ID")
    require(path.name == item["id"] + ".json", "filename must match the ID")
    require(item["id"] not in RESERVED, "ID already used by a built-in server")
    name = item["name"]
    require(isinstance(name, str) and name.strip() and len(name) <= 100
            and all(unicodedata.category(c) not in ("Cc", "Cf") for c in name),
            "expected a display name of up to 100 characters")
    languages = item["languages"]
    require(isinstance(languages, dict) and 1 <= len(languages) <= 128, "expected 1–128 file mappings")
    for extension, language in languages.items():
        require(matches(r"[a-z0-9][a-z0-9_+-]{0,49}", extension), f"invalid extension {extension!r}")
        require(matches(r"[a-zA-Z0-9][a-zA-Z0-9_+-]{0,79}", language), f"invalid language ID {language!r}")
    require(matches(r"[a-zA-Z0-9_][a-zA-Z0-9_.+-]{0,127}", item["command"]), "invalid binary name")
    require(item["arguments"] in ([], ["--stdio"], ["start"]), "unsupported startup arguments")
    install = item["install"]
    require(isinstance(install, dict) and set(install) == {"npm"}, "expected an npm installer")
    npm = install["npm"]
    require(isinstance(npm, list) and len(npm) == 1 and isinstance(npm[0], str)
            and len(npm[0]) <= 256 and NPM.fullmatch(npm[0]), "pin one npm package to a stable x.y.z release")
    for key in fields & OPTIONAL:
        require(isinstance(item[key], dict), f"{key} must be an object")
    require(len(encode(item)) <= 65536, "formatted entry exceeds 64 KiB")
    return item


def encode(data):
    return (json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def build(root):
    paths = sorted((root / "packages").glob("*.json"), reverse=True)
    require(1 <= len(paths) <= 512, "expected 1–512 packages")
    packages = []
    for path in paths:
        try:
            packages.append(validate(path))
        except (ValueError, RecursionError) as error:
            raise ValueError(f"{path.name} — {error}") from error
    # The filename check makes IDs unique within the packages directory.
    result = encode({"schemaVersion": 1, "packages": packages})
    require(len(result) <= 1048576, "index exceeds 1 MiB")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if index.json needs rebuilding")
    args = parser.parse_args()
    result = build(ROOT)
    index = ROOT / "index.json"
    require(not index.is_symlink(), "index.json cannot be a symbolic link")
    if args.check:
        require(index.is_file() and index.read_bytes() == result,
                "index.json is outdated. Run python3 scripts/build.py and commit the result.")
        print("Verified index.json")
    else:
        index.write_bytes(result)
        print("Updated index.json")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(str(error))
