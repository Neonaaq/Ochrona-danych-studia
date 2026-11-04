#!/usr/bin/python3
import os

print("Content-Type: text/plain; charset=utf-8")
print()

try:
    uid = os.geteuid()
    gid = os.getegid()
    print(f"UID: {uid}")
    print(f"GID: {gid}")
except Exception as e:
    print(f"Błąd pobierania UID/GID: {e}")

try:
    with open("/lab-data/ogolny.txt", "r", encoding="utf-8") as f:
        print(f.read())
except Exception as e:
    print(f"Odmowa/Błąd z odczytaniem pliku ogolny.txt: {e}")

try:
    with open("/lab-data/poufny.txt", "r", encoding="utf-8") as f:
        print(f.read())
except Exception as e:
    print(f"Odmowa/Błąd z odczytaniem pliku poufny.txt: {e}")