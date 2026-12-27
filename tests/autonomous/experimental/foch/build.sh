#!/usr/bin/env bash
# Explicit optional setup only. Uses public upstream GitHub and crates.io; no game/Steam/CI or external execution service.
set -euo pipefail
dst=${1:?supply a NEW directory outside the game mod}
if test -e "$dst"; then echo 'Choose a new directory (no existing files will be overwritten).' >&2; exit 2; fi
command -v rustc >/dev/null && command -v cargo >/dev/null || { echo 'This optional group requires the upstream pinned Rust toolchain 1.95.0, Cargo, git and a C toolchain.' >&2; exit 2; }
rev=25f5d836007d165d3ac3cf91b68f4ddb54ec37ee
git init -q -- "$dst"
cd "$dst"
git fetch -q --depth=1 https://github.com/Acture/foch.git "$rev"
git checkout -q --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$rev"
git submodule update --init --depth=1 -- src/packages/tree-sitter-paradox src/packages/foch/vendor/cwtools-eu4-config plugins/eu4-dynamic-trade-blackhole
# Deliberately do not clone the author's unrelated notes submodule.
test "$(git -C src/packages/tree-sitter-paradox rev-parse HEAD)" = 9a21dfcfdb5d6f6d6cec4c4d931c95c7a927286c
test "$(git -C src/packages/foch/vendor/cwtools-eu4-config rev-parse HEAD)" = a85622d368bbb7afca938ed70fdd5eda44aec769
test "$(git -C plugins/eu4-dynamic-trade-blackhole rev-parse HEAD)" = 4a22522d3ed049020f0aadd98ce8934cefb7b07b
test "$(rustc --version | cut -d' ' -f2)" = 1.95.0 || { echo 'Wrong Rust version' >&2; exit 2; }
export CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
timeout 900 cargo build --locked -j "${JOBS:-2}" -p foch-cli --bin foch
./target/debug/foch --version
printf 'FOCH_BIN=%s/target/debug/foch\n' "$PWD"
