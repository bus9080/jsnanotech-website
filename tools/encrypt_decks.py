#!/usr/bin/env python3
"""Encrypt the deck PDFs for the "Get the deck" form on the Investors page.

The site repo is public, so PDFs are never committed in plain form. Each PDF is
stored as decks/<deck>-<lang>.bin (AES-256-GCM: 12-byte IV followed by ciphertext).

Two keys (kept OUT of this repo, in a private JSON file):
  public  customer decks; the page unlocks them right after the form.
  gated   investor and company decks; the key only travels inside the download
          link that is emailed to the address the visitor typed (deck/ page).

Usage:  python3 tools/encrypt_decks.py /path/to/JSNano_pitch_decks /path/to/deck_keys.json
Re-run after any deck is updated, then commit decks/.
"""
import os, sys, json, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# deck id -> (key name, path pattern under the pitch-deck folder; {L} = EN/KO/ZH/JA)
DECKS = {
    "company": ("gated", "company/JSNano_Company_Pitch_Deck_{L}.pdf"),
    "pet-ir": ("gated", "IR_PET/JSNano_IR_Masterbatch_{L}.pdf"),
    "qd-ir": ("gated", "IR_QD/JSNano_IR_QD_{L}.pdf"),
    "nem-ir": ("gated", "IR_NEM/JSNano_IR_NEM_{L}.pdf"),
    "pet-product": ("public", "Bottle/JSNano_SiOxPS_PET_Bottle_Pitch_Deck_{L}.pdf"),
    "qd-product": ("public", "QD/JSNano_QuantumDot_Pitch_Deck_{L}.pdf"),
}


def main(src, keyfile):
    keys = {k: base64.b64decode(v) for k, v in json.load(open(keyfile)).items()}
    out = os.path.join(ROOT, "decks")
    os.makedirs(out, exist_ok=True)
    for deck, (kname, pat) in DECKS.items():
        have = []
        for L in ("EN", "KO", "ZH", "JA"):
            p = os.path.join(src, pat.format(L=L))
            if not os.path.exists(p):
                continue
            iv = os.urandom(12)
            ct = AESGCM(keys[kname]).encrypt(iv, open(p, "rb").read(), None)
            open(os.path.join(out, f"{deck}-{L.lower()}.bin"), "wb").write(iv + ct)
            have.append(L.lower())
        print(deck, kname, have)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
