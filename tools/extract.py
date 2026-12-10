#!/usr/bin/env python3
"""Extract MediaTek IR keymaps from an ir_customize_*.dtbo overlay into JSON.

Usage: python3 extract.py ir_customize_NEC_G2.dtbo > ../data/ir_keymaps.json

The overlay lives at /vendor/tvconfig/bsp/dtbo/ir/ on MediaTek TV SoCs (mt5896 etc.).
Each ir_keymapN node holds: protocol (1=NEC), keymap_name, customercode (16-bit NEC
address as sent: first byte high) and ir_key_table, a flat list of
(linux_keycode, ir_command) pairs.
"""
import json, struct, sys

PROTOCOLS = {1: "NEC", 2: "RC5", 3: "RC6", 0x10: "SHARP", 0x11: "SHARP_48bit"}


def fdt_nodes(blob):
    if blob[:4] != b"\xd0\x0d\xfe\xed":
        sys.exit("not a flattened device tree")
    _, _, off_struct, off_strings = struct.unpack(">4I", blob[:16])

    def string(off):
        end = blob.index(b"\0", off_strings + off)
        return blob[off_strings + off:end].decode()

    p, stack, nodes = off_struct, [], {}
    while True:
        tok = struct.unpack(">I", blob[p:p + 4])[0]
        p += 4
        if tok == 1:  # BEGIN_NODE
            end = blob.index(b"\0", p)
            stack.append(blob[p:end].decode())
            p = (end + 4) & ~3
        elif tok == 2:  # END_NODE
            stack.pop()
        elif tok == 3:  # PROP
            length, name_off = struct.unpack(">II", blob[p:p + 8])
            p += 8
            nodes.setdefault(stack[-1], {})[string(name_off)] = blob[p:p + length]
            p = (p + length + 3) & ~3
        elif tok == 9:  # END
            return nodes


def u32s(v):
    return list(struct.unpack(f">{len(v) // 4}I", v)) if len(v) >= 4 else []


def main(path):
    nodes = fdt_nodes(open(path, "rb").read())
    out = []
    for name in sorted(n for n in nodes if n.startswith("ir_keymap")):
        props = nodes[name]
        proto = u32s(props["protocol"])[0]
        cc = u32s(props.get("customercode", b""))
        table = u32s(props["ir_key_table"])
        out.append({
            "node": name,
            "keymap_name": props["keymap_name"].rstrip(b"\0").decode(),
            "protocol": PROTOCOLS.get(proto, proto),
            "customercode": f"0x{cc[0]:04X}" if cc else None,
            "keys": [{"linux_keycode": f"0x{table[i]:X}", "ir_command": f"0x{table[i + 1]:02X}"}
                     for i in range(0, len(table), 2)],
        })
    json.dump({"source": path.rsplit("/", 1)[-1], "keymaps": out}, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main(sys.argv[1])
