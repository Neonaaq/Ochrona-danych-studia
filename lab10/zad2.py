import hashlib
from concurrent.futures import ProcessPoolExecutor
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding

KEY = bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4")
IV = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
CHUNK_SIZE = 65536


def decrypt_cbc_chunk(args: tuple[bytes, bytes]):
    chunk, iv = args
    cipher = Cipher(algorithms.AES(KEY), modes.CBC(iv))
    decryptor = cipher.decryptor()
    return decryptor.update(chunk) + decryptor.finalize()


def remove_pkcs7(data: bytes):
    unpadder = padding.PKCS7(128).unpadder()
    return unpadder.update(data) + unpadder.finalize()


def main():
    with open("pliki-dla-studentow/cbc.bin", "rb") as f:
        ciphertext = f.read()

    chunks = [ciphertext[i:i + CHUNK_SIZE] for i in range(0, len(ciphertext), CHUNK_SIZE)]
    tasks = []
    for i, chunk in enumerate(chunks):
        chunk_iv = IV if i == 0 else chunks[i - 1][-16:]
        tasks.append((chunk, chunk_iv))

    with ProcessPoolExecutor(max_workers=4) as executor:
        decrypted_chunks = list(executor.map(decrypt_cbc_chunk, tasks))

    pt_parallel_padded = b"".join(decrypted_chunks)
    pt_parallel = remove_pkcs7(pt_parallel_padded)

    pt_seq_padded = decrypt_cbc_chunk((ciphertext, IV))
    pt_seq = remove_pkcs7(pt_seq_padded)

    is_identical = (pt_parallel == pt_seq)
    sha256_short = hashlib.sha256(pt_parallel).hexdigest()[:16]
    text = pt_parallel.decode("utf-8")
    last_line = text.splitlines()[-1]

    print(f"Identyczne bajt po bajcie: {is_identical}")
    print(f"Długość tekstu (bajty):   {len(pt_parallel)}")
    print(f"SHA-256 (16 znaków):      {sha256_short}")
    print(f"Ostatni wiersz:           {last_line}")


if __name__ == "__main__":
    main()