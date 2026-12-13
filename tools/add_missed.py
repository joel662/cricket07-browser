import json, pefile, sys

pe = pefile.PE(sys.argv[1])
with open(sys.argv[2]) as f:
    data = json.load(f)

known = set(fn["entry"] for fn in data["functions"])
base = pe.OPTIONAL_HEADER.ImageBase

for s in pe.sections:
    name = s.Name.rstrip(b"\x00").decode()
    if name == ".text":
        text_va = base + s.VirtualAddress
        text_data = s.get_data()
        text_size = s.Misc_VirtualSize
        break

missed = []
for i in range(len(text_data) - 8):
    va = text_va + i
    if va in known:
        continue
    b = text_data[i:i+8]
    if b[0] == 0x6a and b[2] == 0x68 and b[7] == 0xe8:
        missed.append(va)
    elif b[0] == 0x55 and b[1] == 0x8b and b[2] == 0xec:
        if i == 0 or text_data[i-1] in (0xcc, 0xc3, 0x90):
            missed.append(va)

# Always include 0074c1b9
if 0x0074c1b9 not in missed:
    missed.append(0x0074c1b9)

print("Adding %d missed functions" % len(missed))

for addr in missed:
    data["functions"].append({
        "entry": addr,
        "name": "FUN_%08x" % addr,
        "cc": "unknown",
        "purge": 0,
        "ranges": [[addr, addr + 1]]
    })

out = sys.argv[3] if len(sys.argv) > 3 else sys.argv[2]
with open(out, "w") as f:
    json.dump(data, f)
print("Written to %s (%d total functions)" % (out, len(data["functions"])))
