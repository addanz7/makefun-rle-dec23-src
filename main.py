import os

# Precomputed one-character strings and small count strings, so the inner
# loop only does table lookups and list appends.
_CHR = [chr(i) for i in range(256)]
_NUM = [str(i) for i in range(100)]

# Chunk size is a multiple of 2 and 26, so purely alternating or repeating
# alphabets produce identical chunks that the cache below reuses.
_CHUNK = 7800


def _encode_chunk(data):
    parts = []
    append = parts.append
    prev = data[0]
    n = 1
    # The sentinel byte "{" (just past "z") flushes the final run.
    for c in data[1:] + b"{":
        if c == prev:
            n += 1
        else:
            append(_CHR[prev])
            append(_NUM[n] if n < 100 else str(n))
            prev = c
            n = 1
    return "".join(parts)


def encode(data):
    # Encode in chunks, memoizing repeated chunks; a run that crosses a
    # chunk boundary is merged back into a single count.
    cache = {}
    out = []
    last = None  # (letter, count) of the trailing run already emitted
    for i in range(0, len(data), _CHUNK):
        chunk = data[i:i + _CHUNK]
        hit = cache.get(chunk)
        if hit is None:
            first = chunk[0]
            first_len = len(chunk) - len(chunk.lstrip(bytes((first,))))
            tail = chunk[-1]
            tail_len = len(chunk) - len(chunk.rstrip(bytes((tail,))))
            hit = (_encode_chunk(chunk), first, first_len,
                   tail, tail_len, first_len == len(chunk))
            cache[chunk] = hit
        text, first, first_len, tail, tail_len, single = hit
        if last is not None and last[0] == first:
            prev_text = out[-1]
            out[-1] = prev_text[:len(prev_text) - 1 - len(str(last[1]))]
            merged = last[1] + first_len
            out.append(_CHR[first] + str(merged)
                       + text[1 + len(str(first_len)):])
            last = (tail, merged if single else tail_len)
        else:
            out.append(text)
            last = (tail, tail_len)
    return "".join(out)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read().rstrip(b"\r\n")
    answer = encode(data) if data else ""
    try:
        out = open("/output/" + name[:-2] + "out", "w")
    except FileNotFoundError:
        os.makedirs("/output", exist_ok=True)
        out = open("/output/" + name[:-2] + "out", "w")
    with out:
        out.write(answer + "\n")


if __name__ == "__main__":
    main()
