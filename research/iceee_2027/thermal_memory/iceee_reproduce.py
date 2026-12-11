#!/usr/bin/env python3
"""Guard archived ICEEE executions; default is read-only checksum preflight.

Run: python iceee_reproduce.py --stage regression --data PATH
Add --execute --out NEW_DIRECTORY for an explicitly authorized run.
For v1_v2 supply --archive DIR; v1_v2 and v3 also need --allow-refits to run.
Use an output directory outside the archive, with an existing parent.
"""
import argparse
import hashlib
import importlib.metadata
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "reproducibility_manifest.json"
SCRIPTS = {
    "v1_v2": "v1_v2/verify_reproduction.py",
    "v3": "v3/qualify_dependence.py",
    "regression": "regression_diagnostics/diagnose_frozen.py",
}


class IntegrityError(ValueError):
    """A required input or execution safeguard failed."""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_file(path: Path, expected: str) -> None:
    if not path.is_file() or sha256(path) != expected:
        raise IntegrityError(f"Missing or modified input: {path}")


def preflight(manifest: dict, root: Path, stage: str, data: Path,
              archive: Path | None) -> None:
    if manifest["schema_version"] != 1:
        raise IntegrityError("Unsupported manifest version")
    if stage not in SCRIPTS:
        raise IntegrityError(f"Unknown stage: {stage}")
    for name, expected in manifest["archive_sha256"].items():
        verify_file(root / name, expected)
    verify_file(data, manifest["data_sha256"])
    if stage == "v1_v2":
        if archive is None:
            raise IntegrityError("V1-V2 requires --archive")
        for name, expected in manifest["historical_inputs_sha256"].items():
            verify_file(archive / name, expected)


def reserve_output(path: Path, protected: tuple[Path, ...]) -> Path:
    # Resolve the parent, not the final component: existing symlinks must fail.
    target = path.absolute().parent.resolve() / path.name
    if any(target == p.resolve() or p.resolve() in target.parents
           for p in protected):
        raise IntegrityError("Output must be outside protected archives")
    try:
        target.mkdir(mode=0o700, exist_ok=False)
    except OSError as exc:
        raise IntegrityError(f"Cannot reserve fresh output: {target}") from exc
    return target


def authorize(stage: str, execute: bool, allow_refits: bool) -> None:
    if execute and stage in {"v1_v2", "v3"} and not allow_refits:
        raise IntegrityError("Legacy diagnostic refits require --allow-refits")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=SCRIPTS, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--allow-refits", action="store_true")
    args = parser.parse_args()
    try:
        authorize(args.stage, args.execute, args.allow_refits)
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        preflight(manifest, ROOT, args.stage, args.data, args.archive)
        if not args.execute:
            print("Preflight PASS; no scientific execution or output created.")
            return 0
        if args.out is None:
            raise IntegrityError("Execution requires --out NEW_DIRECTORY")
        environment = {"python": platform.python_version(),
                       "numpy": importlib.metadata.version("numpy")}
        if environment != manifest["reference_environment"]:
            raise IntegrityError(f"Reference environment mismatch: {environment}")
        protected = (ROOT,)
        if args.archive is not None:
            protected += (args.archive,)
        out = reserve_output(args.out, protected)
        # -E ignores PYTHONOPTIMIZE; -B avoids bytecode writes in the archive.
        command = [sys.executable, "-E", "-B", str(ROOT / SCRIPTS[args.stage]),
                   "--data", str(args.data.resolve()), "--out", str(out)]
        if args.stage == "v1_v2":
            command += ["--archive", str(args.archive.resolve())]
        else:
            command += ["--verification", str(ROOT / "v1_v2/verification.json")]
            if args.stage == "regression":
                command += ["--windows", str(ROOT / "v1_v2/window_comparisons.csv")]
        subprocess.run(command, check=True)
        receipt = {"stage": args.stage, "manifest_sha256": sha256(MANIFEST),
                   "environment": environment,
                   "output_sha256": {p.name: sha256(p) for p in sorted(out.iterdir())
                                     if p.is_file()}}
        with (out / "execution_receipt.json").open("x", encoding="utf-8") as stream:
            json.dump(receipt, stream, indent=2, allow_nan=False)
            stream.write("\n")
        return 0
    except (OSError, KeyError, ValueError,
            importlib.metadata.PackageNotFoundError, subprocess.CalledProcessError) as exc:
        print(f"Execution blocked or failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
