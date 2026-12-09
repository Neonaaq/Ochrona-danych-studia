import os
import time
import hashlib
import statistics
from concurrent.futures import ProcessPoolExecutor
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

KEY = bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4")
NONCE = bytes.fromhex("f0f1f2f3f4f5f6f7")


def make_iv(block_num: int) -> bytes:
    return NONCE + block_num.to_bytes(8, byteorder="big")


def encrypt_ctr_chunk(args: tuple[bytes, int]) -> bytes:
    chunk, start_block = args
    cipher = Cipher(algorithms.AES(KEY), modes.CTR(make_iv(start_block)))
    encryptor = cipher.encryptor()
    return encryptor.update(chunk) + encryptor.finalize()


def warmup_task(x: int) -> int:
    return x


def parallel_ctr(data: bytes, chunk_size: int, workers: int) -> tuple[bytes, float, float]:
    t_total_start = time.perf_counter()

    executor = ProcessPoolExecutor(max_workers=workers)
    list(executor.map(warmup_task, range(workers * 2)))

    t_proc_start = time.perf_counter()
    tasks = [
        (data[i:i + chunk_size], i // 16)
        for i in range(0, len(data), chunk_size)
    ]
    results = list(executor.map(encrypt_ctr_chunk, tasks))
    ct = b"".join(results)
    t_proc = time.perf_counter() - t_proc_start

    executor.shutdown(wait=True)
    t_total = time.perf_counter() - t_total_start

    return ct, t_proc, t_total


def main():
    with open("pliki-dla-studentow/dane.bin", "rb") as f:
        data_1m = f.read()

    ct_1m_par, _, _ = parallel_ctr(data_1m, 65536, 4)
    ct_1m_seq = encrypt_ctr_chunk((data_1m, 0))

    blocks = [ct_1m_par[i:i + 16] for i in range(0, len(ct_1m_par), 16)]
    print(f"Identyczne bajt po bajcie: {ct_1m_par == ct_1m_seq}")
    print(f"SHA-256 (16 znaków):      {hashlib.sha256(ct_1m_par).hexdigest()[:16]}")
    print(f"Liczba różnych bloków:    {len(set(blocks))} / {len(blocks)}")

    SIZE_MIB = 8
    data_8m = os.urandom(SIZE_MIB * 1024 * 1024)
    BENCH_CHUNK = 524288

    print(f"\n=== (Benchmark {SIZE_MIB} MiB, rdzenie CPU: {os.cpu_count()}, porcja: {BENCH_CHUNK} B) ===")

    seq_times = []
    ct_ref = None
    for _ in range(3):
        t0 = time.perf_counter()
        ct_ref = encrypt_ctr_chunk((data_8m, 0))
        seq_times.append(time.perf_counter() - t0)
    med_seq = statistics.median(seq_times)
    print(f"Sekwencyjnie     | Czas: {med_seq * 1000:6.2f} ms | Przepustowość: {SIZE_MIB / med_seq:7.1f} MiB/s")

    for w in [1, 4]:
        proc_times, total_times = [], []
        for _ in range(3):
            ct_par, t_p, t_t = parallel_ctr(data_8m, BENCH_CHUNK, w)
            assert ct_par == ct_ref, "Błąd zgodności kryptogramu"
            proc_times.append(t_p)
            total_times.append(t_t)

        med_p = statistics.median(proc_times)
        med_t = statistics.median(total_times)
        print(
            f"Pula {w} prac. (rozgrzana) | Czas: {med_p * 1000:6.2f} ms | Przepustowość: {SIZE_MIB / med_p:7.1f} MiB/s")
        print(
            f"Pula {w} prac. (całość)    | Czas: {med_t * 1000:6.2f} ms | Przepustowość: {SIZE_MIB / med_t:7.1f} MiB/s")


if __name__ == "__main__":
    main()