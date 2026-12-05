"""Package the verified v0.2 draft and blank independent-review instruments."""

import argparse
import hashlib
import json
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.build_report_pdf import REPORTS
from scripts.build_report_tex import build as build_tex
from scripts.incident_source_review import build as incident_packet
from scripts.investigate_sequence import load_case
from scripts.review_domain_controller_citations import write_packet as citation_packet
from scripts.review_netsupport_identity import write_packet as netsupport_packet
from scripts.review_rdp_interpretation import write_packet as rdp_packet
from scripts.verify_study_archive import verify_archive


def build(reproduction, output, reviewers):
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT):
        raise ValueError("Build the review package from a clean checkout")
    if len(reviewers) != 2 or len(set(reviewers)) != 2:
        raise ValueError("Use two distinct pseudonymous reviewer IDs")

    # Verify the same bytes that will be sent to the reviewer.
    archive_bytes = reproduction.read_bytes()
    provenance = verify_archive(BytesIO(archive_bytes), expected_commit=commit, git_repository=ROOT)
    draft_name = REPORTS["0.2"][2]
    with ZipFile(BytesIO(archive_bytes)) as archive:
        try:
            draft = archive.read("generated/" + draft_name)
        except KeyError as error:
            raise ValueError("Rebuild the reproduction archive with --profile-pdf") from error
        brief = archive.read("cti-evidence-lab/research/REVIEW_V0.2.md")

    read_first = f"""# CTI Evidence Lab v0.2 academic review

Start with the draft PDF and REVIEW_BRIEF.md. For working relative links, open
the copy at `cti-evidence-lab/research/REVIEW_V0.2.md` inside the study ZIP.
The draft and reproduction archive use Git commit `{commit}`.

Before extracting the study ZIP, run:

```sh
python verify_study_archive.py reproduction.zip --expect-commit {commit}
```

Add `--verify-git /path/to/cti-evidence-lab` to compare the source files with
a trusted clone. The validation record inside the archive describes the inputs
used for reproduction. The study ZIP's `generated/manuscript_counts.json`
links selected numerical claims to the exact results files checked. The
standalone TeX source is in its own ZIP.

Send each first-pass source reviewer only their assigned file from
`instruments/`. Keep the manuscript, expected results and other returns
outside that first pass. The brief covers the source tasks and how to compare
genuine returns privately. Independent primary source review and analyst
evaluation remain open.
"""
    files = {
        "READ_FIRST.md": read_first.encode(),
        "REVIEW_BRIEF.md": brief,
        "verify_study_archive.py": (ROOT / "scripts/verify_study_archive.py").read_bytes(),
        "source-provenance-check.json": (json.dumps(provenance, indent=2) + "\n").encode(),
        draft_name: draft,
        "reproduction.zip": archive_bytes,
    }
    with TemporaryDirectory() as temporary:
        directory = Path(temporary)
        tex = directory / "CTI_Evidence_Lab_v0.2_TeX.zip"
        build_tex(tex)
        files[tex.name] = tex.read_bytes()
        case = load_case("domain-controller")
        rdp_case = load_case("rdp")
        netsupport_case = load_case("dfir-netsupport")
        for reviewer in reviewers:
            incident = incident_packet(directory, reviewer)
            citations = directory / f"domain-controller-citations-{reviewer}.zip"
            citation_packet(citations, case, reviewer)
            rdp = directory / f"rdp-interpretation-{reviewer}.zip"
            rdp_packet(rdp, rdp_case, reviewer)
            netsupport = directory / f"netsupport-identity-{reviewer}.zip"
            netsupport_packet(netsupport, netsupport_case, reviewer)
            for packet in (incident, citations, rdp, netsupport):
                files["instruments/" + packet.name] = packet.read_bytes()

    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "x", ZIP_DEFLATED) as package:
        for name, data in sorted(files.items()):
            package.writestr(name, data)
    with output.open("rb") as packaged:
        digest = hashlib.file_digest(packaged, "sha256").hexdigest()
    return digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reproduction", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reviewers", nargs=2, required=True, metavar=("FIRST_ID", "SECOND_ID"))
    args = parser.parse_args()
    try:
        digest = build(args.reproduction, args.output, args.reviewers)
    except (OSError, ValueError, BadZipFile, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Review package failed: {error}\n")
    print(f"{digest}  {args.output}")


if __name__ == "__main__":
    main()
