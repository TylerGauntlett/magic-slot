---
id: T-0633
title: Take out the stops in the card macros that nothing needs, so that filing comes back towards 30 minutes
lane: fw
phase: F1
status: todo
priority: 2
model: opus
depends_on: [T-0622, T-0632]
needs: none
outputs: [simulation/klipper/config/machine.cfg, docs/interfaces/ICD-03-motion.md, lanes/fw/findings/T-0633.md]
claimed_by:
---

## Goal

Of about 13 s a card move, some 3 s are Klipper starting again after an `M400` or a probe. Filing 100 cards onto both levels is about 36 minutes for that reason, against Tyler's 30. After this task the macros stop only where something has to be read or switched at that moment.

## Context

- `lanes/qa/findings/T-0622.md`: the waits by command (a touch 1.10 s, a lift 0.42, a journey about 0.3); `simulation/klipper/config/machine.cfg`: `grep -n M400`, TOUCH, GRIP, LIFT, RELEASE, GOTO_POCKET; ICD-03 for what each command promises when it returns
- LIFT asks for `variable_f_z` (50 mm/s), so a faster lift after B-002 step 34 needs that raised with `max_z_velocity`: one of the two should follow the other

## Acceptance criteria

- [ ] Each `M400` and each probe start in a card move is listed with what needs it; those that nothing needs are gone. What a command promises on return (the service reads sensors then) is unchanged, or ICD-03 says what changed. No stop that guards a card, a cover or a held position is taken out.
- [ ] The gain is read on the real Klipper with the simulated board, command by command, before and after, and the twin's clock follows; the finding says what filing 100 cards takes now.
- [ ] The lift's speed is set in one place, or a check fails when `variable_f_z` is below `max_z_velocity`.
- [ ] TH-T4's figures follow (`release checks`, check 7). No file in `release/guide/` is edited.
- [ ] `sim-klipper`, `service moonraker`, `bench pages`, `board` and what else starts are green. Finding with evidence tags, Impacts, Proposed next tasks and Judgment calls (do not number calls yourself).

## Out of scope

- Higher speeds or accelerations: B-002 and the first build measure those.

Created by R-20270102-2048-reviewer (2027-01-02) from the review of T-0622 (#930). The order point does not wait for it.
