import time, statistics, json, platform
from cryptography.hazmat.backends.openssl import backend
from cryptography.hazmat.primitives.asymmetric import x25519, ec, rsa, ed25519, mlkem, mldsa, padding
from cryptography.hazmat.primitives import hashes

MSG = b"x" * 64

def rate(fn, secs=1.0, min_iter=5):
    # warm-up
    fn()
    n = 0
    t0 = time.perf_counter()
    while True:
        fn(); n += 1
        el = time.perf_counter() - t0
        if el >= secs and n >= min_iter:
            break
    return el / n * 1e6  # microseconds per op

def med(fn, secs=0.6, reps=7, min_iter=5):
    return statistics.median(rate(fn, secs, min_iter) for _ in range(reps))

res = {}

# --- key establishment ---
a = x25519.X25519PrivateKey.generate(); b = x25519.X25519PrivateKey.generate().public_key()
res["X25519"] = dict(keygen=med(x25519.X25519PrivateKey.generate), op1=med(lambda: a.exchange(b)), op2=None)

a = ec.generate_private_key(ec.SECP256R1()); b = ec.generate_private_key(ec.SECP256R1()).public_key()
res["ECDH P-256"] = dict(keygen=med(lambda: ec.generate_private_key(ec.SECP256R1())), op1=med(lambda: a.exchange(ec.ECDH(), b)), op2=None)

a = ec.generate_private_key(ec.SECP384R1()); b = ec.generate_private_key(ec.SECP384R1()).public_key()
res["ECDH P-384"] = dict(keygen=med(lambda: ec.generate_private_key(ec.SECP384R1())), op1=med(lambda: a.exchange(ec.ECDH(), b)), op2=None)

for name, cls in (("ML-KEM-768", mlkem.MLKEM768PrivateKey), ("ML-KEM-1024", mlkem.MLKEM1024PrivateKey)):
    sk = cls.generate(); pk = sk.public_key()
    out = pk.encapsulate()
    # find which element is the ciphertext
    c0, c1 = out
    ct = c0 if len(c0) > 64 else c1
    ss = sk.decapsulate(ct)
    assert ss in (c0, c1)
    res[name] = dict(keygen=med(cls.generate), op1=med(pk.encapsulate), op2=med(lambda: sk.decapsulate(ct)), ctlen=len(ct))

# --- signatures ---
def rsa_bench(bits):
    t0 = time.perf_counter(); keys = [rsa.generate_private_key(65537, bits) for _ in range(6 if bits <= 2048 else 3)]
    kg = (time.perf_counter() - t0) / len(keys) * 1e6
    sk = keys[0]; pk = sk.public_key()
    pad = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=32)
    sig = sk.sign(MSG, pad, hashes.SHA256())
    return dict(keygen=kg, op1=med(lambda: sk.sign(MSG, pad, hashes.SHA256())), op2=med(lambda: pk.verify(sig, MSG, pad, hashes.SHA256())), siglen=len(sig))
res["RSA-2048"] = rsa_bench(2048)
res["RSA-3072"] = rsa_bench(3072)

sk = ec.generate_private_key(ec.SECP256R1()); pk = sk.public_key(); sig = sk.sign(MSG, ec.ECDSA(hashes.SHA256()))
res["ECDSA P-256"] = dict(keygen=med(lambda: ec.generate_private_key(ec.SECP256R1())), op1=med(lambda: sk.sign(MSG, ec.ECDSA(hashes.SHA256()))), op2=med(lambda: pk.verify(sig, MSG, ec.ECDSA(hashes.SHA256()))), siglen=len(sig))

sk = ec.generate_private_key(ec.SECP384R1()); pk = sk.public_key(); sig = sk.sign(MSG, ec.ECDSA(hashes.SHA384()))
res["ECDSA P-384"] = dict(keygen=med(lambda: ec.generate_private_key(ec.SECP384R1())), op1=med(lambda: sk.sign(MSG, ec.ECDSA(hashes.SHA384()))), op2=med(lambda: pk.verify(sig, MSG, ec.ECDSA(hashes.SHA384()))), siglen=len(sig))

sk = ed25519.Ed25519PrivateKey.generate(); pk = sk.public_key(); sig = sk.sign(MSG)
res["Ed25519"] = dict(keygen=med(ed25519.Ed25519PrivateKey.generate), op1=med(lambda: sk.sign(MSG)), op2=med(lambda: pk.verify(sig, MSG)), siglen=len(sig))

for name, cls in (("ML-DSA-44", mldsa.MLDSA44PrivateKey), ("ML-DSA-65", mldsa.MLDSA65PrivateKey), ("ML-DSA-87", mldsa.MLDSA87PrivateKey)):
    sk = cls.generate(); pk = sk.public_key(); sig = sk.sign(MSG)
    res[name] = dict(keygen=med(cls.generate), op1=med(lambda: sk.sign(MSG)), op2=med(lambda: pk.verify(sig, MSG)), siglen=len(sig))

# python call overhead estimate
ov = med(lambda: None)
print("backend:", backend.openssl_version_text(), "| python", platform.python_version(), "| call overhead us:", round(ov, 3))
print(f"{'alg':14s} {'keygen us':>12s} {'op1 us':>10s} {'op2 us':>10s}  extra")
for k, v in res.items():
    extra = {kk: vv for kk, vv in v.items() if kk not in ("keygen", "op1", "op2")}
    f = lambda x: "-" if x is None else f"{x:10.1f}"
    print(f"{k:14s} {v['keygen']:12.1f} {f(v['op1'])} {f(v['op2'])}  {extra}")
json.dump(res, open("results.json", "w"), indent=1)
