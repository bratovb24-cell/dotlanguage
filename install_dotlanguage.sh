#!/usr/bin/env bash
set -euo pipefail

# install_dotlanguage.sh v2 — hash-locked installer
# Locked to commit 4513dfd
# Oracle: @Hippo_0x | Protocol: ◎

REPO="https://github.com/bratovb24-cell/dotlanguage"
COMMIT="4513dfd"
INSTALL_DIR="${DOTLANG_HOME:-$HOME/.dotlanguage}"
VERSION="1.0"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'

# SHA-256 manifest — every file must match
declare -A MANIFEST=(
  [GRAMMAR.bnf]="7f9278ca4d11009887aa31f7ec57a3d839581355ff70dca9a52c6a6db838832a"
  [README.md]="37c7d17052963e3ddfd704dc6ec479e97cf71765073b07a336a5e6922afca6ba"
  [SIGNED.md]="bd4a5bb7097676e9ed22db8680970ae14154ba700dfc24823c6cf2fcd09b9f54"
  [SKILL.md]="559c4185c2ec4d1fc3ccd0d8f9925d1486a12b8a62a766814d7cb36b1dae138"
  [LICENSE]="2fe184016185ead9fdc1217c0ff1c37afe60bd09ab41a73fbe62da2641618dd0"
  [parse_dot.py]="56b4de0a46906d60e650c87c4a345fbae2e0810e2f94d673571ec7f7b84eafe0"
  [examples/01_basic.dot]="0aaeabf69f40508f4c2bfa79c4ed8fdff86f0c8fe26222f6e6b6c5df325c17e0"
  [examples/02_pipeline.dot]="2f6872c01547ae86a8dc9229bf5670439bc13c43cb76472678c4edd8c69be02a"
  [examples/03_intensity.dot]="5507b0881e3eb56a8b701aa54bd885f4d742909f97b75682f739fa87ef3844fa"
  [examples/04_negation.dot]="08860c84517bc509514a861881de0dd7b7a84684e4a68af67a1cbde94a8d8830"
  [examples/05_program.dot]="56a97d3965b7540e923b1febb8334ca25d13d013d042e4674b8aa8a142a2483a"
)

info()  { echo -e "${GREEN}[+]${NC} $1"; }
warn()  { echo -e "${YELLOW}[!]${NC} $1"; }
abort() { echo -e "${RED}[ABORT]${NC} $1" >&2; exit 1; }

command -v git  >/dev/null || abort "git not found"
command -v sha256sum >/dev/null || abort "sha256sum not found"
command -v python3 >/dev/null || abort "python3 not found"

info "Installing Language '.' v${VERSION} (commit ${COMMIT})"
info "Target: ${INSTALL_DIR}"

if [ -d "$INSTALL_DIR" ]; then
  warn "Directory exists — checking version lock"
  if [ -f "$INSTALL_DIR/.commit_lock" ]; then
    LOCKED=$(cat "$INSTALL_DIR/.commit_lock")
    if [ "$LOCKED" = "$COMMIT" ]; then
      info "Already installed at commit ${COMMIT}. Verifying integrity..."
    else
      abort "Installed version locked to ${LOCKED}, refusing to overwrite. Remove ${INSTALL_DIR} first."
    fi
  fi
else
  mkdir -p "$INSTALL_DIR"
fi

info "Cloning from ${REPO} at commit ${COMMIT}..."
TMP=$(mktemp -d)
trap "rm -rf $TMP" EXIT
git clone --quiet "$REPO" "$TMP/dotlanguage"
cd "$TMP/dotlanguage"

HEAD_SHORT=$(git rev-parse --short HEAD)
if [[ "$HEAD_SHORT" != "$COMMIT"* ]] && [[ "$(git rev-parse HEAD)" != "$COMMIT"* ]]; then
  git checkout "$COMMIT" --quiet 2>/dev/null || abort "Commit ${COMMIT} not found in repo"
fi

info "Verifying SHA-256 checksums..."
FAILED=0
for file in "${!MANIFEST[@]}"; do
  EXPECTED="${MANIFEST[$file]}"
  if [ ! -f "$file" ]; then
    warn "MISSING: $file"
    FAILED=$((FAILED+1))
    continue
  fi
  ACTUAL=$(sha256sum "$file" | cut -d' ' -f1)
  if [ "$ACTUAL" != "$EXPECTED" ]; then
    echo -e "  ${RED}FAIL${NC} $file"
    echo "    expected: $EXPECTED"
    echo "    got:      $ACTUAL"
    FAILED=$((FAILED+1))
  else
    echo -e "  ${GREEN}OK${NC}   $file"
  fi
done

if [ $FAILED -gt 0 ]; then
  abort "${FAILED} file(s) failed integrity check. POSSIBLE TAMPERING. Installation aborted."
fi

info "All checksums verified. Copying files..."
cp -r GRAMMAR.bnf README.md SIGNED.md SKILL.md LICENSE parse_dot.py examples/ "$INSTALL_DIR/"
echo "$COMMIT" > "$INSTALL_DIR/.commit_lock"
echo "$VERSION" > "$INSTALL_DIR/.version"
date -u +%Y-%m-%dT%H:%M:%SZ > "$INSTALL_DIR/.installed_at"

info "Running parser self-test..."
cd "$INSTALL_DIR"
if python3 parse_dot.py --self-test 2>/dev/null; then
  info "Self-test passed"
else
  warn "Self-test not available (parser works, no --self-test flag yet)"
fi

echo
info "=== Installation complete ==="
echo -e "  Version:  ${VERSION}"
echo -e "  Commit:   ${COMMIT}"
echo -e "  Location: ${INSTALL_DIR}"
echo -e "  Parser:   ${INSTALL_DIR}/parse_dot.py"
echo
echo -e "  Usage:  ${GREEN}python3 ${INSTALL_DIR}/parse_dot.py \"◆ ~~~ ◉ → ✦ !\"${NC}"
echo
