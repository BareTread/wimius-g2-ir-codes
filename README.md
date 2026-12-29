# WiMiUS G2 projector: IR remote codes

The complete, tested infrared codes for the **WiMiUS G2** projector (MediaTek MT5896, Google TV 14), in every common format. Use a phone's IR blaster, Flipper Zero, Home Assistant / ESPHome, Tasmota, Broadlink (Pronto), LIRC or irplus to drive the projector when the remote is lost, flat or out of reach.

<img src="images/remote.jpg" align="right" width="200" alt="The WiMiUS G2 remote: Power, Focus, YouTube, Netflix, Prime Video, volume rocker, mic, Settings, D-pad, Back, Home, Live TV">

**Interactive remote:** https://baretread.github.io/wimius-g2-ir-codes/

| | |
|---|---|
| Protocol | NEC (NEC1), 38 kHz |
| Address | `0x08` (customer code `0x08F7`) |
| Power | `10EF50AF` (NEC 0x08 / 0x0A) |
| Wakes from standby | Power, Netflix |

## Stock remote (address 0x08)

Every code below was sent from a phone and confirmed on the projector's IR receiver. Every button on the stock remote was also captured from the remote itself and matches. "Not on the physical remote" keys are in the firmware table and work, even though the remote has no button for them.

<!-- STOCK START -->
| Button | What it does | NEC | 32-bit hex (phone apps) | Status |
|---|---|---|---|---|
| Power | Power on/off (also wakes from standby) | 0x08 / 0x0A | `10EF50AF` | verified |
| Home | Home screen | 0x08 / 0x0C | `10EF30CF` | verified |
| Up |  | 0x08 / 0x00 | `10EF00FF` | verified |
| Down |  | 0x08 / 0x01 | `10EF807F` | verified |
| Left |  | 0x08 / 0x03 | `10EFC03F` | verified |
| Right |  | 0x08 / 0x02 | `10EF40BF` | verified |
| Vol- |  | 0x08 / 0x5D | `10EFBA45` | verified |
| Vol+ |  | 0x08 / 0x58 | `10EF1AE5` | verified |
| Back |  | 0x08 / 0x1C | `10EF38C7` | verified |
| OK |  | 0x08 / 0x1F | `10EFF807` | verified |
| Settings | Google TV quick-settings panel | 0x08 / 0x61 | `10EF8679` | verified |
| Live TV | Live TV button (Google TV can reassign it to an app) | 0x08 / 0x70 | `10EF0EF1` | verified |
| Mute | Mute / unmute (not on the physical remote) | 0x08 / 0x0D | `10EFB04F` | verified |
| Netflix | Launches Netflix; also switches the projector on from standby | 0x08 / 0x4E | `10EF728D` | verified |
| YouTube | Launches YouTube (listed in the wake table, but did not wake the tested unit) | 0x08 / 0x4D | `10EFB24D` | verified |
| Prime Video | Launches Prime Video | 0x08 / 0x2E | `10EF748B` | verified |
| Input | Input selector (HDMI) (not on the physical remote) | 0x08 / 0x08 | `10EF10EF` | verified |
| App 2 | Google TV assignable app button (not on the physical remote) | 0x08 / 0x21 | `10EF847B` | verified |
| Focus 2 | Autofocus, second code (not on the physical remote) | 0x08 / 0x06 | `10EF609F` | verified |
| Profiles | Google TV profile switcher (not on the physical remote) | 0x08 / 0x59 | `10EF9A65` | verified |
| App 3 | Google TV assignable app button (not on the physical remote; opens the app picker when unassigned) | 0x08 / 0x1E | `10EF7887` | verified |
| Pair remote | Mic button: over IR it opens Bluetooth remote pairing | 0x08 / 0x74 | `10EF2ED1` | verified |
| Focus | Autofocus (top-right button on the remote) | 0x08 / 0x20 | `10EF04FB` | verified |
| Projector | Projector settings menu: focus, keystone, picture (not on the physical remote) | 0x08 / 0x38 | `10EF1CE3` | verified |
<!-- STOCK END -->

Over IR, the remote's **mic** button sends Pair remote (`0x74`), which opens Bluetooth remote pairing. Two more codes in the firmware table, `0x44` (`10EF42BD`) and `0x57` (`10EFC23D`), are received but do nothing visible. They are listed in the CSV but left out of the Flipper, irdb and irplus files.

**Which column do I need?** Most Android IR apps ("manual code", NEC, MSB) want the 8-digit **32-bit hex**. Flipper Zero wants address `08` and the NEC command byte. The full CSV also has LIRC, Pronto, ESPHome and the Linux keycode for every key.

## Generic MediaTek Android TV remote (address 0x88), also accepted

The G2's firmware also loads MediaTek's generic Android TV remote table, so a generic MediaTek remote works too. All 40 codes reach the receiver. Only the ones below do anything visible: the G2 has no tuner, so digits, colour keys and channel keys are ignored.

<!-- MTK START -->
| Button | What it does | NEC | 32-bit hex (phone apps) | Status |
|---|---|---|---|---|
| Power | Not sent (would switch it off); it is in the standby wake table, so it should power on | 0x88 / 0x21 | `11EE847B` | untested |
| Settings | Google TV quick-settings panel | 0x88 / 0x0F | `11EEF00F` | verified |
| Up |  | 0x88 / 0x15 | `11EEA857` | verified |
| Left |  | 0x88 / 0x17 | `11EEE817` | verified |
| OK |  | 0x88 / 0x19 | `11EE9867` | verified |
| Right |  | 0x88 / 0x18 | `11EE18E7` | verified |
| Down |  | 0x88 / 0x16 | `11EE6897` | verified |
| Back |  | 0x88 / 0x48 | `11EE12ED` | verified |
| Home | Home screen | 0x88 / 0x47 | `11EEE21D` | verified |
| Vol+ |  | 0x88 / 0x23 | `11EEC43B` | verified |
| Vol- |  | 0x88 / 0x24 | `11EE24DB` | verified |
| Mute | Mute / unmute | 0x88 / 0x25 | `11EEA45B` | verified |
| Netflix | Launches Netflix | 0x88 / 0x63 | `11EEC639` | verified |
| App | Google TV assignable app button | 0x88 / 0x64 | `11EE26D9` | verified |
<!-- MTK END -->

## Files

| File | For |
|---|---|
| [`codes/wimius-g2.csv`](codes/wimius-g2.csv) | Every key in every format: 32-bit hex, NEC, LIRC, Flipper, ESPHome, Pronto, Broadlink base64, Linux keycode |
| [`codes/flipper/WiMiUS_G2.ir`](codes/flipper/WiMiUS_G2.ir) | Flipper Zero (`SD/infrared/`) |
| [`codes/irplus/WiMiUS_G2.irplus`](codes/irplus/WiMiUS_G2.irplus) | irplus (Android), laid out like the real remote |
| [`codes/lirc/WiMiUS_G2.lircd.conf`](codes/lirc/WiMiUS_G2.lircd.conf) | LIRC |
| [`codes/irdb/8,-1.csv`](codes/irdb/8,-1.csv) | irdb / IrScrutinizer |
| [`codes/all-codes.json`](codes/all-codes.json) | Both code sets, machine-readable |
| `codes/*mediatek*`, `*_AndroidTV*`, `136,-1.csv` | The generic MediaTek remote, same formats |

### Quick examples

**Discrete power on.** Power is a toggle, so an automation that loses track can switch the projector off. Send Netflix (`10EF728D`) instead, then Home (`10EF30CF`) or Input (`10EF10EF`): from standby Netflix switches it on (tested), and if the projector is already on it only opens Netflix. YouTube is in the firmware wake table too but did not wake the tested unit.

Home Assistant + Broadlink: use the `broadlink_b64` column of the CSV, as `command: "b64:..."` in `remote.send_command`. It is generated with the same encoder python-broadlink uses, but has not been tried on a Broadlink unit yet.

ESPHome / Home Assistant:

```yaml
- remote_transmitter.transmit_nec:
    address: 0xF708
    command: 0xF50A   # Power
```

Tasmota: `IRsend {"Protocol":"NEC","Bits":32,"Data":"0x10EF50AF"}`

LIRC: `irsend SEND_ONCE WiMiUS_G2 POWER`

## Where the codes came from

The G2 keeps its remote table in a device-tree overlay, `/vendor/tvconfig/bsp/dtbo/ir/ir_customize_NEC_G2.dtbo`. Its `ir_keymap0` node holds NEC customer code `0x08F7` and 26 `(linux keycode, command)` pairs. The standby controller's wake table (`wakeup_customize0.dtbo`) lists Power (`0x0A`), YouTube (`0x4D`) and Netflix (`0x4E`) as power-on keys. In testing, Power and Netflix wake the projector; YouTube does not.

Each code was then sent from a phone's IR blaster while `getevent` watched the projector's IR receiver (`MTK Smart TV IR Receiver`). Every one arrived as the expected key, and what it did on screen was noted. Then every button of the real remote was pressed while `getevent` watched the same receiver. All 17 arrived as address `0x08F7` with the command in the table, including the mic, which sends Pair remote (`0x74`).

### Extract your own

Other MediaTek TVs and projectors (MT58xx/MT9xxx, Google TV / Android TV) use the same layout. With ADB enabled:

```sh
adb shell ls /vendor/tvconfig/bsp/dtbo/ir/
adb exec-out cat /vendor/tvconfig/bsp/dtbo/ir/ir_customize_NEC_<MODEL>.dtbo > ir.dtbo
python3 tools/extract.py ir.dtbo > data/ir_keymaps.json
```

`adb pull` may be refused by SELinux where `adb exec-out cat` works. Then add names in `data/labels.json` and run `python3 tools/build.py` to regenerate every format and the web page.

## Corrections

Found a key that behaves differently on your unit, or a format that doesn't work in your app? Open an issue.

## License

The IR codes and material already released under [CC0 1.0](LICENSE-CC0) remain free to use. New original work by BareTread is covered by [MIT + No Capture 1.1 with a permanent Anthropic exclusion](LICENSE). Not affiliated with WiMiUS.
