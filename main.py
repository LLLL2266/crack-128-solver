#!/usr/bin/env python3
import os
import sys
import math

# Small primes for trial division up to 97
SMALL_PRIMES = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37,
    41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97
)
SMALL_PRIMES_SET = set(SMALL_PRIMES)

def is_prime(n):
    if n < 2:
        return False
    if n in SMALL_PRIMES_SET:
        return True
    for p in SMALL_PRIMES:
        if n % p == 0:
            return False
    if n < 98 * 98:
        return True

    # Deterministic Miller-Rabin bases based on n
    if n < 1373653:
        bases = (2, 3)
    elif n < 25326001:
        bases = (2, 3, 5)
    elif n < 2152302898747:
        bases = (2, 3, 5, 7, 11)
    elif n < 341550071728321:
        bases = (2, 3, 5, 7, 11, 13, 17)
    else:
        # Sinclair's deterministic 7 bases, exact for n < 2^64
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)

    d = n - 1
    s = 0
    while d & 1 == 0:
        d >>= 1
        s += 1

    for a in bases:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True

def pollard_brent(n):
    if n & 1 == 0:
        return 2
    if is_prime(n):
        return n

    # Perfect square check shortcut
    r = math.isqrt(n)
    if r * r == n:
        return r

    # Brent's rho with batch gcd (m = 128)
    for c_val in (1, 2, 3, 5, 7, 11, 13, 17):
        y = 2
        x = 2
        g = 1
        r_step = 1
        q = 1
        m = 128
        
        while g == 1:
            x = y
            for _ in range(r_step):
                y = (y * y + c_val) % n

            k = 0
            while k < r_step and g == 1:
                for _ in range(min(m, r_step - k)):
                    y = (y * y + c_val) % n
                    q = (q * abs(x - y)) % n
                g = math.gcd(q, n)
                k += m
            r_step <<= 1

        if g > 1 and g < n:
            return g
    return n

def factorize(n, factors_list):
    if n <= 1:
        return
    # Trial division by small primes
    for p in SMALL_PRIMES:
        if p * p > n:
            break
        while n % p == 0:
            factors_list.append(p)
            n //= p
    if n == 1:
        return
    if is_prime(n):
        factors_list.append(n)
        return

    # Pollard rho split
    d = pollard_brent(n)
    if d == n:
        factors_list.append(n)
    else:
        factorize(d, factors_list)
        factorize(n // d, factors_list)

def solve_one(n, cache):
    if n in cache:
        return cache[n]
    if n <= 1:
        res = ""
    else:
        facs = []
        factorize(n, facs)
        facs.sort()
        res = " ".join(str(x) for x in facs)
    cache[n] = res
    return res

def process_file(in_path, out_path, cache):
    try:
        with open(in_path, "rb") as f:
            raw = f.read()
    except Exception:
        return

    # Strip leading UTF-8 BOM if present
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]

    try:
        tokens = raw.split()
    except Exception:
        tokens = []

    if not tokens:
        try:
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            with open(out_path, "wb"):
                pass
        except Exception:
            pass
        return

    try:
        n_count = int(tokens[0])
    except Exception:
        n_count = 0

    out_lines = []
    idx = 1
    for _ in range(n_count):
        if idx >= len(tokens):
            break
        try:
            val = int(tokens[idx])
        except Exception:
            val = 0
        idx += 1
        
        if val < 2:
            out_lines.append(b"")
        else:
            out_lines.append(solve_one(val, cache).encode("ascii"))

    try:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "wb") as f:
            for line in out_lines:
                f.write(line + b"\n")
    except Exception:
        pass

def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    cache = {}

    try:
        with os.scandir(input_dir) as entries:
            for entry in entries:
                try:
                    if entry.is_file():
                        name = entry.name
                        if name.endswith(".in"):
                            stem = name[:-3]
                            in_path = entry.path
                            out_path = os.path.join(output_dir, stem + ".out")
                            process_file(in_path, out_path, cache)
                except Exception:
                    continue
    except Exception:
        return

if __name__ == "__main__":
    main()
