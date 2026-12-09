import hashlib
from concurrent.futures import ProcessPoolExecutor
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

KEY = bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4")
CHUNK_SIZE = 65536


def encrypt_ecb_chunk(chunk: bytes):
    cipher = Cipher(algorithms.AES(KEY), modes.ECB())
    encryptor = cipher.encryptor()
    return encryptor.update(chunk) + encryptor.finalize()


def main():
    with open("pliki-dla-studentow/dane.bin", "rb") as f:
        data = f.read()

    chunks = [data[i:i + CHUNK_SIZE] for i in range(0, len(data), CHUNK_SIZE)]
    with ProcessPoolExecutor(max_workers=4) as executor:
        encrypted_chunks = list(executor.map(encrypt_ecb_chunk, chunks))
    ct_parallel = b"".join(encrypted_chunks)

    ct_seq = encrypt_ecb_chunk(data)

    is_identical = (ct_parallel == ct_seq)
    sha256_short = hashlib.sha256(ct_parallel).hexdigest()[:16]

    blocks = [ct_parallel[i:i + 16] for i in range(0, len(ct_parallel), 16)]
    unique_blocks = len(set(blocks))

    print(f"Identyczne bajt po bajcie: {is_identical}")
    print(f"SHA-256 (16 znaków):      {sha256_short}")
    print(f"Liczba różnych bloków:    {unique_blocks} / {len(blocks)}")


if __name__ == "__main__":
    main()