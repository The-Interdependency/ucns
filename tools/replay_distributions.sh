#!/usr/bin/env bash
# === MODULE_BUILD ===
# id: ucns_distribution_replay
#   module_name: replay_distributions
#   module_kind: instrument
#   summary: checks clean wheel and sdist installations against the archived package
#   owner: Erin Spencer
#   public_surface: bash tools/replay_distributions.sh ROOT DIST OUTPUT PYTHON
#   internal_surface: none
#   auth_boundary: none
#   storage_boundary: write
#   storage_notes: new caller-selected output directory and uv cache
#   network_boundary: external
#   network_notes: locked Python build/test dependencies
#   user_data_boundary: none
#   admin_only: false
#   tests: none
#   rollout: CI on Python 3.10, 3.11, and 3.12
#   rollback: remove the replay CI step
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: ucns_distributions_replay_installed_code
#   given: archives match the source inputs and dependencies resolve from the lock
#   then: each artifact installs without editable source, matches the archive, and resolves ucns inside its clean environment
#   class: evidence
# === END CONTRACTS ===

# Usage: bash tools/replay_distributions.sh . dist /tmp/ucns-replay python3.12
# OUTPUT must be new and outside ROOT. This covers packaging and import paths only.
set -euo pipefail
case "${PYTHONOPTIMIZE-}" in ""|0) ;; *) echo 'optimized Python mode cannot produce replay evidence' >&2; exit 2;; esac
bootstrap_uv=$(command -v uv)
test -f "$bootstrap_uv"
bootstrap_version=$("$bootstrap_uv" --version)
uv_pattern='^uv 0[.]11[.]18( \([a-z0-9_-]+\))?$'
if [[ ! "$bootstrap_version" =~ $uv_pattern ]]; then echo "unsupported uv: $bootstrap_version" >&2; exit 2; fi
bootstrap_sha=$(sha256sum "$bootstrap_uv"); bootstrap_sha=${bootstrap_sha%% *}
repo=$(realpath "$1")
dist=$(realpath "$2")
output=$(realpath -m "$3")
runtime=${4:-python3}
case "$output/" in "$repo/"*) echo 'OUTPUT must be outside source' >&2; exit 2;; esac
test ! -e "$output"
mkdir -p "$output"
"$bootstrap_uv" export --project "$repo" --locked --extra test --extra build --no-emit-project --no-dev --format requirements.txt --output-file "$output/dependencies.txt" >/dev/null
"$bootstrap_uv" venv --python "$runtime" "$output/verification-venv"
"$bootstrap_uv" pip sync --python "$output/verification-venv/bin/python" --require-hashes "$output/dependencies.txt"
installer_uv="$output/verification-venv/bin/uv"
installer_version=$("$installer_uv" --version)
if [[ ! "$installer_version" =~ $uv_pattern ]]; then echo 'locked uv version mismatch' >&2; exit 2; fi
installer_sha=$(sha256sum "$installer_uv"); installer_sha=${installer_sha%% *}
"$output/verification-venv/bin/python" "$repo/tools/verify_distributions.py" "$repo" "$dist"
(cd "$dist"; sha256sum ./*.whl ./*.tar.gz) > "$output/archives.sha256"
mkdir "$output/source"
tar -xzf "$dist"/*.tar.gz -C "$output/source"
source_root=$(find "$output/source" -mindepth 1 -maxdepth 1 -type d)
snapshot_tool="$repo/tools/_distribution_evidence.py"
"$output/verification-venv/bin/python" "$snapshot_tool" snapshot "$source_root" "$output/source-snapshot.json"
for kind in wheel sdist; do
  "$output/verification-venv/bin/python" "$snapshot_tool" verify-snapshot "$source_root" "$output/source-snapshot.json"
  environment="$output/$kind-venv"
  "$installer_uv" venv --python "$runtime" "$environment"
  "$installer_uv" pip sync --python "$environment/bin/python" --require-hashes "$output/dependencies.txt"
  if [ "$kind" = wheel ]; then artifact=("$dist"/*.whl); else artifact=("$dist"/*.tar.gz); fi
  artifact_uri=$("$output/verification-venv/bin/python" - "${artifact[0]}" <<'PYTHON'
import hashlib
from pathlib import Path
import sys
if sys.flags.optimize:
    raise SystemExit("optimized Python mode cannot produce replay evidence")
artifact = Path(sys.argv[1])
print(artifact.as_uri() + "#sha256=" + hashlib.sha256(artifact.read_bytes()).hexdigest())
PYTHON
  )
  "$installer_uv" pip install --python "$environment/bin/python" --no-deps --no-build-isolation "ucns @ $artifact_uri"
  (
    cd "$source_root"
    env -u PYTHONPATH -u PYTHONHOME PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX="$output/$kind-bytecode" PATH="$environment/bin:$PATH" \
      "$environment/bin/python" - "$output/$kind-import.json" "$dist"/*.whl "${artifact[0]}" <<'PY'
import hashlib
import json
from pathlib import Path
import sys
if sys.flags.optimize:
    raise SystemExit("optimized Python mode cannot produce replay evidence")
import ucns
from tools._distribution_evidence import installed_inventory

installed = Path(ucns.__file__).resolve()
assert installed.is_relative_to(Path(sys.prefix)), installed
initial = installed.read_bytes()
expected = {p.relative_to(Path("src")).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in Path("src/ucns").rglob("*") if p.is_file() and "__pycache__" not in p.parts}
def installed_sources():
    entries = tuple(installed.parent.rglob("*"))
    assert not any(path.is_symlink() for path in entries), "installed package contains a symlink"
    return {"ucns/" + p.relative_to(installed.parent).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in entries if p.is_file() and "__pycache__" not in p.parts}
assert installed_sources() == expected
inventory = installed_inventory(Path(sys.argv[2]), Path(sys.argv[3]))
origins = {name: str(Path(module.__file__).resolve()) for name, module in sys.modules.items() if (name == "ucns" or name.startswith("ucns.")) and getattr(module, "__file__", None)}
assert all(Path(path).is_relative_to(installed.parent) for path in origins.values()), origins
Path(sys.argv[1]).write_text(json.dumps({
    "python": sys.version, "ucns_path": str(installed),
    "ucns_init_sha256": hashlib.sha256(initial).hexdigest(),
    "installed_source_sha256": expected, "installed_distribution": inventory,
    "imported_origins": origins,
}, indent=2) + "\n")
PY
  )
  "$output/verification-venv/bin/python" "$snapshot_tool" verify-snapshot "$source_root" "$output/source-snapshot.json"
done
(cd "$dist"; sha256sum -c "$output/archives.sha256")
"$output/verification-venv/bin/python" "$snapshot_tool" verify-snapshot "$source_root" "$output/source-snapshot.json"
"$output/verification-venv/bin/python" "$repo/tools/verify_distributions.py" "$repo" "$dist"
test "$(sha256sum "$bootstrap_uv" | cut -d ' ' -f 1)" = "$bootstrap_sha"
test "$(sha256sum "$installer_uv" | cut -d ' ' -f 1)" = "$installer_sha"
printf 'bootstrap %s %s\ninstaller %s %s\n' "$bootstrap_version" "$bootstrap_sha" "$installer_version" "$installer_sha" > "$output/uv.txt"
echo "Wheel and sdist installations match the archived package."
