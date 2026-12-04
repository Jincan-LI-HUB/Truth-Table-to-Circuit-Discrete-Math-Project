"""Publish the reviewed allowlist and retrieve every changed payload by commit."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import sys

from publish_wo02r import AUDIT, BASE, BRANCH, CLONE, PREFIX, ROOT, digest, git, heads, remote_file, require
from verify_wo03 import EDITORIAL, PARENT

REGISTER = "audit/WO03_SHA256.json"
AUDITS = ("FINDING_RESOLUTION", "CONTENT_REGRESSION", "NUMERICAL_REGRESSION", "EDITORIAL_CHANGES",
          "BUILD_AUDIT", "VISUAL_REVIEW", "PUBLICATION_MANIFEST", "COMPLETION_REPORT")


def is_secret(text):
    return re.search(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
                     r"\b(?:ghp_|github_pat_|sk-proj-|AKIA)[A-Za-z0-9_]{15,}\b",
                     text)


def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def selected():
    paths = {name: ROOT / name for name in EDITORIAL}
    paths.update({f"audit/WO03_{name}.md": AUDIT / f"WO03_{name}.md" for name in AUDITS})
    for name in ("audit/WO03_VALIDATION.json", "release/README.md", "release/CONTRIBUTIONS_FOR_CONFIRMATION.md",
                 "scripts/build_wo03.ps1", "scripts/wo03_editorial.py", "scripts/render_wo03_review.py",
                 "scripts/verify_wo03.py", "scripts/publish_wo03.py", "review/preview_manifest.json"):
        paths[name] = ROOT / name
    paths["README.md"] = AUDIT / "WO03_REVIEW_README.md"
    preview = json.loads(paths["review/preview_manifest.json"].read_bytes())
    for name in preview["editions"]:
        paths[f"release/{name}"] = ROOT / "release" / name
    for directory in ("page_previews", "contact_sheets"):
        members = ["README.md", *preview[directory]]
        for name in members:
            path = f"review/{directory}/{name}"
            paths[path] = ROOT / path
    data = {}
    for name, source in sorted(paths.items()):
        require(source.resolve().is_relative_to(ROOT), f"Path outside authorized scope: {name}")
        content = source.read_bytes()
        if re.search(r"\.(?:md|json|ps1|py|tex|bib|svg)$", name):
            require(not is_secret(content.decode("utf-8")), f"Potential credential: {name}")
        data[name] = content

    sha = preview["pdf_sha256"]
    for name in ["report/main.pdf", *(f"release/{name}" for name in preview["editions"])]:
        require(digest(data[name]) == sha and data[name].startswith(b"%PDF-"), f"PDF hash mismatch: {name}")
    for directory in ("page_previews", "contact_sheets"):
        require(sha.encode() in data[f"review/{directory}/README.md"], f"PDF identity missing: {directory}")
        for name in preview[directory]:
            require(data[f"review/{directory}/{name}"].startswith(b"\x89PNG\r\n\x1a\n"), f"Bad PNG: {name}")
    for forbidden in ("data/raw", "reference/course_template", "audit/wo03-build"):
        require(not any(name.startswith(forbidden + "/") for name in data), f"Private input selected: {forbidden}")

    tree = {}
    for entry in git("ls-tree", "-r", "-z", PARENT).split("\0"):
        if entry:
            meta, name = entry.split("\t", 1)
            tree[name] = meta.split()[2]
    inventory = {name: {"sha256": digest(raw), "bytes": len(raw),
                        "change": ("added" if PREFIX + name not in tree
                                   else "unchanged" if tree[PREFIX + name] == git_blob(raw) else "modified")}
                 for name, raw in data.items()}
    register = {"parent": PARENT, "branch": BRANCH, "remote_main": BASE, "published_pdf_sha256": sha,
                "files": inventory}
    encoded = (json.dumps(register, indent=2) + "\n").encode()
    (ROOT / REGISTER).write_bytes(encoded)
    data[REGISTER] = encoded
    expected = {PREFIX + name for name, metadata in inventory.items() if metadata["change"] != "unchanged"}
    expected.add(PREFIX + REGISTER)
    return data, expected


def main():
    payload, expected = selected()
    branch_ref = f"refs/heads/{BRANCH}"
    refs = heads()
    require(refs.get("refs/heads/main") == BASE, "Remote main differs from verified anchor")
    require(git("branch", "--show-current") == BRANCH, "Wrong isolated branch")
    commit = git("rev-parse", "HEAD")
    if "--verify" in sys.argv:
        require(git("rev-parse", "HEAD^") == PARENT, "WO-03 parent differs")
    else:
        require(commit == refs.get(branch_ref) == PARENT, "Branch moved since Review Gate 2R")
        already_staged = set(git("diff", "--cached", "--name-only").splitlines())
        require(already_staged <= expected, "Isolated clone has unapproved staged changes")
        for name, raw in payload.items():
            target = CLONE / PREFIX / name
            require(target.resolve().is_relative_to((CLONE / PREFIX).resolve()), f"Invalid target: {name}")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        git("-c", "core.autocrlf=false", "add", "--", *sorted(PREFIX + name for name in payload))
        staged = set(git("diff", "--cached", "--name-only").splitlines())
        require(staged == expected, f"Unexpected staged paths: {sorted(staged ^ expected)}")
        git("-c", "core.whitespace=cr-at-eol", "diff", "--cached", "--check", "--", ".", ":(exclude,glob)**/*.svg")
        entries = dict((path, meta.split()[1]) for meta, path in
                       (item.split("\t", 1) for item in git("ls-files", "--stage", "-z").split("\0") if item))
        for name, raw in payload.items():
            require(entries[PREFIX + name] == git_blob(raw), f"Staged payload mismatch: {name}")
        git("-c", "user.name=Codex", "-c", "user.email=codex@users.noreply.github.com",
            "commit", "-m", "Prepare and verify UFUG2106 final review candidates")
        commit = git("rev-parse", "HEAD")
        require(git("rev-parse", "HEAD^") == PARENT, "Unexpected commit parent")
        print(f"Local WO-03 checkpoint {commit}", flush=True)
        git("push", "origin", f"HEAD:{branch_ref}")
    refs = heads()
    require(refs.get(branch_ref) == commit and refs.get("refs/heads/main") == BASE, "Remote refs differ")
    changed = git("diff-tree", "--name-only", "--no-commit-id", "-r", "HEAD").splitlines()
    require(set(changed) == expected, "Commit inventory differs")
    with ThreadPoolExecutor(max_workers=10) as executor:
        verified = dict(executor.map(lambda item: remote_file(commit, *item), sorted(payload.items())))
    receipt = {"commit": commit, "parent": PARENT, "remote_main": BASE, "branch": BRANCH,
               "changed_paths": changed, "remote_payloads": verified}
    (AUDIT / "WO03_REMOTE_VERIFIED.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(verified)} GitHub payloads and {len(changed)} changed paths at {commit}.")


if __name__ == "__main__":
    main()
