# Saf Python "sealed box" (libsodium crypto_box_seal) - GitHub gizli kasasi icin.
# Ek DLL gerektirmez (Windows uygulama denetimine takilmaz).
import hashlib
import os
import struct

P = 2 ** 255 - 19


def _x25519(k, u):
    k = bytearray(k)
    k[0] &= 248; k[31] &= 127; k[31] |= 64
    k = int.from_bytes(k, "little")
    x1 = int.from_bytes(u, "little") & ((1 << 255) - 1)
    x2, z2, x3, z3, swap = 1, 0, x1, 1, 0
    a24 = 121665
    for t in reversed(range(255)):
        kt = (k >> t) & 1
        swap ^= kt
        if swap:
            x2, x3, z2, z3 = x3, x2, z3, z2
        swap = kt
        A = (x2 + z2) % P; AA = A * A % P
        B = (x2 - z2) % P; BB = B * B % P
        E = (AA - BB) % P
        C = (x3 + z3) % P; D = (x3 - z3) % P
        DA = D * A % P; CB = C * B % P
        x3 = (DA + CB) ** 2 % P
        z3 = x1 * (DA - CB) ** 2 % P
        x2 = AA * BB % P
        z2 = E * (AA + a24 * E) % P
    if swap:
        x2, x3, z2, z3 = x3, x2, z3, z2
    return (x2 * pow(z2, P - 2, P) % P).to_bytes(32, "little")


def _rotl(v, c):
    return ((v << c) & 0xffffffff) | (v >> (32 - c))


def _salsa_core(x, rounds=20):
    x = list(x)
    def qr(a, b, c, d):
        x[b] ^= _rotl((x[a] + x[d]) & 0xffffffff, 7)
        x[c] ^= _rotl((x[b] + x[a]) & 0xffffffff, 9)
        x[d] ^= _rotl((x[c] + x[b]) & 0xffffffff, 13)
        x[a] ^= _rotl((x[d] + x[c]) & 0xffffffff, 18)
    for _ in range(rounds // 2):
        qr(0, 4, 8, 12); qr(5, 9, 13, 1); qr(10, 14, 2, 6); qr(15, 3, 7, 11)
        qr(0, 1, 2, 3); qr(5, 6, 7, 4); qr(10, 11, 8, 9); qr(15, 12, 13, 14)
    return x


SIGMA = struct.unpack("<4I", b"expand 32-byte k")


def _state(key, inp16):
    k = struct.unpack("<8I", key)
    n = struct.unpack("<4I", inp16)
    return [SIGMA[0], k[0], k[1], k[2], k[3], SIGMA[1], n[0], n[1],
            n[2], n[3], SIGMA[2], k[4], k[5], k[6], k[7], SIGMA[3]]


def _hsalsa20(key, n16):
    x = _salsa_core(_state(key, n16))
    return struct.pack("<8I", x[0], x[5], x[10], x[15], x[6], x[7], x[8], x[9])


def _salsa20_stream(key, n8, length):
    out = bytearray()
    ctr = 0
    while len(out) < length:
        s = _state(key, n8 + struct.pack("<Q", ctr))
        x = _salsa_core(s)
        out += struct.pack("<16I", *[(a + b) & 0xffffffff for a, b in zip(x, s)])
        ctr += 1
    return bytes(out[:length])


def _poly1305(key, msg):
    r = int.from_bytes(key[:16], "little") & 0x0ffffffc0ffffffc0ffffffc0fffffff
    s = int.from_bytes(key[16:], "little")
    p = (1 << 130) - 5
    acc = 0
    for i in range(0, len(msg), 16):
        n = int.from_bytes(msg[i:i + 16] + b"\x01", "little")
        acc = (acc + n) * r % p
    return ((acc + s) & ((1 << 128) - 1)).to_bytes(16, "little")


def muhurle(acik_anahtar, mesaj):
    """libsodium crypto_box_seal ile ayni cikti bicimi."""
    gizli = os.urandom(32)
    ekacik = _x25519(gizli, (9).to_bytes(32, "little"))
    ortak = _x25519(gizli, acik_anahtar)
    k = _hsalsa20(ortak, b"\x00" * 16)
    nonce = hashlib.blake2b(ekacik + acik_anahtar, digest_size=24).digest()
    subkey = _hsalsa20(k, nonce[:16])
    akis = _salsa20_stream(subkey, nonce[16:], 32 + len(mesaj))
    sifreli = bytes(a ^ b for a, b in zip(mesaj, akis[32:]))
    etiket = _poly1305(akis[:32], sifreli)
    return ekacik + etiket + sifreli
