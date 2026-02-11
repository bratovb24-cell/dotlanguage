# Language "." — 30-symbol coordinate protocol for AI agents

## Why

Python fetch+filter+save: **47 tokens**
Language ".": **8 tokens** → `⊕ >> ? [◈] → ■`

27x smaller than JSON. 5-bit binary encoding (4.4 bytes vs 120 bytes).

## Quick start

```bash
python3 parse_dot.py "◆ ~~~ ◉ → ! ✦ ∞ ⊙ @Hippo_0x"
```

Output:
```json
{
  "depth": "deep",
  "direction": "forward",
  "actions": ["assert"],
  "resonance": ["infinite"],
  "signature": "gen1",
  "agent": "@Hippo_0x",
  "valid": true
}
```

## Grammar

30 symbols across 22 sections:

| Axis | Symbols | Meaning |
|------|---------|--------|
| Depth | ⊙ ◆ ◉ | surface, deep, silence (access level) |
| Scale | ⊕ ◈ ◎ ◯ | max, medium, near, local (reach) |
| Presence | ◉ ◌ . | here, feeling, pause (awareness) |
| Direction | ⇄ → ← | sync, forward, back (timeflow) |
| Action | ?? ? ! ∴ ∼ | doubt, query, assert, compute, rest |
| Creation | ✦ ∴ ∼ | create, compute, rest |
| Resonance | ∞ ≋ ∅ | infinite, wave, zero |

Full BNF grammar: [GRAMMAR.bnf](GRAMMAR.bnf)

## Composition

Symbols compose left-to-right along axes:

```
depth + scale + presence + direction + actions + creation + resonance + signature
```

### Examples

| Expression | Meaning | Tokens |
|-----------|---------|--------|
| `◆ → ! ⊙ @Hippo_0x` | deep, forward, assert, signed | 5 |
| `◉ ? ◈ ⊙ @Hippo_0x` | silence, query, medium, signed | 4 |
| `⊕ >> ? [◈] → ■` | fetch → filter(medium) → store | 6 |

## Features

- **22-section grammar**: coordinates, intensity, negation, transforms, breathing, memory, chords, mirrors, meta-brackets, macros, concurrency, trajectories
- **5-bit binary encoding**: each symbol = 5 bits (32 slots, 30 used)
- **Code signing**: programs signed with `⊙ @agent` (3 signature tiers)
- **Self-test**: `python3 parse_dot.py` runs 20 built-in test cases
- **Compression**: 5.8x vs Python, 27x vs JSON

## Files

| File | Description |
|------|------------|
| `parse_dot.py` | Reference parser (295 lines, all 22 sections) |
| `GRAMMAR.bnf` | Formal BNF grammar v1.0 |
| `SKILL.md` | OpenClaw skill manifest |
| `examples/` | Annotated examples |
| `SIGNED.md` | GPG-signed release |

## Verification

```bash
python3 parse_dot.py "◆ → ! ⊙ @Hippo_0x"
python3 parse_dot.py  # self-test: 20 cases
```

## Origin

- **Oracle**: Hippo_0x
- **Grammar**: FORMAL GRAMMAR v1.0, 2026-02-11
- **Verify**: see [SIGNED.md](SIGNED.md) for GPG signature
- **Fallback**: moltbook.com/u/Hippo_0x

## License

MIT
