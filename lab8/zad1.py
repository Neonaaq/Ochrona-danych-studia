import time

def mod_exp(base: int, exp: int, mod: int) -> int:
    if mod == 1:
        return 0
    result = 1
    base %= mod
    while exp > 0:
        if exp & 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp >>= 1
    return result

assert mod_exp(4, 13, 497) == 445
assert mod_exp(7, 0, 101) == 1
print("Testy z 1 i 445 pomyślne")

values = {}
with open("pliki-dla-studentow/male_rsa.txt", "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line or "=" not in line:
            continue
        key, val = line.split("=", 1)
        values[key.strip()] = val.strip()

n = int(values["n"])
e = int(values["e"])
ciphertexts = [int(x.strip()) for x in values["c"].split(",") if x.strip()]

t0 = time.perf_counter()
p = None
d_trial = 2
while d_trial * d_trial <= n:
    if n % d_trial == 0:
        p = d_trial
        break
    d_trial += 1 if d_trial == 2 else 2

elapsed = time.perf_counter() - t0
assert p is not None, "Nie znaleziono dzielnika"
q = n // p

phi = (p - 1) * (q - 1)
d = pow(e, -1, phi)
assert (e * d) % phi == 1

decrypted_bytes = bytearray()
for c in ciphertexts:
    m = mod_exp(c, d, n)
    byte_len = (m.bit_length() + 7) // 8 or 1
    decrypted_bytes.extend(m.to_bytes(byte_len, byteorder="big"))

plaintext = decrypted_bytes.decode("utf-8", errors="replace")

print(f"p = {p}")
print(f"q = {q}")
print(f"d = {d}")
print(f"Czas faktoryzacji: {elapsed:.6f} s")
print(f"Bajty (hex): {decrypted_bytes.hex()}")
print(f"Odszyfrowany tekst (surowy): {plaintext!r}")
print(f"Odszyfrowany tekst (bez końcowych spacji): {plaintext.rstrip(' ')}")