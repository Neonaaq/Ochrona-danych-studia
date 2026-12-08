## Zad 1 - polecenia
1.
`docker compose run --rm narzedzia ecparam -genkey -name prime256v1 -out ca-temp.key`   

`docker compose run --rm narzedzia ec -in ca-temp.key -aes256 -out ca.key`  

`docker compose run --rm narzedzia req -x509 -new -key ca.key -days 30 -sha256 -subj "/CN=Lab9 CA Neonaaq" -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" -out ca.crt`   

2.
`docker compose run --rm narzedzia genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out serwer.key`

`docker compose run --rm narzedzia req -new -key serwer.key -subj "/CN=localhost" -out serwer.csr`

3.
`docker compose run --rm narzedzia x509 -req -in serwer.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out serwer.crt -days 30 -sha256 -extfile serwer.ext`

4.
`docker compose run --rm narzedzia verify -CAfile ca.crt -purpose sslserver serwer.crt`

`docker compose run --rm narzedzia x509 -in serwer.crt -noout -text`
wynik tego polecenia:
```
Container pliki-dla-studentow-narzedzia-run-ec891b95dc57 Creating
Container pliki-dla-studentow-narzedzia-run-ec891b95dc57 Created
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number:
            4d:1b:62:5b:2f:34:06:19:ce:b9:67:9f:ee:73:8b:c2:38:0f:73:62
        Signature Algorithm: ecdsa-with-SHA256
        Issuer: CN=Lab9 CA Neonaaq
        Validity
            Not Before: Dec  8 18:05:02 2026 GMT
            Not After : Jan  7 18:05:02 2027 GMT
        Subject: CN=localhost
        Subject Public Key Info:
            Public Key Algorithm: rsaEncryption
                Public-Key: (2048 bit)
                Modulus:
                    00:a8:41:af:c7:89:50:30:47:93:f2:ca:ba:b3:37:
                    dd:e2:cc:81:6a:88:1d:82:58:14:fd:f6:07:cc:6b:
                    eb:ea:7e:13:29:36:c8:dd:0f:56:b2:f8:17:2c:c1:
                    09:0a:0f:0c:08:3a:6c:9d:9a:be:ad:3f:22:5a:ad:
                    ee:e2:fd:23:e0:63:fd:a5:95:59:2b:5c:b5:5b:5b:
                    b0:ed:56:38:f2:2a:9c:7f:25:fe:ec:d2:11:67:c3:
                    56:97:43:8e:62:d0:9e:3e:e0:92:2d:9a:4c:72:4d:
                    c2:ec:6f:59:f0:c7:89:45:05:ab:40:83:4a:24:56:
                    12:51:f1:f7:a8:94:04:e8:c3:d7:93:3b:c3:93:9a:
                    26:05:72:1c:43:c2:12:1c:15:c9:02:0b:82:b8:78:
                    4a:79:a4:91:f7:fd:d8:60:eb:02:65:ae:31:19:a2:
                    27:51:d7:3e:ce:79:b6:98:a0:ea:10:ca:72:bd:8b:
                    e5:82:00:00:30:1a:22:d2:c2:30:6f:e3:70:36:c4:
                    bb:07:2f:ba:08:c8:1f:b7:cc:80:34:a3:f5:c3:3c:
                    1e:0c:61:9a:61:83:b1:d0:fa:fd:bd:23:9a:4c:b4:
                    7b:58:7e:56:93:4b:e6:07:f8:33:55:4f:30:76:13:
                    3b:f5:f2:4f:8d:8e:53:a7:c9:03:db:51:3e:e2:98:
                    60:2d
                Exponent: 65537 (0x10001)
        X509v3 extensions:
            X509v3 Subject Alternative Name:
                DNS:localhost
            X509v3 Extended Key Usage:
                TLS Web Server Authentication
            X509v3 Key Usage: critical
                Digital Signature
            X509v3 Basic Constraints: critical
                CA:FALSE
            X509v3 Subject Key Identifier:
                4A:C4:16:17:E3:73:C2:64:22:F9:D3:E9:62:43:C5:7B:0F:A3:39:47
            X509v3 Authority Key Identifier:
                5D:B3:51:11:23:61:E3:6F:7A:D0:52:61:F6:C9:86:03:8A:F1:A4:8A
    Signature Algorithm: ecdsa-with-SHA256
    Signature Value:
        30:45:02:21:00:8e:1e:99:51:aa:26:db:ce:05:8a:59:5d:fd:
        95:0c:ac:55:de:1f:15:cd:ee:08:8e:24:87:1b:d5:13:00:46:
        f7:02:20:1f:b5:f2:84:43:52:a2:45:eb:cb:4d:c3:bf:2b:3d:
        ef:fd:c1:38:d7:48:96:98:32:da:36:d3:3f:f6:e8:9f:1d
```

## Zad 3
1. `web-1  | ::1 [08/Dec/2026:23:39:44 +0000] "GET / HTTP/1.1" 200 TLSv1.3 klient="student-Neonaaq" weryfikacja=SUCCESS`
2. `web-1  | [Tue Dec 08 23:39:49.846628 2026] [ssl:info] [pid 10:tid 27] [client ::1:34636] AH02276: Certificate Verification: Error (20): unable to get local issuer certificate [subject: CN=klient-obcy / issuer: CN=Obce CA (fikcyjne) / serial: 73DE64320ABDCEA8E25AC55B22D42E1E51399E6B / notbefore: Nov  2 17:55:34 2026 GMT / notafter: Oct 30 17:55:34 2036 GMT]`
3. `web-1  | [Tue Dec 08 23:39:36.564338 2026] [ssl:info] [pid 10:tid 20] [client ::1:33848] AH02008: SSL library error 1 in handshake (server localhost:9443)
web-1  | [Tue Dec 08 23:39:36.564375 2026] [ssl:info] [pid 10:tid 20] SSL Library Error: error:0A0000C7:SSL routines::peer did not return a certificate -- No CAs known to server for verification?`