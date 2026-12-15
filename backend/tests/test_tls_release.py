"""The reviewed source and both download pins bind the new immutable release."""

import hashlib
import tarfile
from pathlib import Path

from backend.app.provisioning.ssh import AGENT_RELEASE, AGENT_SHA256


def test_release_pins_and_sources_match():
    root = Path(__file__).resolve().parents[2]
    archive = root / "frontend/public/releases" / AGENT_RELEASE
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == AGENT_SHA256
    frontend = (root / "frontend/src/lib/agentCommands.ts").read_text()
    assert AGENT_RELEASE in frontend
    assert AGENT_SHA256 in frontend
    with tarfile.open(archive) as bundle:
        for name, source in [
            ("install.sh", "deploy/agent-install.sh"),
            ("prepare-ca.py", "deploy/prepare-ca.py"),
        ]:
            assert bundle.extractfile(name).read() == (
                root / source
            ).read_bytes().replace(b"\r\n", b"\n")
        for source in (root / "agent/nimbusops_agent").glob("*.py"):
            assert bundle.extractfile(
                f"nimbusops_agent/{source.name}"
            ).read() == source.read_bytes().replace(b"\r\n", b"\n")
    # Audit cleanup: superseded historical tarballs (dualmode1/2 and older)
    # are no longer published unauthenticated from frontend/public. Only the
    # previous pinned release (audit3, kept immutable for rollback) and the
    # active pinned release remain.
    releases = root / "frontend/public/releases"
    assert sorted(path.name for path in releases.glob("*.tar.gz")) == sorted(
        [
            "nimbusops-agent-1.0.0rc2-audit3-ubuntu24.04-amd64.tar.gz",
            AGENT_RELEASE,
        ]
    )
    previous = (
        releases
        / "nimbusops-agent-1.0.0rc2-audit3-ubuntu24.04-amd64.tar.gz"
    )
    assert (
        hashlib.sha256(previous.read_bytes()).hexdigest()
        == "b89f606b341738fa3b14da0a469b8edd39f0d2e3b31d4a1cfbff76f628a8ceb6"
    )
