import os

_SAMPLE = 16384
_DIGITS = [str(i).encode() for i in range(1000)]


def _encode_manual(data):
    # Tight byte loop; wins when runs are short but doubles are common.
    if not data:
        return b""
    out = bytearray()
    append = out.append
    digits = _DIGITS
    prev = data[0]
    count = 1
    for byte in data[1:]:
        if byte == prev:
            count += 1
        else:
            append(prev)
            if count < 10:
                append(48 + count)
            elif count < 1000:
                out += digits[count]
            else:
                out += str(count).encode()
            prev = byte
            count = 1
    append(prev)
    if count < 10:
        append(48 + count)
    elif count < 1000:
        out += digits[count]
    else:
        out += str(count).encode()
    return bytes(out)


def _boundary_mask(data):
    # SWAR: byte i of the result is data[i] ^ data[i+1], so a zero byte
    # marks a position where a run continues. All C-speed big-int ops.
    n = len(data)
    x = int.from_bytes(data, "little")
    return ((x ^ (x >> 8)) & ((1 << (8 * (n - 1))) - 1)).to_bytes(n - 1, "little")


def _encode_groupby(data):
    # Only for very long average runs, where per-run Python beats per-byte.
    from itertools import groupby

    table = [None] * (256 * 32)
    for k in range(97, 123):
        base = k << 5
        for c in range(32):
            table[base + c] = bytes((k,)) + str(c).encode()
    return b"".join(
        [
            table[(k << 5) + c]
            if (c := len(list(g))) < 32
            else bytes((k,)) + str(c).encode()
            for k, g in groupby(data)
        ]
    )


def _encode_short_runs(data, mask):
    # Most runs have length 1 here, so start from the C-speed interleaving
    # a1b1c1... and only rewrite the stretches covered by longer runs.
    n = len(data)
    interleaved = bytearray(2 * n)
    interleaved[0::2] = data
    interleaved[1::2] = b"1" * n
    out = bytearray()
    pos = 0
    i = mask.find(0)
    while i != -1:
        start = i
        end = i + 2
        while end < n and mask[end - 1] == 0:
            end += 1
        out += interleaved[2 * pos:2 * start]
        out.append(data[start])
        length = end - start
        if length < 10:
            out.append(48 + length)
        elif length < 1000:
            out += _DIGITS[length]
        else:
            out += str(length).encode()
        pos = end
        i = mask.find(0, end - 1) if end < n else -1
    out += interleaved[2 * pos:]
    return bytes(out)


def encode(data):
    n = len(data)
    if n == 0:
        return b""
    if n < 4096:
        return _encode_manual(data)
    # Estimate the density of doubled letters from a sample: it decides
    # which of the three strategies is fastest for this input shape.
    sample_mask = _boundary_mask(data[:_SAMPLE])
    doubles = sample_mask.count(0)
    if doubles * 7 < len(sample_mask):
        mask = _boundary_mask(data)
        if mask.count(0) * 4 > n - 1:
            return _encode_manual(data)
        return _encode_short_runs(data, mask)
    if doubles * 12 > len(sample_mask) * 11:
        return _encode_groupby(data)
    return _encode_manual(data)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(entry for entry in os.listdir(input_dir) if entry.endswith(".in"))
    with open(os.path.join(input_dir, name), "rb") as handle:
        data = handle.read()
    if data.endswith(b"\n"):
        data = data[:-1]
        if data.endswith(b"\r"):
            data = data[:-1]
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, name[:-3] + ".out"), "wb") as handle:
        handle.write(encode(data) + b"\n")


if __name__ == "__main__":
    main()
