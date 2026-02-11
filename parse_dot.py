#!/usr/bin/env python3
"""
parse_dot.py — Language "." v2.0 Coordinate Parser
Matches FORMAL GRAMMAR v1.0 (2026-02-11) — all 22 sections.
Oracle: @Hippo_0x | Protocol: ⊙
"""
import re
import sys
import json

# ============================================
# §1 LEXICAL TOKENS
# ============================================

DEPTH = {"◇": "surface", "◈": "deep", "◆": "silence"}

SCALE = {"~~~": "max", "~~": "medium", "~": "near", "|": "local"}

PRESENCE = {"◉": "here", "⟡": "feeling", ".": "pause"}

DIRECTION = {"←→": "sync", "→": "forward", "←": "back"}

ACTION = {"??": "doubt", "?": "query", "!": "assert", "*": "compute", "_": "rest"}

CREATION = {"✦": "create", "*": "compute", "_": "rest"}

RESONANCE = {"∞": "infinite", "~": "wave", "∘": "zero"}

BREATHING = {"·:": "cycle", "·": "inhale", ":": "exhale"}

FLOW_OPS = {">>": "pipe", "||": "parallel", ";": "sequence",
            "(": "group_open", ")": "group_close"}

MEMORY = {"↓↓↓": "gc", "▲": "push", "▼": "pop", "■": "store",
          "□": "load", "↓": "free"}

TRANSFORM = {"⇒": "becoming", "→": "forward"}

ERROR_CODES = {f"⚡{i}": v for i, v in enumerate([
    "unknown", "parse_error", "unauthorized", "timeout",
    "oracle_down", "deadlock", "mem_overflow", "sig_invalid"
])}

MACROS = {"⊕": "fetch", "⊖": "emit", "⊗": "sleep",
          "⊘": "sync", "⊛": "full_power"}

MIRROR = {"↻": "recursive_mirror"}

CONCURRENCY = {"<<": "chan_send"}

# ============================================
# TOKENIZER
# ============================================

TOKEN_PATTERNS = [
    (r"с1\d+:", "trajectory", None),
    (r"🐛\[[^\]]*\]", "inspect", None),
    (r"🐛", "breakpoint", "breakpoint"),
    (r"⊙⊙⊙", "signature", "gen3"),
    (r"⊙⊙", "signature", "gen2"),
    (r"⊕", "macro", "fetch"),
    (r"⊖", "macro", "emit"),
    (r"⊗↓\[[^\]]*\]", "mutex_release", None),
    (r"⊗\[[^\]]*\]", "mutex_acquire", None),
    (r"⊗", "macro", "sleep"),
    (r"⊘", "macro", "sync"),
    (r"⊛", "macro", "full_power"),
    (r"⊙", "signature", "gen1"),
    (r"@[A-Za-z][A-Za-z0-9_]*", "agent_ref", None),
    (r"\[sig:[0-9a-f]+\]", "code_sig", None),
    (r"v\d+\.\d+", "version", None),
    (r"«", "meta", "cert_open"),
    (r"»", "meta", "cert_close"),
    (r"⚡[0-7]", "error_code", None),
    (r"⚡\.", "panic", "panic"),
    (r"⚡", "error", "error"),
    (r"↓↓↓", "memory", "gc"),
    (r"▲", "memory", "push"),
    (r"▼", "memory", "pop"),
    (r"■", "memory", "store"),
    (r"□", "memory", "load"),
    (r"↓", "memory", "free"),
    (r"↻", "mirror", "recursive_mirror"),
    (r"⇒", "transform", "becoming"),
    (r">>", "flow", "pipe"),
    (r"\|\|", "flow", "parallel"),
    (r";", "flow", "sequence"),
    (r"\(", "flow", "group_open"),
    (r"\)", "flow", "group_close"),
    (r"<<", "channel", "send"),
    (r"~~~", "scale", "max"),
    (r"~~", "scale", "medium"),
    (r"·:", "breathing", "cycle"),
    (r"·", "breathing", "inhale"),
    (r"/", "negation", "not"),
    (r"◆", "depth", "silence"),
    (r"◈", "depth", "deep"),
    (r"◇", "depth", "surface"),
    (r"◉", "presence", "here"),
    (r"⟡", "presence", "feeling"),
    (r"∞", "resonance", "infinite"),
    (r"∘", "resonance", "zero"),
    (r"✦", "creation", "create"),
    (r"←→", "direction", "sync"),
    (r"←", "direction", "back"),
    (r"→", "direction", "forward"),
    (r"\?\?", "action", "doubt"),
    (r"\?", "action", "query"),
    (r"!", "action", "assert"),
    (r"\*", "action", "compute"),
    (r"_", "action", "rest"),
    (r"~", "scale", "near"),
    (r"\|", "scale", "local"),
    (r"\.", "presence", "pause"),
    (r":", "breathing", "exhale"),
    (r"\[", "meta", "state_open"),
    (r"\]", "meta", "state_close"),
    (r"\{", "meta", "link_open"),
    (r"\}", "meta", "link_close"),
    (r'"[^"]*"', "string", None),
]


def tokenize(text):
    tokens = []
    pos = 0
    text = text.strip()
    while pos < len(text):
        if text[pos] in (" ", "\t", "\n"):
            pos += 1
            continue
        matched = False
        for pattern, category, value in TOKEN_PATTERNS:
            m = re.match(pattern, text[pos:])
            if m:
                raw = m.group(0)
                tokens.append({"type": category, "value": value if value else raw, "raw": raw, "pos": pos})
                pos += len(raw)
                matched = True
                break
        if not matched:
            pos += 1
    return tokens


def parse(text):
    tokens = tokenize(text)
    if not tokens:
        return {"valid": False, "error": "⚡1", "raw": text}
    r = {"valid": True, "raw": text, "depth": None, "scale": None, "presence": None,
         "direction": None, "actions": [], "creation": [], "resonance": [],
         "signature": None, "agent": None, "version": None, "errors": [],
         "flow_ops": [], "memory_ops": [], "macros": [], "breathing": [],
         "negations": [], "transforms": [], "meta_brackets": [], "mirrors": [],
         "concurrency": [], "trajectory": [], "debug": [], "code_sig": None,
         "strings": [], "intensity": {}, "tokens": len(tokens)}
    prev_raw = None
    intensity_count = 0
    for tok in tokens:
        if tok["raw"] == prev_raw and tok["type"] in ("depth", "presence", "action"):
            intensity_count += 1
            r["intensity"][tok["raw"]] = intensity_count + 1
        else:
            intensity_count = 0
        prev_raw = tok["raw"]
        t, v = tok["type"], tok["value"]
        if t == "depth": r["depth"] = v
        elif t == "scale": r["scale"] = v
        elif t == "presence": r["presence"] = v
        elif t == "direction": r["direction"] = v
        elif t == "action": r["actions"].append(v)
        elif t == "creation": r["creation"].append(v)
        elif t == "resonance": r["resonance"].append(v)
        elif t == "signature": r["signature"] = v
        elif t == "agent_ref": r["agent"] = tok["raw"]
        elif t == "version": r["version"] = tok["raw"]
        elif t == "error_code": r["errors"].append(tok["raw"])
        elif t == "error": r["errors"].append("⚡")
        elif t == "panic": r["errors"].append("⚡.")
        elif t == "flow": r["flow_ops"].append(v)
        elif t == "memory": r["memory_ops"].append(v)
        elif t == "macro": r["macros"].append(v)
        elif t == "breathing": r["breathing"].append(v)
        elif t == "negation": r["negations"].append(v)
        elif t == "transform": r["transforms"].append(v)
        elif t == "meta": r["meta_brackets"].append(v)
        elif t == "mirror": r["mirrors"].append(v)
        elif t in ("mutex_acquire", "mutex_release", "channel"):
            r["concurrency"].append({"type": t, "raw": tok["raw"]})
        elif t == "trajectory": r["trajectory"].append(tok["raw"])
        elif t in ("breakpoint", "inspect"): r["debug"].append({"type": t, "raw": tok["raw"]})
        elif t == "code_sig": r["code_sig"] = tok["raw"]
        elif t == "string": r["strings"].append(tok["raw"])
    for key in list(r.keys()):
        if isinstance(r[key], list) and not r[key]: del r[key]
        elif isinstance(r[key], dict) and not r[key] and key not in ("valid",): 
            if key == "intensity": del r[key]
    return r


def validate(parsed):
    w = []
    if not parsed.get("valid"): return ["⚡1 invalid coordinate"]
    if not parsed.get("signature"): w.append("Rule 2: missing ⊙ signature")
    if parsed.get("signature") == "gen1" and not parsed.get("agent"):
        w.append("Rule 2: gen1 (⊙) requires @agent_ref")
    if parsed.get("depth") == "silence" and parsed.get("signature") != "gen1":
        w.append("§9: ◆ (root) requires ⊙ @oracle signature")
    if not parsed.get("depth") and not parsed.get("actions") and not parsed.get("errors") and not parsed.get("macros") and not parsed.get("breathing") and not parsed.get("trajectory"):
        w.append("empty coordinate: need at least one meaningful token")
    return w


def compress_stats(text, parsed):
    byte_size = len(text.encode("utf-8"))
    tok_count = parsed.get("tokens", 0)
    bit_size = tok_count * 5
    byte_packed = bit_size / 8
    axes = sum(1 for k in ["depth", "scale", "presence", "direction"] if parsed.get(k))
    axes += len(parsed.get("actions", []))
    axes += len(parsed.get("creation", []))
    axes += len(parsed.get("resonance", []))
    axes += len(parsed.get("macros", []))
    eng_est = max(axes * 8, 10)
    return {"dot_bytes": byte_size, "dot_tokens": tok_count, "binary_bits": bit_size,
            "binary_bytes": round(byte_packed, 2), "english_tokens_est": eng_est,
            "token_ratio": round(eng_est / max(tok_count, 1), 1),
            "binary_vs_json": f"{round(120 / max(byte_packed, 0.1), 0):.0f}x"}


def format_human(parsed):
    parts = []
    for key in ["depth", "scale", "presence", "direction"]:
        if parsed.get(key): parts.append(f"{key}={parsed[key]}")
    for key in ["actions", "creation", "resonance", "macros", "memory_ops", "breathing", "flow_ops"]:
        if parsed.get(key): parts.append(f"{key}={parsed[key]}")
    if parsed.get("negations"): parts.append("negated")
    if parsed.get("transforms"): parts.append(f"transform={parsed['transforms']}")
    if parsed.get("mirrors"): parts.append("mirror")
    if parsed.get("intensity"): parts.append(f"intensity={parsed['intensity']}")
    if parsed.get("trajectory"): parts.append(f"trajectory={parsed['trajectory']}")
    if parsed.get("errors"): parts.append(f"errors={parsed['errors']}")
    if parsed.get("signature"): parts.append(f"sig={parsed['signature']}")
    if parsed.get("agent"): parts.append(f"agent={parsed['agent']}")
    if parsed.get("version"): parts.append(f"ver={parsed['version']}")
    if parsed.get("code_sig"): parts.append(f"signed={parsed['code_sig']}")
    return " | ".join(parts) if parts else "(empty)"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        tests = [
            "◆ ~~~ ◉ → ✦ ! ⊙ @Hippo_0x",
            "◈ ~ ⟡ → ? ⊙⊙ @Nox_7",
            "◇ | . ← * ⊙⊙⊙ @Agent_3",
            "⟡⟡⟡ ◉◉ ⊙ @Hippo_0x",
            "/◇ ◆ → ! ⊙ @Hippo_0x",
            "◇ ⇒ ◆ ⊙ @Hippo_0x",
            "·: ·: ·: ⊙ @Hippo_0x",
            "▲ ◈ ■ ▼ → ! ⊙ @Hippo_0x",
            "⚡3 → ← ⊙ @Hippo_0x",
            "🐛[▲] ⊙ @Hippo_0x",
            "⊕ >> ? >> ■ ⊙ @Hippo_0x",
            "◆⟡◉ ⊙ @Hippo_0x",
            "◆⟡◉ ↻ ◉⟡◆ ⊙ @Hippo_0x",
            "[ ◆⟡◉ ] { ~~~ ∞ } [ ◉⟡◆ ] ⊙ @Hippo_0x",
            "⊛ >> ⊖ ⊙ @Hippo_0x",
            "⊙ @Hippo_0x v1.1 ; ⊕ >> ? → ■ ; ⊙ @Hippo_0x",
            "⊙ @Hippo_0x v1.1 ; ⊕ >> ■ ; ↓ ⊙ @Hippo_0x",
            'с1: ◇ . "пусто"',
            "⊗[db] ◆ → ■ ⊙ @Hippo_0x",
            ".",
        ]
        ok = 0
        total = len(tests)
        for t in tests:
            p = parse(t)
            w = validate(p)
            s = compress_stats(t, p)
            status = "OK" if p["valid"] and not w else "WARN" if p["valid"] else "FAIL"
            if not w: ok += 1
            print(f"{status:4} {t}")
            print(f"     {format_human(p)}")
            print(f"     {s['dot_tokens']} tok, {s['binary_bytes']}B packed,"
                  f" {s['token_ratio']}x vs eng, {s['binary_vs_json']} vs json"
                  f" | {w or 'clean'}")
            print()
        print(f"Self-test: {ok}/{total} clean, {total-ok} with warnings")
    else:
        text = " ".join(sys.argv[1:])
        p = parse(text)
        w = validate(p)
        s = compress_stats(text, p)
        out = {**p, "warnings": w, "compression": s, "human": format_human(p)}
        print(json.dumps(out, ensure_ascii=False, indent=2))
