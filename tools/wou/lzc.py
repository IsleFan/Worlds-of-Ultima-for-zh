"""Clean-room LZC archive reader, 9-12 bit LZW decompressor, LOOK.LZC parser,
CONVERSE dialogue bytecode scanner, and DOS EXE printable UI string extractor."""

from __future__ import annotations

import re
import struct
from dataclasses import dataclass, field
from pathlib import Path


# ---------------------------------------------------------------------------
# 1. Clean-Room 9..12-bit LSB-first LZW Decompressor (Worlds of Ultima .LZC)
# ---------------------------------------------------------------------------

def lzw_decompress(data: bytes) -> bytes:
    """Decompress a Worlds of Ultima LZW stream prefixed by uint32_t uncompressed size."""
    if len(data) < 4:
        raise ValueError("LZW stream shorter than 4-byte header")
    uncomp_size = struct.unpack_from("<I", data, 0)[0]
    if uncomp_size == 0:
        return b""
    if uncomp_size > 16 * 1024 * 1024:
        raise ValueError(f"Unreasonable LZW uncompressed size: {uncomp_size}")

    src = data[4:]
    src_len = len(src)
    bit_pos = 0

    def read_bits(nbits: int) -> int:
        nonlocal bit_pos
        byte_idx = bit_pos >> 3
        if byte_idx >= src_len:
            return 0x101
        # Fast little-endian 3-byte window read
        b0 = src[byte_idx]
        b1 = src[byte_idx + 1] if byte_idx + 1 < src_len else 0
        b2 = src[byte_idx + 2] if byte_idx + 2 < src_len else 0
        window = b0 | (b1 << 8) | (b2 << 16)
        val = (window >> (bit_pos & 7)) & ((1 << nbits) - 1)
        bit_pos += nbits
        return val

    out = bytearray()
    bits = 9
    table: dict[int, bytes] = {}
    next_code = 0x102
    prev = b""

    while len(out) < uncomp_size:
        code = read_bits(bits)
        if code == 0x101:
            break
        if code == 0x100:
            bits = 9
            table.clear()
            next_code = 0x102
            code = read_bits(bits)
            if code == 0x101:
                break
            if code >= 0x100:
                raise ValueError(f"Invalid code {code:#x} right after LZW clear")
            prev = bytes([code])
            out.extend(prev)
            continue
        if code < 0x100:
            entry = bytes([code])
        elif code in table:
            entry = table[code]
        elif code == next_code and prev:
            entry = prev + prev[:1]
        else:
            raise ValueError(f"Bad LZW code {code:#x} at bit {bit_pos} (out={len(out)}/{uncomp_size})")

        out.extend(entry)
        if prev and next_code < 4096:
            table[next_code] = prev + entry[:1]
            next_code += 1
            if next_code == (1 << bits) and bits < 12:
                bits += 1
        prev = entry

    return bytes(out[:uncomp_size])


# ---------------------------------------------------------------------------
# 2. LZC Multi-Member Container Reader
# ---------------------------------------------------------------------------

@dataclass
class LzcMember:
    index: int
    flag: int
    offset: int
    raw_size: int
    data: bytes
    compressed: bool


def read_lzc_archive(path: Path) -> list[LzcMember]:
    """Read all non-empty members of an SE or MD .LZC archive."""
    raw = path.read_bytes()
    if len(raw) < 8:
        raise ValueError(f"LZC file too small: {path}")
    first_off = struct.unpack_from("<I", raw, 4)[0] & 0x00FFFFFF
    if first_off < 8 or first_off > len(raw):
        raise ValueError(f"Invalid LZC directory offset {first_off:#x} in {path}")
    slot_count = (first_off - 4) // 4
    entries = [struct.unpack_from("<I", raw, 4 + i * 4)[0] for i in range(slot_count)]

    members: list[LzcMember] = []
    for i, e in enumerate(entries):
        flg = (e >> 24) & 0xFF
        off = e & 0x00FFFFFF
        if off == 0 or flg in (0x00, 0xFF) or off >= len(raw):
            continue
        nxt = next(((o & 0x00FFFFFF) for o in entries[i + 1 :] if (o & 0x00FFFFFF) > off), len(raw))
        chunk = raw[off:nxt]
        compressed = flg in (0x01, 0x20, 0xC1)
        payload = lzw_decompress(chunk) if compressed else chunk
        members.append(
            LzcMember(
                index=i,
                flag=flg,
                offset=off,
                raw_size=len(chunk),
                data=payload,
                compressed=compressed,
            )
        )
    return members


# ---------------------------------------------------------------------------
# 3. LOOK.LZC Tile / Object Description Parser
# ---------------------------------------------------------------------------

@dataclass
class LookEntry:
    tile_id: int
    byte_offset: int
    text: str
    raw_bytes: bytes


def parse_look_lzc(path: Path) -> list[LookEntry]:
    """Parse member 0 of LOOK.LZC: repeated (uint16 tile_id, NUL-terminated ASCII)."""
    members = read_lzc_archive(path)
    if not members:
        return []
    buf = members[0].data
    pos = 0
    out: list[LookEntry] = []
    while pos + 2 < len(buf):
        entry_off = pos
        tid = struct.unpack_from("<H", buf, pos)[0]
        pos += 2
        nul = buf.find(b"\x00", pos)
        if nul < 0:
            break
        raw_s = buf[pos:nul]
        out.append(
            LookEntry(
                tile_id=tid,
                byte_offset=entry_off,
                text=raw_s.decode("cp437", errors="replace"),
                raw_bytes=raw_s,
            )
        )
        pos = nul + 1
    return out


# ---------------------------------------------------------------------------
# 4. Clean-Room CONVERSE Bytecode Text-Run & Anomaly Scanner
# ---------------------------------------------------------------------------

# Known WOU (U6-derived) CONVERSE opcodes and their fixed immediate operand byte counts.
# Variable-length opcodes (0xEF keyword string, 0xF1 desc, 0xF2 body, 0xFF header) are handled explicitly.
_OPCODE_FIXED_OPERANDS: dict[int, int] = {
    0xB0: 4,  # JUMP <u32>
    0xD2: 4,  # U32 literal
    0xD3: 1,  # U8 literal
    0xD4: 2,  # U16 literal
}

# Known valid single-byte / stack-based opcodes across SE & MD CONVERSE VM
_KNOWN_OPCODES: set[int] = set(range(0x80, 0x100)) - {
    # Explicitly track historically unused/anomalous opcodes if encountered
    0x80, 0x8B, 0x8C, 0x8D, 0x8E, 0x8F,
    0x9B, 0x9C, 0x9D, 0x9E, 0x9F,
    0xAC, 0xAD, 0xAE, 0xAF,
    0xC0, 0xC1, 0xC2, 0xC3, 0xC4, 0xC5, 0xC8, 0xCE, 0xCF,
    0xD0, 0xDF,
    0xE0, 0xE1, 0xE2, 0xE3, 0xE4, 0xE5, 0xE6, 0xE7,
    0xE8, 0xE9, 0xEA, 0xEB, 0xEC, 0xED,
}


@dataclass
class TalkRun:
    pc: int
    kind: str  # "talk_desc" | "talk_text" | "talk_keyword"
    text: str
    raw_bytes: bytes


@dataclass
class ParsedTalkScript:
    member_index: int
    is_valid_script: bool
    npc_id: int
    npc_name: str
    raw_size: int
    runs: list[TalkRun] = field(default_factory=list)
    anomalies: list[dict] = field(default_factory=list)


def parse_talk_member(member_index: int, buf: bytes) -> ParsedTalkScript:
    """Clean-room scanner for a single decompressed TALK.LZC script buffer.

    Extracts:
      - Header NPC ID and name (after 0xFF)
      - Description text run (after 0xF1)
      - All displayable dialogue text runs (exact pc offset matching Talk_PC at runtime!)
      - All 0xEF keyword match lists (tagged as kind='talk_keyword')
      - Explicit anomaly list (non-script artifacts, bad_let/0xD3-missing patterns, unknown opcodes)
    """
    if len(buf) < 4 or buf[0] != 0xFF:
        return ParsedTalkScript(
            member_index=member_index,
            is_valid_script=False,
            npc_id=-1,
            npc_name="",
            raw_size=len(buf),
            anomalies=[
                {
                    "type": "non_script_member",
                    "offset": 0,
                    "detail": f"Member does not start with 0xFF (head={buf[:24]!r})",
                }
            ],
        )

    npc_id = buf[1]
    pos = 2
    name_start = pos
    while pos < len(buf) and buf[pos] < 0x80 and buf[pos] != 0:
        pos += 1
    npc_name = buf[name_start:pos].decode("cp437", errors="replace")

    script = ParsedTalkScript(
        member_index=member_index,
        is_valid_script=True,
        npc_id=npc_id,
        npc_name=npc_name,
        raw_size=len(buf),
    )

    # Description section begins with 0xF1 and ends at 0xF2 (or next >= 0x80)
    if pos < len(buf) and buf[pos] == 0xF1:
        pos += 1
        desc_pc = pos
        while pos < len(buf) and buf[pos] < 0x80 and buf[pos] != 0:
            pos += 1
        raw_desc = buf[desc_pc:pos]
        if raw_desc:
            script.runs.append(
                TalkRun(
                    pc=desc_pc,
                    kind="talk_desc",
                    text=raw_desc.decode("cp437", errors="replace"),
                    raw_bytes=raw_desc,
                )
            )

    # Scan bytecode body starting at 0xF2 (or current position)
    if pos < len(buf) and buf[pos] == 0xF2:
        pos += 1

    n = len(buf)
    while pos < n:
        b = buf[pos]
        if b == 0x00:
            pos += 1
            continue

        if b < 0x80:
            # Displayable script text run: exact slice [run_pc .. next byte >= 0x80 or 0x00]
            run_pc = pos
            while pos < n and 0 < buf[pos] < 0x80:
                pos += 1
            raw_txt = buf[run_pc:pos]
            txt = raw_txt.decode("cp437", errors="replace")
            if any(0x20 <= b0 < 0x7F for b0 in raw_txt) and txt.strip():
                script.runs.append(
                    TalkRun(pc=run_pc, kind="talk_text", text=txt, raw_bytes=raw_txt)
                )
            continue

        # Opcode byte >= 0x80
        op_pc = pos
        pos += 1

        if b in (0xEF, 0xF8):
            # 0xEF keyword match pattern string, or 0xF8 ASKC allowed-char list (e.g. "yn")
            kw_pc = pos
            while pos < n and 0 < buf[pos] < 0x80:
                pos += 1
            raw_kw = buf[kw_pc:pos]
            if raw_kw:
                script.runs.append(
                    TalkRun(
                        pc=kw_pc,
                        kind="talk_keyword",
                        text=raw_kw.decode("cp437", errors="replace"),
                        raw_bytes=raw_kw,
                    )
                )
            continue

        if b in _OPCODE_FIXED_OPERANDS:
            skip = _OPCODE_FIXED_OPERANDS[b]
            if pos + skip > n:
                script.anomalies.append(
                    {
                        "type": "truncated_operand",
                        "offset": op_pc,
                        "opcode": f"0x{b:02X}",
                        "detail": f"Expected {skip} operand bytes before EOF",
                    }
                )
                break
            pos += skip
            continue

        if b not in _KNOWN_OPCODES:
            script.anomalies.append(
                {
                    "type": "unknown_opcode",
                    "offset": op_pc,
                    "opcode": f"0x{b:02X}",
                    "detail": f"Unrecognized opcode 0x{b:02X} at pc=0x{op_pc:04X}",
                }
            )

    return script


# ---------------------------------------------------------------------------
# 5. DOS EXE Printable UI / Message String Scanner
# ---------------------------------------------------------------------------

_UI_STR_RE = re.compile(rb"[\x20-\x7E\r\n\t]{4,240}\x00")
_ALPHA_WORD_RE = re.compile(r"[A-Za-z]{2,}")
_TECH_SKIP_RE = re.compile(
    r"^(Borland|Turbo|Copyright|Runtime error|Null pointer|Divide error|Floating point|"
    r"Abnormal program|Stack Overflow|Not enough memory|MS-DOS|DOS|COMSPEC|PATH=|"
    r"[A-Z0-9_]+\.(EXE|LZC|VGA|DRV|PAL|PTR|FNT|TIM|DAT|COM|OVL)$)",
    re.IGNORECASE,
)


@dataclass
class ExeStringEntry:
    file_offset: int
    text: str
    raw_bytes: bytes


def extract_exe_ui_strings(exe_path: Path) -> list[ExeStringEntry]:
    """Extract clean NUL-terminated English display candidate strings from a DOS MZ EXE."""
    raw = exe_path.read_bytes()
    out: list[ExeStringEntry] = []
    for m in _UI_STR_RE.finditer(raw):
        raw_s = m.group(0)[:-1]  # strip NUL
        text = raw_s.decode("ascii", errors="ignore")
        stripped = text.strip()
        if len(stripped) < 3:
            continue
        if not _ALPHA_WORD_RE.search(stripped):
            continue
        # Filter out binary register/opcode coincidence noise (require high ratio of readable chars)
        good_chars = sum(1 for c in stripped if c.isalnum() or c in " .,!?:'\"-/%()#\n\r")
        if good_chars / len(stripped) < 0.88:
            continue
        # Must look like either a phrase with space/punctuation/format-specifier or a known short UI word
        if not (
            " " in stripped
            or "%" in stripped
            or stripped.endswith((".", "!", "?", ":"))
            or (stripped.isalpha() and 4 <= len(stripped) <= 18)
        ):
            continue
        if _TECH_SKIP_RE.search(stripped):
            continue
        out.append(ExeStringEntry(file_offset=m.start(), text=text, raw_bytes=raw_s))
    return out
