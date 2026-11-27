import os
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

OAEP_PADDING = padding.OAEP(
    mgf=padding.MGF1(hashes.SHA256()),
    algorithm=hashes.SHA256(),
    label=None,
)

def parse_length(blob: bytes):
    if len(blob) < 2:
        raise ValueError("Plik za krótki")
    return int.from_bytes(blob[:2], byteorder="big")

def decrypt_hybrid(blob: bytes, priv_key):
    L = parse_length(blob)
    expected_mod_bytes = priv_key.key_size // 8
    if L != expected_mod_bytes:
        raise ValueError(f"Nieprawidłowa długość L={L}, oczekiwano {expected_mod_bytes}.")
    min_len = 2 + L + 12 + 16
    if len(blob) < min_len:
        raise ValueError(f"Plik ucięty: długość {len(blob)} < wymagane {min_len}.")

    enc_key = blob[2 : 2 + L]
    nonce = blob[2 + L : 2 + L + 12]
    ct_and_tag = blob[2 + L + 12 :]

    aes_key = priv_key.decrypt(enc_key, OAEP_PADDING)
    return AESGCM(aes_key).decrypt(nonce, ct_and_tag, None)

def encrypt_hybrid(plaintext: bytes, recipient_pub_key):
    L = recipient_pub_key.key_size // 8
    aes_key = os.urandom(32)
    nonce = os.urandom(12)

    enc_key = recipient_pub_key.encrypt(aes_key, OAEP_PADDING)
    if len(enc_key) != L:
        raise RuntimeError("Nieoczekiwana długość zaszyfrowanego klucza.")

    ct_and_tag = AESGCM(aes_key).encrypt(nonce, plaintext, None)
    return L.to_bytes(2, byteorder="big") + enc_key + nonce + ct_and_tag

with open("pliki-dla-studentow/klucz_prywatny.pem", "rb") as f:
    priv_key = serialization.load_pem_private_key(f.read(), password=b"Lab8-cwiczenie")

with open("pliki-dla-studentow/paczka.bin", "rb") as f:
    paczka_blob = f.read()

L_paczka = parse_length(paczka_blob)
decrypted_paczka = decrypt_hybrid(paczka_blob, priv_key).decode("utf-8")
lines = decrypted_paczka.splitlines()
control_word = lines[0]

print(f"L dla paczka.bin: {L_paczka}")
print("Odszyfrowana zawartość paczka.bin:")
print(decrypted_paczka)

with open("pliki-dla-studentow/klucz_prowadzacego.pem", "rb") as f:
    lead_pub_key = serialization.load_pem_public_key(f.read())

my_login = "Neonaaq"
reply_plain = f"{control_word}\n{my_login}".encode("utf-8")
odpowiedz_blob = encrypt_hybrid(reply_plain, lead_pub_key)

with open("odpowiedz.bin", "wb") as f:
    f.write(odpowiedz_blob)

L_odpowiedz = parse_length(odpowiedz_blob)
print(f"\nZapisano odpowiedz.bin, L = {L_odpowiedz}")

tampered_blob = bytearray(paczka_blob)
tampered_blob[-1] ^= 0x01
try:
    decrypt_hybrid(bytes(tampered_blob), priv_key)
    print("BŁĄD (nie odrzucono)")
except (InvalidTag, ValueError) as exc:
    print(f"ODRZUCONO ({type(exc).__name__})")