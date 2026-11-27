import glob
import os
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

PSS_PADDING = padding.PSS(
    mgf=padding.MGF1(hashes.SHA256()),
    salt_length=32,
)

def verify_file(pub_key, data_path: str, sig_path: str):
    with open(data_path, "rb") as f:
        data = f.read()
    with open(sig_path, "rb") as f:
        sig = f.read()
    try:
        pub_key.verify(sig, data, PSS_PADDING, hashes.SHA256())
        return True
    except InvalidSignature:
        return False

with open("pliki-dla-studentow/klucz_podpisu.pem", "rb") as f:
    signer_pub = serialization.load_pem_public_key(f.read())

doc_paths = sorted(glob.glob("pliki-dla-studentow/dokumenty/*.txt"))
print("=== Weryfikacja dokumentów ===")
for doc_path in doc_paths:
    sig_path = doc_path + ".sig"
    status = "OK" if verify_file(signer_pub, doc_path, sig_path) else "BŁĄD"
    print(f"{os.path.basename(doc_path)}: {status}")

my_priv = rsa.generate_private_key(public_exponent=65537, key_size=3072)
my_pub = my_priv.public_key()

with open("moj_klucz_publiczny.pem", "wb") as f:
    f.write(
        my_pub.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )

login = "Neonaaq"
msg = f"Laboratorium 8: {login}".encode("utf-8")

with open("podpis.txt", "wb") as f:
    f.write(msg)

my_sig = my_priv.sign(msg, PSS_PADDING, hashes.SHA256())
with open("podpis.txt.sig", "wb") as f:
    f.write(my_sig)

print("\n=== Weryfikacja własnego podpisu ===")
print("Przed zmianą:", "OK" if verify_file(my_pub, "podpis.txt", "podpis.txt.sig") else "BŁĄD")

tampered = bytearray(msg)
tampered[-1] ^= 0x01
with open("podpis_kopia.txt", "wb") as f:
    f.write(bytes(tampered))

print("Po zmianie 1 bajta:", "OK" if verify_file(my_pub, "podpis_kopia.txt", "podpis.txt.sig") else "BŁĄD")