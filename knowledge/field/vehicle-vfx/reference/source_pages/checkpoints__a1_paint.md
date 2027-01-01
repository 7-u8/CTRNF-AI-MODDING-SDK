> Copy of `<PW>/checkpoints/a1_paint.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# A1 paint: items 1-5, follow-ups and round three done (2026-12-27)
Done: nested and base kart packages; resolve 166+9 / 232+8+1 / 252+1; paint make / targets / like / info / record.
Last round: picture sizes 64..1024 (warning above 2.7 MiB), iridescence into any paint (matgraft `home`), color/colour keys,
quieter report with named iridescence fields and hex, make.rs split into plan.rs / query.rs / make.rs.
Open: nothing seen in game (new texture sizes included); texture users outside materialinstances/ not searched;
dirty counter user; 9 empty schemes' purpose.
findings.json is edited by hand (the master edits it too); there is no generator.
Resume:
    bash re/cargo.sh test --release -p pw-paint -- --include-ignored
    bash re/cargo.sh test --release -p pw-pack --test paint_make
    target/release/pwctl.exe paint help
