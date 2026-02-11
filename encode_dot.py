#!/usr/bin/env python3
"""encode_dot.py - 5-bit binary encoder/decoder for Language "."

Encodes Language "." coordinate expressions into compact binary form.
5 bits per symbol = up to 32 symbols. 30 used, 2 reserved.

Usage:
    python3 encode_dot.py encode "\u25c6 ~~~ \u25c9 \u2192 \u2726 !"
    python3 encode_dot.py decode <hex>
    python3 encode_dot.py stats "\u25c6 ~~~ \u25c9 \u2192 \u2726 !"
    python3 encode_dot.py self-test
"""
import sys
import json
import struct

# ===========================================
# 5-BIT SYMBOL TABLE (Section 19 of Grammar)
# 30 symbols = 5 bits each (2^5 = 32 slots)
# ===========================================

SYMBOL_TABLE = {
    # Depth (Section 2)
    "\u25cc": 0,   # surface
    "\u25c7": 1,   # deep
    "\u25c8": 2,   # silence
    # Scale (Section 3)
    "~~~": 3,  # max
    "~~": 4,   # medium
    "~": 5,    # near
    "|": 6,    # local
    # Presence (Section 4)
    "\u25ce": 7,   # here
    "\u25b3": 8,   # feeling
    ".": 9,    # pause
    # Direction (Section 5)
    "\u2194": 10,  # sync
    "\u2192": 11,  # forward
    "\u2190": 12,  # back
    # Action (Section 6)
    "??": 13,  # doubt
    "?": 14,   # query
    "!": 15,   # assert
    "*": 16,   # compute
    "_": 17,   # rest
    # Creation (Section 7)
    "\u2726": 18,  # create
    "\u2731": 19,  # compute/star
    # Resonance (Section 8)
    "\u221e": 20,  # infinite
    "\u223c": 21,  # wave
    "\u25cb": 22,  # zero
    # Breathing (Section 9)
    ":": 23,   # cycle
    "\u00b7": 24,  # inhale
    ";": 25,   # exhale (overloaded; context resolves)
    # Core coordinates
    "\u25c6": 26,  # diamond/origin
    "\u25c9": 27,  # target/bullseye
    # Flow
    ">>": 28,  # pipe
    "||": 29,  # parallel
    # Reserved
    # 30: reserved
    # 31: END marker
}

END_MARKER = 31
BITS_PER_SYMBOL = 5

# Reverse table
ID_TO_SYMBOL = {v: k for k, v in SYMBOL_TABLE.items()}
ID_TO_SYMBOL[END_MARKER] = "<END>"


def tokenize_dot(text):
    """Tokenize a dot-language string into symbols."""
    tokens = []
    i = 0
    text = text.strip()
    while i < len(text):
        if text[i] == " ":
            i += 1
            continue
        matched = False
        # Try longest match first (~~~ before ~~, ?? before ?, >> before >, || before |)
        for length in (3, 2, 1):
            candidate = text[i:i+length]
            if candidate in SYMBOL_TABLE:
                tokens.append(candidate)
                i += length
                matched = True
                break
        if not matched:
            # Unknown symbol - skip with warning
            print(f"  [warn] Unknown symbol at pos {i}: {repr(text[i])}", file=sys.stderr)
            i += 1
    return tokens


def encode(text):
    """Encode dot-language text to packed binary."""
    tokens = tokenize_dot(text)
    if not tokens:
        return b"", []
    
    # Convert to 5-bit IDs
    ids = []
    for tok in tokens:
        if tok in SYMBOL_TABLE:
            ids.append(SYMBOL_TABLE[tok])
        else:
            print(f"  [warn] Skipping unknown token: {repr(tok)}", file=sys.stderr)
    ids.append(END_MARKER)
    
    # Pack into bytes: each symbol = 5 bits
    bitstream = 0
    total_bits = 0
    for sym_id in ids:
        bitstream = (bitstream << BITS_PER_SYMBOL) | sym_id
        total_bits += BITS_PER_SYMBOL
    
    # Pad to byte boundary
    pad_bits = (8 - (total_bits % 8)) % 8
    bitstream <<= pad_bits
    total_bits += pad_bits
    
    num_bytes = total_bits // 8
    packed = bitstream.to_bytes(num_bytes, byteorder="big")
    
    return packed, ids[:-1]  # exclude END from returned ids


def decode(hex_str):
    """Decode hex-packed binary back to dot-language symbols."""
    data = bytes.fromhex(hex_str)
    
    # Unpack bits
    bitstream = int.from_bytes(data, byteorder="big")
    total_bits = len(data) * 8
    
    # Extract 5-bit symbols
    symbols = []
    pos = total_bits - BITS_PER_SYMBOL
    
    # Read from MSB
    remaining = total_bits
    shift = total_bits - BITS_PER_SYMBOL
    while shift >= 0:
        sym_id = (bitstream >> shift) & 0x1F
        if sym_id == END_MARKER:
            break
        if sym_id in ID_TO_SYMBOL:
            symbols.append(ID_TO_SYMBOL[sym_id])
        shift -= BITS_PER_SYMBOL
    
    return " ".join(symbols)


def stats(text):
    """Show compression stats: dot vs JSON vs binary."""
    packed, ids = encode(text)
    hex_out = packed.hex()
    
    # JSON equivalent
    json_repr = json.dumps({"expression": text, "tokens": len(ids)}, ensure_ascii=False)
    
    dot_bytes = len(text.encode("utf-8"))
    json_bytes = len(json_repr.encode("utf-8"))
    bin_bytes = len(packed)
    
    print(f"Input:       {text}")
    print(f"Tokens:      {len(ids)}")
    print(f"Binary hex:  {hex_out}")
    print(f"Decoded:     {decode(hex_out)}")
    print()
    print(f"Size comparison:")
    print(f"  JSON:      {json_bytes:>4} bytes")
    print(f"  UTF-8 dot: {dot_bytes:>4} bytes")
    print(f"  5-bit bin: {bin_bytes:>4} bytes")
    print()
    if bin_bytes > 0:
        print(f"Compression vs JSON:  {json_bytes/bin_bytes:.1f}x")
        print(f"Compression vs UTF-8: {dot_bytes/bin_bytes:.1f}x")


def self_test():
    """Run built-in tests."""
    tests = [
        "\u25c6 ~~~ \u25c9 \u2192 \u2726 !",
        "\u25c8 ~ \u25ce . !",
        "\u25cc \u2192 \u2726 \u221e",
        "\u25c6 >> \u25c9 || \u2726",
        "\u25c7 ~~ \u25b3 \u2190 ??",
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        packed, ids = encode(test)
        hex_out = packed.hex()
        decoded = decode(hex_out)
        
        # Tokenize original for comparison
        original_tokens = tokenize_dot(test)
        decoded_tokens = tokenize_dot(decoded)
        
        if original_tokens == decoded_tokens:
            print(f"  PASS  {test} -> {hex_out} -> {decoded}")
            passed += 1
        else:
            print(f"  FAIL  {test}")
            print(f"        encoded: {hex_out}")
            print(f"        decoded: {decoded}")
            print(f"        expected tokens: {original_tokens}")
            print(f"        got tokens:      {decoded_tokens}")
            failed += 1
    
    print(f"\nResults: {passed} passed, {failed} failed")
    
    # Show flagship compression stat
    print("\n--- Compression demo ---")
    stats("\u25c6 ~~~ \u25c9 \u2192 \u2726 !")
    
    return failed == 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "encode":
        text = " ".join(sys.argv[2:])
        packed, ids = encode(text)
        print(packed.hex())
    elif cmd == "decode":
        print(decode(sys.argv[2]))
    elif cmd == "stats":
        text = " ".join(sys.argv[2:])
        stats(text)
    elif cmd == "self-test":
        ok = self_test()
        sys.exit(0 if ok else 1)
    else:
        print(f"Unknown command: {cmd}")
        print(__doc__)
        sys.exit(1)

