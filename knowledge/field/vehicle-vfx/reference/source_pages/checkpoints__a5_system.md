> Copy of `<PW>/checkpoints/a5_system.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# A5 checkpoint
## done
- item 1 registry: crates/pw-system/src/registry.rs, `system list|find|show`, tests/registry.rs (2 pass)
## next
- items 2..8
## resume
- bash re/cargo.sh test --release -p pw-system
- binary: target/release/examples/pw_system.exe
- item 2 keys/network: findings system.key.* net.* attach.*
- item 3 manager: src/life.rs, tests/life_engine.rs (engine compare, pass)

## Items 4, 5 done
- `pw_system::memory`: `system deps <item..>` (files, archive, users, missing), `system budget <item..|all>`; tests in tests/registry.rs.
- Component loaders (0xe79400/94d0/9590) compared with life::Part. Open: behaviour when a pool is full.
- Next: items 6 (menus), 7 (plan-add), 8 (hidden).
- Item 6: `pw_system::menu` (`system menu`), comparators compared with engine (tests/menu_engine.rs). Item 7: `system plan-add` (add / replace, manifest for `pwctl pack build`), tests/plan.rs. Next: item 8.
- Item 8: `system hidden` (class census), findings system.hidden.*. All items done; open: full-pool behaviour, ghost serialization, split-screen menu layout, level archives not scanned.

## Round two (2026-12-27): done
- `system replace`, `system targets`, `system sticker [info]`; tests: crates/pw-pack/tests/replace.rs (2), pw-system (targets test in tests/registry.rs).
- system.key.2 split: layout executable-verified, consequence experimental (save reader still not found).
- Pool full: system.mem.6 (chain) and system.mem.7 (predicted stuck spawn, experimental). Not traced: later updater of the package object status; custom visual chunks.
- Open: which menu font draws item names; CPU racers' run-time picks; decal UVs of 8 kart records; nothing seen in game.
