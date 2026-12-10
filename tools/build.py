#!/usr/bin/env python3
"""Build every published format from data/ir_keymaps.json + data/labels.json.

Usage (from the repo root): python3 tools/build.py
Everything under codes/ is generated: edit the data files, never the outputs.
"""
import base64, csv, io, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "codes")
HDR = "/usr/include/linux/input-event-codes.h"


def rev8(b):
    return int(f"{b:08b}"[::-1], 2)


def linux_names():
    names = {}
    if os.path.exists(HDR):
        for m in re.finditer(r"#define\s+(KEY_\w+)\s+(0x[0-9a-fA-F]+|\d+)\b", open(HDR).read()):
            names.setdefault(int(m.group(2), 0), m.group(1))
    return names


class Code:
    """One standard NEC (NEC1) code: 8-bit address + inverse, 8-bit command + inverse."""

    def __init__(self, addr, cmd):
        self.addr, self.cmd = addr, cmd
        self.bytes = [addr, addr ^ 0xFF, cmd, cmd ^ 0xFF]  # wire order, each byte LSB-first

    @property
    def msb32(self):  # the 32 wire bits read first-to-last; what phone apps, Tasmota and LIRC want
        return "".join(f"{rev8(b):02X}" for b in self.bytes)

    @property
    def winlirc(self):
        h = self.msb32
        return f"0x{h[:4]} 0x{h[4:]}"

    @property
    def esphome(self):  # ESPHome remote_transmitter.transmit_nec
        return f"address: 0x{self.bytes[1]:02X}{self.bytes[0]:02X}, command: 0x{self.bytes[3]:02X}{self.bytes[2]:02X}"

    def pulses(self):
        """One NEC frame as mark/space durations in microseconds, padded to the 108 ms frame period."""
        p = [9000, 4500]
        for b in self.bytes:
            for i in range(8):
                p += [560, 1690 if b >> i & 1 else 560]
        p.append(560)
        p.append(108000 - sum(p))
        return p

    def broadlink(self):
        """Broadlink IR packet (as python-broadlink's pulses_to_data builds it), base64 for Home Assistant."""
        out = bytearray([0x26, 0, 0, 0])
        for us in self.pulses():
            div, mod = divmod(int(us // 32.84), 256)
            if div:
                out += bytes([0, div])
            out.append(mod)
        n = len(out) - 4
        out[2], out[3] = n & 0xFF, n >> 8
        return base64.b64encode(bytes(out)).decode()

    def pronto(self):
        unit = 0x6D * 0.241246  # carrier word 0x006D = 38.0 kHz
        n = lambda us: round(us / unit)
        once = [n(9000), n(4500)]
        for b in self.bytes:
            for i in range(8):
                once += [n(560), n(1690) if b >> i & 1 else n(560)]
        once.append(n(560))
        once.append(n(108000) - sum(once))
        rep = [n(9000), n(2250), n(560)]
        rep.append(n(108000) - sum(rep))
        words = [0, 0x6D, len(once) // 2, len(rep) // 2] + once + rep
        return " ".join(f"{w:04X}" for w in words)


def load():
    keymaps = json.load(open(os.path.join(ROOT, "data", "ir_keymaps.json")))["keymaps"]
    labels = json.load(open(os.path.join(ROOT, "data", "labels.json")))
    names = linux_names()
    remotes = []
    for km in keymaps:
        if km["protocol"] != "NEC" or km["customercode"] not in labels:
            continue
        meta = labels[km["customercode"]]
        cc = int(km["customercode"], 16)
        addr, inv = cc >> 8, cc & 0xFF
        assert inv == addr ^ 0xFF, "extended NEC address: not handled"
        seen, keys = set(), []
        for k in km["keys"]:
            lk, cmd = int(k["linux_keycode"], 16), int(k["ir_command"], 16)
            if cmd in seen:  # firmware maps one IR command twice; the first entry wins
                continue
            seen.add(cmd)
            lab = meta["keys"].get(k["linux_keycode"], {})
            keys.append({
                "name": lab.get("name") or names.get(lk, f"KEY_{lk}"),
                "flipper": lab.get("flipper") or (lab.get("name") or names.get(lk, f"KEY_{lk}")).replace(" ", "_"),
                "function": lab.get("function", ""),
                "status": lab.get("status", "untested"),
                "linux": f"0x{lk:X}", "linux_name": names.get(lk, f"(vendor {lk})"),
                "code": Code(addr, cmd),
            })
        remotes.append({**meta, "customercode": km["customercode"], "node": km["node"],
                        "keymap_name": km["keymap_name"], "addr": addr, "keys": keys})
    return remotes


def live(r):
    """Keys worth publishing upstream: skip codes the projector accepts but ignores."""
    return [k for k in r["keys"] if k["status"] != "no visible action"]


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", newline="").write(text)


def build():
    remotes = load()
    for r in remotes:
        slug = r["slug"]
        # canonical table
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(["button", "function", "status", "nec_address", "nec_command", "hex32_msb",
                    "lirc_winlirc_nec1", "flipper_address", "flipper_command", "esphome", "linux_keycode", "pronto", "broadlink_b64"])
        for k in r["keys"]:
            c = k["code"]
            w.writerow([k["name"], k["function"], k["status"], f"0x{c.addr:02X}", f"0x{c.cmd:02X}", c.msb32,
                        c.winlirc, f"{c.addr:02X} 00 00 00", f"{c.cmd:02X} 00 00 00", c.esphome,
                        f"{k['linux']} {k['linux_name']}", c.pronto(), c.broadlink()])
        write(f"{slug}.csv", buf.getvalue())

        # Flipper Zero
        lines = ["Filetype: IR signals file", "Version: 1", "# ",
                 f"# WiMiUS Projector G2: {r['title']}", f"# Extracted from the projector firmware ({r['node']}, NEC address 0x{r['addr']:02X}) and tested", "#"]
        for k in live(r):
            lines += ["# ", f"name: {k['flipper']}", "type: parsed", "protocol: NEC",
                      f"address: {k['code'].addr:02X} 00 00 00", f"command: {k['code'].cmd:02X} 00 00 00"]
        write(f"flipper/{r['flipper_file']}", "\n".join(lines) + "\n")

        # probonopd/irdb
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(["functionname", "protocol", "device", "subdevice", "function"])
        for k in sorted(live(r), key=lambda k: k["code"].cmd):
            w.writerow([k["name"].upper(), "NEC1", r["addr"], -1, k["code"].cmd])
        write(f"irdb/{r['addr']},-1.csv", buf.getvalue())

        # LIRC
        lines = [f"# WiMiUS G2 projector: {r['title']}", "# Generated from the projector firmware, see README.md", "",
                 "begin remote", f"  name  {r['lirc_name']}", "  bits           16",
                 "  flags SPACE_ENC|CONST_LENGTH", "  eps            30", "  aeps          100", "",
                 "  header       9000  4500", "  one           560  1690", "  zero          560   560",
                 "  ptrail        560", "  repeat       9000  2250", "  pre_data_bits   16",
                 f"  pre_data       0x{r['keys'][0]['code'].msb32[:4]}", "  gap          108000",
                 "  toggle_bit_mask 0x0", "  frequency    38000", "", "      begin codes"]
        for k in r["keys"]:
            lines.append(f"          {k['name'].upper().replace(' ', '_'):<20}0x{k['code'].msb32[4:]}")
        lines += ["      end codes", "", "end remote"]
        write(f"lirc/{r['lirc_name']}.lircd.conf", "\n".join(lines) + "\n")

        # irplus
        write(f"irplus/{r['irplus_file']}", irplus(r))
    data = [{
        "remote": r["title"], "slug": r["slug"], "nec_address": f"0x{r['addr']:02X}", "customercode": r["customercode"],
        "keys": [{"button": k["name"], "function": k["function"], "status": k["status"],
                  "nec_address": f"0x{k['code'].addr:02X}", "nec_command": f"0x{k['code'].cmd:02X}",
                  "hex32_msb": k["code"].msb32, "winlirc_nec1": k["code"].winlirc,
                  "flipper": f"address: {k['code'].addr:02X} 00 00 00 / command: {k['code'].cmd:02X} 00 00 00",
                  "esphome": k["code"].esphome, "pronto": k["code"].pronto(), "broadlink_b64": k["code"].broadlink(),
                  "linux_keycode": f"{k['linux']} {k['linux_name']}"} for k in r["keys"]]}
        for r in remotes]
    write("all-codes.json", json.dumps(data, indent=1) + "\n")
    render(data)
    return remotes


def table_md(remote, only_live=True):
    rows = ["| Button | What it does | NEC | 32-bit hex (phone apps) | Status |", "|---|---|---|---|---|"]
    for k in remote["keys"]:
        if only_live and k["status"] == "no visible action":
            continue
        rows.append(f"| {k['button']} | {k['function']} | {k['nec_address']} / {k['nec_command']} | "
                    f"`{k['hex32_msb']}` | {k['status']} |")
    return "\n".join(rows)


def splice(path, marker, body):
    text = open(path).read()
    a, b = f"<!-- {marker} START -->", f"<!-- {marker} END -->"
    pre, rest = text.split(a)
    post = rest.split(b)[1]
    open(path, "w").write(f"{pre}{a}\n{body}\n{b}{post}")


def render(data):
    readme = os.path.join(ROOT, "README.md")
    if os.path.exists(readme):
        splice(readme, "STOCK", table_md(data[0]))
        splice(readme, "MTK", table_md(data[1]))
    tpl = os.path.join(ROOT, "tools", "page.html")
    if os.path.exists(tpl):
        html = open(tpl).read().replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
        rows = []
        for r in data:
            for k in r["keys"]:
                rows.append(f'<tr class="{"dead" if k["status"] == "no visible action" else ""}" data-remote="{r["slug"]}">'
                            f'<td>{k["button"]}</td><td>{k["function"]}</td><td><code>{k["nec_address"]} / {k["nec_command"]}</code></td>'
                            f'<td><code>{k["hex32_msb"]}</code></td><td>{k["status"]}</td></tr>')
        html = html.replace("<!--ROWS-->", "\n".join(rows))
        open(os.path.join(ROOT, "index.html"), "w").write(html)


def irplus(r):
    by = {k["name"]: k for k in r["keys"]}
    cols = r.get("irplus_columns", 12)
    style = r.get("irplus_style", {})
    out = ['<?xml version="1.0" encoding="utf-8"?>', "<irplus>",
           f'  <device manufacturer="WiMiUS" model="{xml(r["irplus_model"])}" columns="{cols}" format="WINLIRC_NEC1" bits="16" pre-bits="16">']
    used = set()

    def button(k, span):
        st = style.get(k["name"], {})
        attrs = f'label="{st.get("label", xml(k["name"]))}" alt="{xml(k["name"])}" span="{span}"'
        attrs += f' labelSize="{st.get("size", "16.0")}"'
        attrs += f' labelColor="{st.get("fg", "FFFFFFFF")}" backgroundColor="{st.get("bg", "FF2B2F36")}"'
        return f'    <button {attrs}>{k["code"].winlirc}</button>'

    for row in r.get("layout", []):
        out.append(f"    <!-- {' | '.join(c[0] for c in row)} -->")
        for name, span in row:
            used.add(name)
            out.append(button(by[name], span))
    rest = [k for k in live(r) if k["name"] not in used]
    if rest:
        out.append("    <!-- not on the physical remote -->")
    for k in rest:
        out.append(button(k, max(cols // 3, 1)))
    out += ["  </device>", "</irplus>"]
    return "\n".join(out) + "\n"


def xml(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


if __name__ == "__main__":
    for r in build():
        print(f"{r['title']}: {len(r['keys'])} keys, {len(live(r))} published upstream")
