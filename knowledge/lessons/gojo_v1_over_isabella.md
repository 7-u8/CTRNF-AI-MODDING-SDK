# Gojo (V1) over Isabella default (Nov 6 2026 EU; Nov 23 USA)

Source: Free Fire rip, unrigged, hashed emission materials. Built with Skin Maker's transfer path + own build script; voices from mp3s.

| Symptom | Root cause | Fix | Verified |
|---|---|---|---|
| launcher refused the mod | Isabella entries in the paks were not pristine (earlier in-place attempts) | restore entries to pristine first | game |
| parts missing | HASHED emission materials, no real alpha | convert to opaque Principled | game |
| floating open hands | source arms at 38 deg; bind pose 57 deg | repose arms in Blender (38 -> 57) | game screenshots v2 |
| belly spikes / torn jacket | donor weight transfer: jacket torso on arm bones, braid/hair weights on clothes | heat "sleeve share" cap; braid->head weight removed; face/hair 100% head; own fist about the knuckles slid to HandAttach | game, stretch 252 -> 31 tris |
| voices cut at 11 kHz/46% | Skin Maker voices.apply copies a full clip into each of 44 samples per language; trim bug | store each clip once per language, repoint all bank events (32 kHz, no cut) | game |
| USA: 4 voice languages at 16 kHz | regional difference | same method | game |
| owner wanted direct replacement, not a launcher mod | — | in-place write into update/update2 + juicedomain paks with undo bins (later replaced by the SDK's named backups) | game (works online too) |

Lessons: pristine entries are a precondition; repose arms before fitting; measure stretch in the driving anim.
