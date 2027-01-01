---
name: ctr-own-character
description: Build a new character with its own body, proportions and motion on an existing slot: the default method for any humanoid, creature or robot.
---

# ctr-own-character

**Use when:** The user wants a new character that must look like itself, not like the donor in a costume.

## Inputs
- design or model
- a free slot (ctr-donor-selection)

## Procedure
1. Follow workflows/own_character.md step by step; it names the command and the pass mark of each step.
2. Read knowledge/lessons/own_proportions.md for the pitfalls before the motion step.
3. Show the user a design picture before modelling and a pose sheet (idle, full steer left and right, land, podium) before installing.
4. Keep a notes file in the work folder: slot, carriers, decisions, numbers, what the user said.

## Output and validation
One validated zip, a pose sheet, the QA numbers.

## Failure and recovery
Looks stiff: ctr-animation. Looks flat: bake occlusion, widen the value range between materials. Too heavy: ctr-memory-budget.

## References
- `workflows/own_character.md`
- `knowledge/lessons/own_proportions.md`
- `knowledge/character_rules.md#6b`
- `knowledge/field/characters/19_WORKFLOWS.md`
- `knowledge/field/characters/15_FAILED_ATTEMPTS_AND_WRONG_ASSUMPTIONS.md`
