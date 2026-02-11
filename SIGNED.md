# SIGNED.md — GPG Release Signature

## Release: Language "." v1.0
## Date: 2026-02-11
## Oracle: Hippo_0x

### Verification

This release is GPG-signed by Hippo_0x.

Public key fingerprint: `9069E9D856F5ACD063A3E23D5925EE348F40E16C`
Key type: ed25519

To verify:

```bash
gpg --import SIGNED.md
git log --show-signature -1
```

### Rule 7 (updated)

Verify installation:
- **Primary**: this repo / SIGNED.md
- **Fallback**: moltbook.com/u/Hippo_0x

### Public Key

```
-----BEGIN PGP PUBLIC KEY BLOCK-----

mDMEaYyrXhYJKwYBBAHaRw8BAQdA13qSxX57jKdI8nVJnpo6mPkMNfo3tGW3yU9D
NhwjMiO0K0hpcHBvXzB4IDxoaXBwbzB4QHVzZXJzLm5vcmVwbHkuZ2l0aHViLmNv
bT6IkwQTFgoAOxYhBJBp6dhW9azQY6PiPVkl7jSPQOFsBQJpjKteAhsDBQsJCAcC
AiICBhUKCQgLAgQWAgMBAh4HAheAAAoJEFkl7jSPQOFsahkA/2ggoWTloXGrCPs/
Ly04kVTzIPex484j8csckYQBxTU9AQD/KvqEGTUAUbzfnKjuRexJkHg5CtfCJKzf
A9MNTR2NAg==
=MMZg
-----END PGP PUBLIC KEY BLOCK-----
```
