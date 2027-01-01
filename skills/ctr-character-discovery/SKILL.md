---
name: ctr-character-discovery
description: Pick and study the donor (the driver/outfit to replace): keys, outfits, LODs, textures, materials, banks, icons, skeleton.
---

# ctr-character-discovery

**Use when:** Before any character, skin or voice work; when the user names a character to replace.

## Inputs
- driver name (map it to a key with knowledge/registry/drivers.json)

## Procedure
1. py tools/ctr.py --json drivers
2. py tools/ctr.py --json lookup <key>
3. py tools/sm.py --json donor <key>   (outfits, LOD draws/materials/bytes, bind joints, arm angle, clip scales; ~1 min)
4. py tools/sm.py --json texture-info <key>
5. py tools/sm.py --json materials <key>
6. py tools/ctr.py --json voice-bank <key>
7. Choose the outfit: default stem = key (replaces its Alt recolours too), or a gpN_skin_* outfit (own mesh, own textures) to leave the default alone.
8. Write down: host material(s), colour map path(s), LOD count and byte budgets, skeleton face bones, select icon number.

## Output and validation
A donor sheet (JSON outputs saved in your work folder).

## Failure and recovery
Key not found: ctr.py drivers lists every key; older/newer keys exist (koalakong vs kkg). Ask the user when the name is ambiguous.

## References
- `knowledge/registry/drivers.json`
- `knowledge/architecture.md`
