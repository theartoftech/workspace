#!/usr/bin/env python3
"""Install fixed checksum-verified Linux CI tools into a new private directory."""
from __future__ import annotations
import argparse
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path, PurePosixPath
import platform
import re
import subprocess
import sys
import tarfile
from typing import NoReturn, Sequence
import urllib.request

class ToolError(Exception):
    """Fixed diagnostics contain no responses or supplied values."""

class SafeArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        raise ToolError("CI_ARGUMENTS_INVALID")

@dataclass(frozen=True)
class Tool:
    version: str
    url: str
    sha256: str
    binary: str
    archive: bool = True

# Primary release/checksum sources: documentation/ci-validation.md.
TOOLS: dict[str, Tool] = {
    "node": Tool("24.16.0", "https://nodejs.org/dist/v24.16.0/node-v24.16.0-linux-x64.tar.xz", "d804845d34eddc21dc1092b519d643ef40b1f58ec5dec5c22b1f4bd8fabde6c9", "node-v24.16.0-linux-x64/bin/node"),
    "helm": Tool("4.3.2", "https://get.helm.sh/helm-v4.3.2-linux-amd64.tar.gz", "d1c0278d46beab79582d7e50f5b3dc206944ba8e577cde618513fd07daa53983", "linux-amd64/helm"),
    "gitleaks": Tool("8.30.1", "https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz", "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb", "gitleaks"),
    "buildx": Tool("0.39.0", "https://github.com/docker/buildx/releases/download/v0.39.0/buildx-v0.39.0.linux-amd64", "5fb31a097304fbf6dd4038649a0decf32c2b9510e4047acd7d68b9d700c46194", "cli-plugins/docker-buildx", archive=False),
}

def verify_archive(path: Path, expected: str) -> None:
    if not re.fullmatch(r"[0-9a-f]{64}", expected) or path.is_symlink() or not path.is_file():
        raise ToolError("CI_TOOL_ARCHIVE_INVALID")
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ToolError("CI_TOOL_CHECKSUM_FAILED")

def _contained(path: PurePosixPath) -> bool:
    depth = 0
    if path.is_absolute():
        return False
    for part in path.parts:
        depth += -1 if part == ".." else (0 if part == "." else 1)
        if depth < 0:
            return False
    return True

def extract_archive(archive: Path, destination: Path) -> None:
    try:
        with tarfile.open(archive) as source:
            members = source.getmembers()
            if len(members) > 20000 or sum(member.size for member in members) > 512 * 1024 * 1024:
                raise ToolError("CI_TOOL_ARCHIVE_INVALID")
            seen: set[str] = set()
            for member in members:
                name = PurePosixPath(member.name)
                if "\\" in member.name or not _contained(name) or ".." in name.parts or member.name in seen:
                    raise ToolError("CI_TOOL_ARCHIVE_INVALID")
                seen.add(member.name)
                if member.issym():
                    if "\\" in member.linkname or not _contained(name.parent / member.linkname):
                        raise ToolError("CI_TOOL_ARCHIVE_INVALID")
                elif member.islnk():
                    if "\\" in member.linkname or not _contained(PurePosixPath(member.linkname)):
                        raise ToolError("CI_TOOL_ARCHIVE_INVALID")
                elif not (member.isfile() or member.isdir()):
                    raise ToolError("CI_TOOL_ARCHIVE_INVALID")
            destination.mkdir(mode=0o700, parents=True, exist_ok=False)
            source.extractall(destination, filter="data")
    except (OSError, tarfile.TarError, ValueError):
        raise ToolError("CI_TOOL_EXTRACTION_FAILED") from None

def install_tools(directory: Path) -> None:
    if platform.system() != "Linux" or platform.machine() not in ("x86_64", "AMD64") or sys.version_info[:3] != (3, 12, 3):
        raise ToolError("CI_HOST_TOOL_IDENTITY_MISMATCH")
    if directory.is_symlink() or any(parent.is_symlink() for parent in directory.parents):
        raise ToolError("CI_TOOL_DESTINATION_INVALID")
    directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    for name, tool in TOOLS.items():
        archive = directory / (name + ".archive")
        try:
            with urllib.request.urlopen(tool.url, timeout=60) as response, archive.open("xb") as output:
                os.chmod(archive, 0o600)
                total = 0
                while chunk := response.read(1024 * 1024):
                    total += len(chunk)
                    if total > 128 * 1024 * 1024:
                        raise ToolError("CI_TOOL_DOWNLOAD_TOO_LARGE")
                    output.write(chunk)
            verify_archive(archive, tool.sha256)
            executable = directory / name / tool.binary
            if tool.archive:
                extract_archive(archive, directory / name)
            else:
                executable.parent.mkdir(mode=0o700, parents=True, exist_ok=False)
                archive.replace(executable)
                executable.chmod(0o700)
            argument = "version" if name in ("helm", "gitleaks", "buildx") else "--version"
            result = subprocess.run([str(executable), argument], check=False, capture_output=True, stdin=subprocess.DEVNULL, text=True, timeout=15)
            if result.returncode != 0 or not re.search(r"(?<![0-9.])v?" + re.escape(tool.version) + r"(?![0-9.])", result.stdout):
                raise ToolError("CI_TOOL_IDENTITY_MISMATCH")
        except (OSError, ValueError, subprocess.SubprocessError):
            raise ToolError("CI_TOOL_INSTALL_FAILED") from None
        finally:
            archive.unlink(missing_ok=True)

def main(arguments: Sequence[str]) -> int:
    parser = SafeArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True)
    try:
        options = parser.parse_args(arguments)
        install_tools(Path(options.directory).absolute())
    except (ToolError, OSError):
        sys.stderr.write("CI_TOOL_INSTALL_BLOCKED\n")
        return 1
    sys.stdout.write("CI tools verified.\n")
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
