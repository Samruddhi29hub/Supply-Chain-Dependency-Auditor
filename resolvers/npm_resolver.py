"""npm dependency resolver for Supply Chain Dependency Auditor."""
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
def _parse_package_lock_v2_v3(lock_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parse packages from lockfileVersion 2 or 3."""
    results: List[Dict[str, Any]] = []
    packages = lock_data.get("packages", {})
    root = packages.get("", {})
    direct_deps = set(root.get("dependencies", {}).keys()) | set(
        root.get("devDependencies", {}).keys()
    )
    for pkg_path, meta in packages.items():
        if not pkg_path or "node_modules/" not in pkg_path:
            continue
        name = pkg_path.split("node_modules/")[-1]
        results.append(
            {
                "name": name,
                "version": meta.get("version", "unknown"),
                "ecosystem": "npm",
                "integrity": meta.get("integrity"),
                "dev": bool(meta.get("dev", False)),
                "direct": name in direct_deps,
            }
        )
    return results
def _parse_package_lock_v1(lock_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parse dependencies recursively from lockfileVersion 1."""
    results: List[Dict[str, Any]] = []
    def walk(deps: Dict[str, Any], is_direct: bool = False) -> None:
        for name, meta in deps.items():
            results.append(
                {
                    "name": name,
                    "version": meta.get("version", "unknown"),
                    "ecosystem": "npm",
                    "integrity": meta.get("integrity"),
                    "dev": bool(meta.get("dev", False)),
                    "direct": is_direct,
                }
            )
            nested = meta.get("dependencies")
            if isinstance(nested, dict):
                walk(nested, is_direct=False)
    walk(lock_data.get("dependencies", {}), is_direct=True)
    return results
def _parse_package_json(pkg_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Fallback parser when package-lock.json is not available."""
    results: List[Dict[str, Any]] = []
    for section, is_dev in (("dependencies", False), ("devDependencies", True)):
        for name, version in pkg_data.get(section, {}).items():
            results.append(
                {
                    "name": name,
                    "version": str(version).lstrip("^~"),
                    "ecosystem": "npm",
                    "integrity": None,
                    "dev": is_dev,
                    "direct": True,
                }
            )
    return results
def resolve_npm_dependencies(
    project_dir: str,
    include_dev: bool = True,
) -> List[Dict[str, Any]]:
    """Resolve npm dependencies from a project directory.
    Prefers package-lock.json (v1, v2, or v3) for exact versions and integrity
    hashes, and falls back to package.json if no lockfile is found.
    """
    base = Path(project_dir)
    lock_path = base / "package-lock.json"
    pkg_path = base / "package.json"
    deps: List[Dict[str, Any]] = []
    if lock_path.exists():
        lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
        version = lock_data.get("lockfileVersion", 1)
        if version >= 2 and "packages" in lock_data:
            deps = _parse_package_lock_v2_v3(lock_data)
        else:
            deps = _parse_package_lock_v1(lock_data)
    elif pkg_path.exists():
        pkg_data = json.loads(pkg_path.read_text(encoding="utf-8"))
        deps = _parse_package_json(pkg_data)
    else:
        raise FileNotFoundError(
            f"Neither package-lock.json nor package.json found in {base}"
        )
    if not include_dev:
        deps = [d for d in deps if not d.get("dev", False)]
    return deps
if __name__ == "__main__":
    resolved = resolve_npm_dependencies("samples")
    print(json.dumps(resolved, indent=2))
