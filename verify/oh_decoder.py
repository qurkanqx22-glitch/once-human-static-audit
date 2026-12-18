"""
Once Human — Portable Offline Static Decoder (oh_decoder.py)
============================================================
Pure Python decoder for Once Human's NeoX BinDict binary tables and
Python 3.11 shuffled-opcode .pyc bytecode modules.

100% OFFLINE / STATIC: Zero hardcoded local paths, zero runtime hooks,
zero interaction with any running game process or anti-cheat.
"""
import os
import sys
import struct
import marshal

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

class BinDictDecoder:
    def __init__(self, blob: bytes):
        self.b = blob
        self.n = len(blob)
        self.footer = blob[-1]
        sc = struct.unpack_from('<I', blob, 0)[0]
        offs = struct.unpack_from(f'<{sc+1}I', blob, 4)
        str_base = 4 + (sc + 1) * 4
        self.strings = [blob[str_base + offs[i]:str_base + offs[i+1]].decode('utf-8', 'replace') for i in range(sc)]
        self.data_base = str_base + offs[-1]
        self.struct_cache = {}
        self.ref_cache = {}

    def read_uleb(self, pos):
        val = 0
        shift = 0
        while True:
            byte = self.b[pos]
            pos += 1
            val |= (byte & 0x7f) << shift
            if (byte & 0x80) == 0:
                return val, pos
            shift += 7

    def get_struct_def(self, rel):
        if rel in self.struct_cache:
            return self.struct_cache[rel]
        pos = self.data_base + rel
        nfields, pos = self.read_uleb(pos)
        nopt, pos = self.read_uleb(pos)
        fields = []
        for i in range(nfields):
            sidx, pos = self.read_uleb(pos)
            ftype = self.b[pos]
            pos += 1
            fields.append((self.strings[sidx], ftype, i < nopt))
        mask_len = (nopt + 7) // 8 if nopt > 0 else 0
        res = (fields, mask_len)
        self.struct_cache[rel] = res
        return res

    def decode_at(self, pos, hint=0, is_root=False):
        if hint == 0:
            tag = self.b[pos]
            pos += 1
        else:
            tag = hint
        flags = tag & 0xf0
        typ = tag & 0x0f

        if typ == 1:  # Int
            u, pos = self.read_uleb(pos)
            if flags == 0x10:
                v = (u >> 1) ^ -(u & 1)
            else:
                v = u
            return v, pos

        elif typ == 2:  # Float
            if flags == 0x10:
                v = struct.unpack_from('<f', self.b, pos)[0]
                return v, pos + 4
            elif flags == 0x20:
                v = struct.unpack_from('<d', self.b, pos)[0]
                return v, pos + 8
            raise ValueError(f'Unknown float flags 0x{flags:x} at 0x{pos:x}')

        elif typ == 3:  # Bool
            v = self.b[pos] != 0
            return v, pos + 1

        elif typ == 4:  # None
            return None, pos

        elif typ == 5:  # String
            sidx, pos = self.read_uleb(pos)
            return self.strings[sidx], pos

        elif typ == 6:  # Map / Struct
            if (flags & 0x80) == 0:
                khint = 0
                vhint = 0
                if flags & 0x10:
                    khint = self.b[pos]; pos += 1
                if flags & 0x20:
                    vhint = self.b[pos]; pos += 1
                cnt, pos = self.read_uleb(pos)
                d = {}
                if (flags & 0x40) and is_root:
                    table_pos = pos
                    pos += cnt * 8
                    for i in range(cnt):
                        _h, erel = struct.unpack_from('<II', self.b, table_pos + i * 8)
                        if erel != 0:
                            epos = self.data_base + erel
                            k, epos = self.decode_at(epos, khint)
                            v, epos = self.decode_at(epos, vhint)
                            d[k] = v
                    return d, pos
                else:
                    for _ in range(cnt):
                        k, pos = self.decode_at(pos, khint)
                        v, pos = self.decode_at(pos, vhint)
                        d[k] = v
                    return d, pos
            else:
                srel, pos = self.read_uleb(pos)
                fields, mask_len = self.get_struct_def(srel)
                mask = b''
                if mask_len > 0:
                    if (flags & 0x40) == 0:
                        mask = self.b[pos:pos + mask_len]
                        pos += mask_len
                    else:
                        mrel, pos = self.read_uleb(pos)
                        mask = self.b[self.data_base + mrel:self.data_base + mrel + mask_len]
                d = {}
                for i, (fname, ftype, is_opt) in enumerate(fields):
                    if (not is_opt) or ((mask[i >> 3] & (1 << (i & 7))) != 0):
                        v, pos = self.decode_at(pos, ftype)
                        d[fname] = v
                return d, pos

        elif typ == 7:  # Array / Tuple
            ehint = 0
            if flags & 0x20:
                ehint = self.b[pos]; pos += 1
            cnt, pos = self.read_uleb(pos)
            arr = []
            for _ in range(cnt):
                v, pos = self.decode_at(pos, ehint)
                arr.append(v)
            return tuple(arr), pos

        elif typ == 8:  # Set
            ehint = 0
            if flags & 0x20:
                ehint = self.b[pos]; pos += 1
            cnt, pos = self.read_uleb(pos)
            arr = []
            for _ in range(cnt):
                v, pos = self.decode_at(pos, ehint)
                arr.append(v)
            return set(arr), pos

        elif typ == 0xb:  # Ref
            rel, pos = self.read_uleb(pos)
            if rel not in self.ref_cache:
                v, _ = self.decode_at(self.data_base + rel, 0, is_root=False)
                self.ref_cache[rel] = v
            return self.ref_cache[rel], pos

        elif typ == 0xc:  # FuncCall
            argc, pos = self.read_uleb(pos)
            args = []
            for _ in range(argc):
                v, pos = self.decode_at(pos, 0)
                args.append(v)
            return ('__call__',) + tuple(args), pos

        elif typ == 9:  # Bytes?
            ln, pos = self.read_uleb(pos)
            return self.b[pos:pos + ln], pos + ln

        else:
            raise ValueError(f'Unknown tag 0x{tag:02x} (typ={typ}, flags=0x{flags:x}) at 0x{pos-1:x}')

    def decode_root(self):
        root_rel = struct.unpack_from('<I', self.b, self.data_base)[0]
        val, _ = self.decode_at(self.data_base + root_rel, 0, is_root=True)
        return val


class CodeObj:
    def __init__(self, **kw):
        self.__dict__.update(kw)

    def __repr__(self):
        return f"<Code {self.co_qualname!r}>"


class MarshalReader:
    def __init__(self, data):
        self.data = data
        self.pos = 0
        self.refs = []

    def r_byte(self):
        b = self.data[self.pos]; self.pos += 1; return b

    def r_bytes(self, n):
        s = self.data[self.pos:self.pos + n]; self.pos += n; return s

    def r_long(self):
        v = struct.unpack_from('<i', self.data, self.pos)[0]; self.pos += 4; return v

    def read(self):
        code = self.r_byte(); flag = (code & 0x80) != 0; t = chr(code & 0x7f)
        idx = None
        if flag:
            idx = len(self.refs); self.refs.append(None)
        if t in ('0', 'N'):
            val = None
        elif t == 'F':
            val = False
        elif t == 'T':
            val = True
        elif t == 'S':
            val = StopIteration
        elif t == '.':
            val = Ellipsis
        elif t == 'i':
            val = self.r_long()
        elif t == 'g':
            val = struct.unpack('<d', self.r_bytes(8))[0]
        elif t == 'f':
            val = float(self.r_bytes(self.r_byte()).decode('ascii'))
        elif t == 'y':
            val = complex(*struct.unpack('<dd', self.r_bytes(16)))
        elif t == 'l':
            n = self.r_long(); sign = -1 if n < 0 else 1; size = abs(n)
            digits = struct.unpack(f'<{size}H', self.r_bytes(size * 2))
            v = 0
            for d in reversed(digits):
                v = (v << 15) | d
            val = sign * v
        elif t == 's':
            val = self.r_bytes(self.r_long())
        elif t in ('t', 'u'):
            val = self.r_bytes(self.r_long()).decode('utf-8', 'replace')
        elif t in ('a', 'A'):
            val = self.r_bytes(self.r_long()).decode('ascii', 'replace')
        elif t in ('z', 'Z'):
            val = self.r_bytes(self.r_byte()).decode('ascii', 'replace')
        elif t == ')':
            val = tuple(self.read() for _ in range(self.r_byte()))
        elif t == '(':
            val = tuple(self.read() for _ in range(self.r_long()))
        elif t == '[':
            val = [self.read() for _ in range(self.r_long())]
        elif t == '{':
            val = {}
            while True:
                k = self.read()
                if k is None and self.data[self.pos - 1] == ord('0'):
                    break
                val[k] = self.read()
        elif t in ('<', '>'):
            val = frozenset(self.read() for _ in range(self.r_long()))
        elif t == 'r':
            return self.refs[self.r_long()]
        elif t == 'c':
            argcount = self.r_long(); posonly = self.r_long(); kwonly = self.r_long()
            stacksize = self.r_long(); flags = self.r_long()
            code_bytes = self.read(); consts = self.read(); names = self.read()
            localsplusnames = self.read(); localspluskinds = self.read()
            filename = self.read(); name = self.read(); qualname = self.read()
            firstlineno = self.r_long(); linetable = self.read(); exceptiontable = self.read()
            val = CodeObj(
                co_argcount=argcount, co_posonlyargcount=posonly, co_kwonlyargcount=kwonly,
                co_stacksize=stacksize, co_flags=flags, co_code=code_bytes,
                co_consts=consts, co_names=names, co_localsplusnames=localsplusnames,
                co_filename=filename, co_name=name, co_qualname=qualname, co_firstlineno=firstlineno
            )
        else:
            raise ValueError(f'Unknown marshal tag {t!r} at pos {self.pos - 1}')
        if flag:
            self.refs[idx] = val
        return val


_OPNAME_CACHE = None


def get_opmap():
    global _OPNAME_CACHE
    if _OPNAME_CACHE is not None:
        return _OPNAME_CACHE
    p = os.path.join(WORK_DIR, 'opcode.pyc')
    co = MarshalReader(open(p, 'rb').read()[16:]).read()
    code, consts = co.co_code, co.co_consts
    LOAD_CONST, EXT = 202, 240
    ext = 0
    insts = []
    for j in range(0, len(code), 2):
        op, arg = code[j], code[j + 1]
        full = (ext << 8) | arg
        if op == EXT:
            ext = full
        else:
            insts.append((j, op, full))
            ext = 0
    opname = {}
    for k in range(len(insts) - 1):
        _, op1, a1 = insts[k]; _, op2, a2 = insts[k + 1]
        if op1 == LOAD_CONST and op2 == LOAD_CONST:
            c1 = consts[a1] if a1 < len(consts) else None
            c2 = consts[a2] if a2 < len(consts) else None
            if isinstance(c1, str) and isinstance(c2, int) and 0 <= c2 < 256 and c1.replace('_', '').isupper():
                opname[c2] = c1
    for i in range(len(consts) - 1):
        if isinstance(consts[i], str) and consts[i].replace('_', '').isupper() and isinstance(consts[i + 1], int) and 0 <= consts[i + 1] < 256:
            opname.setdefault(consts[i + 1], consts[i])
    _OPNAME_CACHE = opname
    return opname


CMP_OP = ('<', '<=', '==', '!=', '>', '>=')
NB_OP = ('+', '&', '//', '<<', '@', '*', '%', '|', '**', '>>', '-', '/', '^',
         '+=', '&=', '//=', '<<=', '@=', '*=', '%=', '|=', '**=', '>>=', '-=', '/=', '^=')


def load_code_pyc(path):
    raw = open(path, 'rb').read()
    if len(raw) <= 16:
        return None
    return MarshalReader(raw[16:]).read()


def load_bindict_pyc(path):
    """Load a bindict pyc file (or fallback to standard marshal dict/module consts)."""
    co = load_code_pyc(path)
    if co is None:
        return None
    blobs = [c for c in co.co_consts if isinstance(c, bytes) and len(c) > 16]
    if blobs:
        # Pick largest blob if multiple, or try each
        for b in sorted(blobs, key=len, reverse=True):
            try:
                return BinDictDecoder(b).decode_root()
            except Exception:
                continue
    return None


def load_table_from_path(full_path):
    """Load a decoded .pyc data table (BinDict or plain Python consts) from an exact file path."""
    if not full_path or not os.path.exists(full_path):
        return None
    d = load_bindict_pyc(full_path)
    if d is not None:
        return d
    return load_py_data_consts(full_path)


def load_table(rel_path, search_dirs):
    """Search search_dirs in priority order (e.g. [patch_dir, base_dir]) and load rel_path."""
    norm = rel_path.replace("\\", "/").lstrip("/")
    for base in search_dirs:
        if not base:
            continue
        cand = os.path.join(base, *norm.split("/"))
        if os.path.exists(cand):
            return load_table_from_path(cand)
    return None

def load_py_data_consts(path):
    """For non-bindict .pyc data modules (e.g. plain Python dict/constants), inspect module-level STORE_NAME assignments."""
    co = load_code_pyc(path)
    if co is None:
        return {}
    opmap = get_opmap()
    code = co.co_code
    ext = 0
    insts = []
    for i in range(0, len(code), 2):
        op, arg = code[i], code[i + 1]
        name = opmap.get(op, f'OP_{op}')
        if name == 'CACHE':
            continue
        full = (ext << 8) | arg
        if name == 'EXTENDED_ARG':
            ext = full
            continue
        ext = 0
        insts.append((i, name, full))
    res = {}
    for idx in range(len(insts) - 1):
        _, n1, a1 = insts[idx]
        _, n2, a2 = insts[idx + 1]
        if n1 == 'LOAD_CONST' and n2 == 'STORE_NAME':
            if a1 < len(co.co_consts) and a2 < len(co.co_names):
                res[co.co_names[a2]] = co.co_consts[a1]
    return res


def dis_code_to_str(co, target_funcs=None, max_lines=400):
    opmap = get_opmap()
    out = []

    def _walk(c):
        if target_funcs is None or c.co_name in target_funcs or c.co_qualname in target_funcs:
            args = ', '.join(c.co_localsplusnames[:c.co_argcount])
            out.append(f'\n--- def {c.co_qualname}({args}) [line {c.co_firstlineno}] ---')
            code = c.co_code
            ext = 0
            lines = 0
            for i in range(0, len(code), 2):
                op, arg = code[i], code[i + 1]
                name = opmap.get(op, f'OP_{op}')
                if name == 'CACHE':
                    continue
                full = (ext << 8) | arg
                if name == 'EXTENDED_ARG':
                    ext = full
                    continue
                ext = 0
                extra = ''
                if name == 'LOAD_CONST' and full < len(c.co_consts):
                    extra = repr(c.co_consts[full])[:100]
                elif name in ('LOAD_FAST', 'STORE_FAST', 'DELETE_FAST', 'LOAD_DEREF', 'STORE_DEREF', 'LOAD_CLOSURE', 'MAKE_CELL') and full < len(c.co_localsplusnames):
                    extra = c.co_localsplusnames[full]
                elif name in ('LOAD_GLOBAL', 'LOAD_ATTR'):
                    nm = c.co_names[full >> 1] if (full >> 1) < len(c.co_names) else '?'
                    extra = ('NULL + ' if (full & 1) else '') + nm
                elif name in ('LOAD_NAME', 'STORE_NAME', 'STORE_ATTR', 'LOAD_METHOD', 'IMPORT_NAME', 'IMPORT_FROM', 'STORE_GLOBAL', 'DELETE_NAME', 'DELETE_ATTR') and full < len(c.co_names):
                    extra = c.co_names[full]
                elif name == 'COMPARE_OP' and full < len(CMP_OP):
                    extra = CMP_OP[full]
                elif name == 'BINARY_OP' and full < len(NB_OP):
                    extra = NB_OP[full]
                elif 'JUMP_FORWARD' in name or name == 'FOR_ITER':
                    extra = f'-> {i + 2 + full * 2}'
                elif 'JUMP_BACKWARD' in name:
                    extra = f'-> {i + 2 - full * 2}'
                out.append(f'  {i:4d}: {name:<28s} {full:4d}  {extra}')
                lines += 1
                if lines >= max_lines:
                    out.append(f'  ... [truncated at {max_lines} lines]')
                    break
        for k in c.co_consts:
            if isinstance(k, CodeObj):
                _walk(k)

    _walk(co)
    return '\n'.join(out)


def iter_code_objs(co):
    yield co
    for c in co.co_consts:
        if isinstance(c, CodeObj):
            yield from iter_code_objs(c)


def clean_val(v):
    if isinstance(v, tuple) and len(v) >= 2 and v[0] == '__call__':
        return clean_val(v[2]) if len(v) >= 3 else clean_val(v[1])
    if isinstance(v, tuple) and len(v) == 1:
        return clean_val(v[0])
    return v


def json_safe(obj, depth=0):
    if depth > 12:
        return str(obj)
    if obj is None or isinstance(obj, (bool, int, float, str)):
        return obj
    if isinstance(obj, bytes):
        return f'<bytes len={len(obj)}>'
    if isinstance(obj, (list, tuple, set, frozenset)):
        return [json_safe(x, depth + 1) for x in obj]
    if isinstance(obj, dict):
        return {str(k): json_safe(v, depth + 1) for k, v in obj.items()}
    return str(obj)


class PortableTranslator:
    """Optional offline translator loading translate_data_<lang>*.pyc from extracted search directories."""

    def __init__(self, search_dirs, lang="en"):
        self.lang = lang
        self.map = {}
        self._load(search_dirs)

    def _load(self, search_dirs):
        prefix = f"translate_data_{self.lang}"
        for base in reversed(list(search_dirs)):
            if not base:
                continue
            tdir = os.path.join(base, "translate")
            if not os.path.isdir(tdir):
                continue
            for fn in sorted(f for f in os.listdir(tdir) if f.startswith(prefix) and f.endswith(".pyc")):
                try:
                    d = load_bindict_pyc(os.path.join(tdir, fn))
                    if isinstance(d, dict):
                        self.map.update(d)
                except Exception:
                    pass

    def tr(self, s):
        s = clean_val(s)
        if not isinstance(s, str):
            return str(s)
        if s in self.map:
            return self.map[s]
        if "_$S@TIDS$_" in s:
            base, tid = s.split("_$S@TIDS$_", 1)
            if base in self.map:
                return self.map[base]
            if tid in self.map:
                return self.map[tid]
        return s
