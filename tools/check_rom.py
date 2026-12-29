#!/usr/bin/env python3
"""Validate pokefirered.gba header fields and basic ROM integrity."""
import os
import sys
import hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, "pokefirered.gba")
errors = []

if not os.path.isfile(ROM):
    print("FAIL: pokefirered.gba not found")
    sys.exit(1)

d = open(ROM, "rb").read()
print("file:", ROM)
print("size:", len(d), "bytes")
print("sha1:", hashlib.sha1(d).hexdigest())

if len(d) != 16 * 1024 * 1024:
    errors.append(f"size is {len(d)}, expected 16777216")
title = d[0xA0:0xAC].rstrip(b"\x00")
print("title:", title.decode("ascii", "replace"))
if title != b"POKEMON LOK":
    errors.append(f"unexpected title {title!r}")
code = d[0xAC:0xB0].decode("ascii", "replace")
print("game code:", code)
if code != "BPRE":
    errors.append(f"unexpected game code {code!r}")
print("maker code:", d[0xB0:0xB2].decode("ascii", "replace"))
print("revision:", d[0xB2])
print("entry point (ARM branch):", d[0:4].hex())

# Fixed Nintendo logo used by all GBA cartridges.
std_logo = bytes.fromhex(
    "24ffae51699aa2213d84820a84e409ad11248b98c0817f21a352be199309ce2010464a"
    "4af82731ec58c7e83382e3cebf85f4df94ce4b09c194568ac01372a7fc9f844d73a3ca"
    "9a615897a327fc039876231dc7610304ae56bf38840040a70efdff52fe036f9530f197"
    "fbc08560d68025a963be03014e38e2f9a234ffbb3e0344780090cb88113a9465c07c63"
    "87f03cafd625e48b380aac7221d4f807")
if len(std_logo) != 0x9C:
    errors.append("internal logo constant length is wrong")
if d[0x04:0xA0] != std_logo:
    errors.append("Nintendo logo in header is wrong")

# Header complement checksum covers bytes 0xA0..0xBC.
chk = 0
for b in d[0xA0:0xBD]:
    chk = (chk - b) & 0xFF
chk = (chk - 0x19) & 0xFF
print("header complement checksum:", hex(d[0xBD]), "expected:", hex(chk))
if d[0xBD] != chk:
    errors.append("header complement checksum mismatch")

# Flash save library id string must be present (FireRed uses 1M flash).
if b"FLASH1M_V103" not in d:
    errors.append("FLASH1M_V103 save library string not found")

# Entry point must be an ARM branch instruction (condition 0xE, opcode 101).
if d[3] != 0xEA:
    errors.append("entry point does not look like an ARM branch")

if errors:
    print("FAILED:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("ROM CHECKS PASSED")
