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
        print("Text section: %08x - %08x (%d bytes)" % (text_va, text_va + text_size, text_size))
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

print("Known functions: %d" % len(known))
print("Potential missed functions: %d" % len(missed))
if 0x0074c1b9 in missed:
    print("0074c1b9 IS in the missed list")
else:
    print("0074c1b9 NOT auto-detected, adding manually")
    missed.append(0x0074c1b9)

for a in sorted(missed):
    print("  %08x" % a)
