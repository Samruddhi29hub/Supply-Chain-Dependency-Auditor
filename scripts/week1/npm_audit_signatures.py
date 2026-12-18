#!/usr/bin/env python3
"""Week 1 Exercise 1 (npm part) + Exercise 4 npm command, safely.

Creates a throwaway sample project, runs:
  npm init -y
  npm install express --ignore-scripts
  npm ls --all
  npm audit signatures

--ignore-scripts belongs on the INSTALL command, so no package install
scripts run. `npm audit signatures` is then run separately. Installed
package code is never run. The whole temporary project and npm cache are
deleted after evidence is captured. If the express tree has no package
with provenance, a separate, clearly labelled sigstore@5.0.2 sample is
also installed with --ignore-scripts and audited, then deleted.

This is a learning exercise only. The final auditor should not install
the packages it checks.

Usage: python3 npm_audit_signatures.py [evidence.json]
"""
import json, os, shutil, subprocess, sys, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

NPM = shutil.which("npm")

def run(args, cwd, env):
    started = datetime.now(timezone.utc).isoformat()
    p = subprocess.run([NPM] + args, cwd=cwd, env=env, text=True,
                       capture_output=True, timeout=600)
    return {"command": "npm " + " ".join(args), "started_at_utc": started,
            "exit_code": p.returncode, "stdout": p.stdout, "stderr": p.stderr}

def package_name(lock_path):
    return lock_path.rsplit("node_modules/", 1)[-1]

def registry_info(item):
    name, version = item
    url = f"https://registry.npmjs.org/{name.replace('/', '%2F')}/{version}"
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            dist = json.load(r).get("dist", {})
        att = dist.get("attestations")
        return {"package": name, "version": version, "registry_url": url,
                "registry_signatures_present": bool(dist.get("signatures")),
                "attestations_present": bool(att),
                "attestations_url": (att or {}).get("url"),
                "provenance_predicate_type": ((att or {}).get("provenance") or {}).get("predicateType")}
    except Exception as e:
        return {"package": name, "version": version, "registry_url": url,
                "error": f"{type(e).__name__}: {e}"}

def make_project(root, env, install_args):
    root.mkdir(parents=True)
    commands = [run(["init", "-y"], root, env),
                run(install_args, root, env)]
    if commands[-1]["exit_code"] != 0:
        return commands, None, None
    commands.append(run(["ls", "--all"], root, env))
    lock = json.loads((root / "package-lock.json").read_text())
    audit = run(["audit", "signatures"], root, env)
    commands.append(audit)
    return commands, lock, audit

def summarise_lock(lock):
    entries = [(p, v) for p, v in lock.get("packages", {}).items() if p]
    direct = lock.get("packages", {}).get("", {}).get("dependencies", {})
    pkgs = [{"lock_path": p, "package": package_name(p), "version": v.get("version"),
             "resolved": v.get("resolved"), "integrity": v.get("integrity")}
            for p, v in entries]
    unique = sorted({(p["package"], p["version"]) for p in pkgs})
    return {
        "lockfile_version": lock.get("lockfileVersion"),
        "direct_dependencies": direct,
        "direct_package_count": len(direct),
        "installed_package_entries_in_lockfile_excluding_root": len(pkgs),
        "transitive_installed_entries": len(pkgs) - len(direct),
        "unique_name_version_pairs": len(unique),
        "counting_note": "Counts are package-lock.json package entries excluding the root project. Direct = root dependencies; transitive entries = all other installed entries. npm ls --all may also print deduped references, so lockfile entries are used for the count.",
        "packages": pkgs,
        "unique": unique,
    }

def main():
    if not NPM:
        raise SystemExit("npm was not found on PATH")
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("npm-audit-signatures.json")
    checked = datetime.now(timezone.utc).isoformat()
    versions = {}
    for label, args in [("node", ["node", "--version"]), ("npm", [NPM, "--version"])]:
        versions[label] = subprocess.run(args, text=True, capture_output=True).stdout.strip()

    with tempfile.TemporaryDirectory(prefix="mohit-week1-npm-audit-") as td:
        base = Path(td)
        env = dict(os.environ)
        env.update({"NPM_CONFIG_CACHE": str(base / "npm-cache"),
                    "NPM_CONFIG_USERCONFIG": str(base / "empty-npmrc"),
                    "NPM_CONFIG_UPDATE_NOTIFIER": "false", "CI": "true"})
        (base / "empty-npmrc").write_text("")
        commands, lock, audit = make_project(
            base / "exercise1-express", env,
            ["install", "express", "--ignore-scripts"])
        evidence = {
            "checked_at_utc": checked, "node_version": versions["node"],
            "npm_version": versions["npm"],
            "prescribed_sequence_note": "--ignore-scripts is on the install command; npm audit signatures is run separately afterwards.",
            "exercise_1_npm_project": {"commands": commands},
            "safety": "Throwaway temporary project and npm cache; --ignore-scripts on every install; installed package code/scripts never run; node_modules and downloads deleted after evidence capture; no secrets kept.",
            "scope_note": "This completes the npm part of Exercise 1 and the npm audit signatures part of Exercise 4. It does not claim the pip repeat in Exercise 1 or Exercises 2, 3 and 5.",
        }
        if lock:
            summary = summarise_lock(lock)
            unique = summary.pop("unique")
            with ThreadPoolExecutor(max_workers=8) as ex:
                metadata = list(ex.map(registry_info, unique))
            metadata.sort(key=lambda x: (x["package"], x["version"]))
            with_prov = [m for m in metadata if m.get("attestations_present")]
            without = [m for m in metadata if m.get("attestations_present") is False]
            direct_names = set(summary["direct_dependencies"])
            transitive_example = next((p for p in summary["packages"]
                                       if p["package"] not in direct_names and p["resolved"] and p["integrity"]), None)
            express = next((p for p in summary["packages"] if p["package"] == "express"), None)
            evidence["exercise_1_npm_project"].update({
                "express_resolved": express, "lockfile_summary": summary,
                "one_transitive_package_from_package_lock": transitive_example,
                "registry_metadata_for_installed_tree": metadata,
                "packages_with_provenance_attestations": with_prov,
                "example_without_provenance": without[0] if without else None,
                "audit_signatures": audit,
            })
            if not with_prov:
                c2, lock2, audit2 = make_project(
                    base / "separate-sigstore-sample", env,
                    ["install", "sigstore@5.0.2", "--ignore-scripts"])
                sample = {"why": "The express tree had no provenance example, so this trusted, exact-version sample is separate from Exercise 1.",
                          "commands": c2, "audit_signatures": audit2}
                if lock2:
                    s2 = summarise_lock(lock2); u2 = s2.pop("unique")
                    with ThreadPoolExecutor(max_workers=8) as ex:
                        m2 = list(ex.map(registry_info, u2))
                    sample.update({"lockfile_summary": s2,
                                   "registry_metadata": sorted(m2, key=lambda x: (x["package"], x["version"])),
                                   "sigstore_metadata": next((m for m in m2 if m["package"] == "sigstore"), None)})
                evidence["separate_provenance_sample"] = sample
    # Temporary projects, node_modules and npm cache are deleted here.
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(evidence, indent=2) + "\n")
    # Human-readable command log beside the JSON.
    lines = [f"Checked (UTC): {checked}", f"Node: {versions['node']}  npm: {versions['npm']}",
             evidence["prescribed_sequence_note"], ""]
    sections = [("Exercise 1 express project", evidence["exercise_1_npm_project"])]
    if "separate_provenance_sample" in evidence:
        sections.append(("Separate sigstore provenance sample", evidence["separate_provenance_sample"]))
    for title, sec in sections:
        lines += [f"=== {title} ===", ""]
        for c in sec.get("commands", []):
            lines += [f"$ {c['command']}", f"exit code: {c['exit_code']}",
                      "stdout:", c["stdout"].rstrip(), "stderr:", c["stderr"].rstrip(), ""]
    out.with_suffix(".txt").write_text("\n".join(lines) + "\n")
    audit = evidence["exercise_1_npm_project"].get("audit_signatures", {})
    print(f"Evidence written to {out}")
    print(f"npm audit signatures exit code: {audit.get('exit_code')}")
    print((audit.get("stdout") or "") + (audit.get("stderr") or ""))

if __name__ == "__main__":
    main()
