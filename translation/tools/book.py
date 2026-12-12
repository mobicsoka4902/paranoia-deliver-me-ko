"""Utage AdvImportBook (Paranoia.book) raw parser / writer.

Layout (Unity serialized, typetree stripped):
  header: m_GameObject(12) m_Enabled(4) m_Script(12) m_Name(str) int
  int gridCount
  grid*: int rowCount, row*, str name, int type, int textLength, int, int, int
  row:  int rowIndex, int n, str[n], int, int
"""
import struct


class Reader:
    def __init__(self, b):
        self.b = b; self.i = 0

    def int(self):
        v = struct.unpack_from('<i', self.b, self.i)[0]; self.i += 4; return v

    def str(self):
        n = self.int(); s = self.b[self.i:self.i + n].decode('utf-8')
        self.i = (self.i + n + 3) & ~3; return s


def wint(v): return struct.pack('<i', v)


def wstr(s):
    b = s.encode('utf-8'); pad = (-len(b)) % 4
    return wint(len(b)) + b + b'\0' * pad


def parse(raw):
    r = Reader(raw)
    r.i = 28
    name = r.str()
    r.int()  # unknown int field (0)
    if name.endswith('.chapter'):
        n = r.int(); r.i += 12 * n  # List<PPtr<AdvImportBook>>
    head = raw[:r.i]
    grids = []
    for _ in range(r.int()):
        rows = []
        for _ in range(r.int()):
            idx = r.int(); n = r.int()
            cells = [r.str() for _ in range(n)]
            a = r.int(); b = r.int()
            rows.append([idx, cells, a, b])
        gname = r.str()
        tail = [r.int() for _ in range(3 if name.endswith('.chapter') else 5)]
        grids.append({'name': gname, 'rows': rows, 'tail': tail})
    assert r.i == len(raw), (r.i, len(raw))
    return {'head': head, 'name': name, 'grids': grids}


def build(book):
    out = [book['head'], wint(len(book['grids']))]
    for g in book['grids']:
        out.append(wint(len(g['rows'])))
        for idx, cells, a, b in g['rows']:
            out.append(wint(idx) + wint(len(cells)))
            out.extend(wstr(c) for c in cells)
            out.append(wint(a) + wint(b))
        out.append(wstr(g['name']))
        out.extend(wint(v) for v in g['tail'])
    return b''.join(out)


def sheet(gname):
    return gname.split(':', 1)[1]
