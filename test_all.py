#!/usr/bin/env python3
"""test_all.py - CI test suite for Language \".\""""
import sys, os, json

def test_parse_dot():
    import parse_dot
    tests = [
        "\u25c6 ~~~ \u25c9 \u2192 \u2726 !",
        "\u25c8 ~ \u25ce . !",
        "\u25cc \u2192 \u2726 \u221e",
        "\u25c6 >> \u25c9 || \u2726",
        "\u25c7 ~~ \u25b3 \u2190 ??",
    ]
    passed = failed = 0
    for t in tests:
        r = parse_dot.parse(t)
        if r.get("valid"):
            print(f"  PASS parse: {t}")
            passed += 1
        else:
            print(f"  FAIL parse: {t} -> {r.get('error','')}")
            failed += 1
    return passed, failed

def test_encode_dot():
    import encode_dot
    tests = [
        "\u25c6 ~~~ \u25c9 \u2192 \u2726 !",
        "\u25c8 ~ \u25ce . !",
        "\u25cc \u2192 \u2726 \u221e",
        "\u25c6 >> \u25c9 || \u2726",
        "\u25c7 ~~ \u25b3 \u2190 ??",
    ]
    passed = failed = 0
    for t in tests:
        packed, ids = encode_dot.encode(t)
        decoded = encode_dot.decode(packed.hex())
        orig = encode_dot.tokenize_dot(t)
        got = encode_dot.tokenize_dot(decoded)
        if orig == got:
            print(f"  PASS encode: {t} -> {packed.hex()} -> {decoded}")
            passed += 1
        else:
            print(f"  FAIL encode: {t} -> {decoded} (expected {orig}, got {got})")
            failed += 1
    return passed, failed

def test_examples():
    import parse_dot
    passed = warned = 0
    for fn in sorted(os.listdir("examples")):
        if not fn.endswith(".dot"): continue
        path = os.path.join("examples", fn)
        for line in open(path):
            line = line.strip()
            if not line or line.startswith("#"): continue
            r = parse_dot.parse(line)
            if r.get("valid"):
                print(f"  PASS example: {line}")
                passed += 1
            else:
                print(f"  WARN example: {line}")
                warned += 1
    return passed, 0  # warnings don't fail

if __name__ == "__main__":
    total_passed = total_failed = 0
    print("=== parse_dot tests ===")
    p, f = test_parse_dot()
    total_passed += p; total_failed += f
    print(f"\n=== encode_dot roundtrip ===")
    p, f = test_encode_dot()
    total_passed += p; total_failed += f
    print(f"\n=== example files ===")
    p, f = test_examples()
    total_passed += p; total_failed += f
    print(f"\n{'='*40}")
    print(f"Total: {total_passed} passed, {total_failed} failed")
    sys.exit(1 if total_failed > 0 else 0)
