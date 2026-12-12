#!/usr/bin/env python3
"""Encrypt the spec (DB profile/me) for the phone app: job-radar/pwa/data/profile.enc

usage: JR_SPEC_KEY=<base64url 32-byte key> python3 job-radar/tools/encrypt_profile.py profile.json [STATUS_DIR]
  STATUS_DIR (optional): DB status docs (ArtifactData list out_dir .../status) -> sent as "_status" so the phone
  gets the saved posts too (it only adds ones it lacks).
  profile.json: the profile/me document (JSON object). The key is never written anywhere by this script.
  Output: {"v":1,"alg":"AES-256-GCM","iv":<b64url 12 bytes>,"ct":<b64url ciphertext+tag>,"at":<ms>}
  (WebCrypto AES-GCM compatible; the PWA decrypts it with the key saved from the #k= link)
"""
import base64, json, os, sys, time
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

OUT = Path(__file__).resolve().parent.parent / "pwa" / "data" / "profile.enc"
b64u = lambda b: base64.urlsafe_b64encode(b).decode().rstrip("=")


def main():
    k = os.environ.get("JR_SPEC_KEY", "")
    key = base64.urlsafe_b64decode(k + "=" * (-len(k) % 4))
    if len(key) != 32:
        sys.exit("JR_SPEC_KEY must be a base64url 32-byte key")
    prof = json.loads(Path(sys.argv[1]).read_text("utf-8"))
    prof = prof.get("data", prof) if isinstance(prof, dict) and "data" in prof and isinstance(prof["data"], dict) else prof
    if len(sys.argv) > 2:
        st = {}
        for f in sorted(Path(sys.argv[2]).glob("*.json")):
            d = json.loads(f.read_text("utf-8"))
            d = d.get("data", d) if isinstance(d.get("data"), dict) else d
            if d.get("status"):
                st[f.stem] = {"status": d["status"], "updated": d.get("updated", "")}
        prof = {**prof, "_status": st}
    if os.environ.get("JR_RESTORE"):  # one-time forced restore of saved posts on the phone (ignores local removals)
        prof = {**prof, "_restore": os.environ["JR_RESTORE"]}
    at = int(prof.get("updated_at") or time.time() * 1000)
    iv = os.urandom(12)
    ct = AESGCM(key).encrypt(iv, json.dumps(prof, ensure_ascii=False).encode("utf-8"), None)
    OUT.write_text(json.dumps({"v": 1, "alg": "AES-256-GCM", "iv": b64u(iv), "ct": b64u(ct), "at": at}), "utf-8")
    print("wrote", OUT, "at", at, "bytes", len(ct))


if __name__ == "__main__":
    main()
