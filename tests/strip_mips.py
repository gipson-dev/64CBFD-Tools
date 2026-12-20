"""Symbolic instruction semantics for attachment strip regressions."""


def add(x, y):
    if isinstance(x, int) and isinstance(y, int):
        return (x + y) & 0xffffffff
    if isinstance(x, int):
        x, y = y, x
    if isinstance(y, int):
        if not y:
            return x
        if x[0] == 'offset':
            return add(x[1], x[2] + y)
        return ('offset', x, y)
    return ('add', *sorted([x, y], key=repr))


def execute(w, r, stack, events, reads, check_stack):
    op, s, t, d, h, f = w >> 26, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w >> 6 & 31, w & 63
    u = w & 65535
    n = u if u < 32768 else u - 65536
    if not w:
        return
    if op in (32, 33, 35, 36, 37, 49, 53, 40, 41, 43, 57, 61):
        reg = t + (32 if op >= 49 else 0)
        addr = add(r[s], n)
        local = not isinstance(addr, int) and addr[:2] == ('offset', ('sp',))
        store = op in (40, 41, 43, 57, 61)
        if local:
            off = addr[2]
            width = {36: 1, 33: 2, 40: 1, 41: 2, 61: 8, 53: 8}.get(op, 4)
            check_stack(off, width, op, reg)
            if store:
                stack[off] = r[reg]
            else:
                r[reg] = stack[off]
        elif store:
            events.append(('store', op, addr, r[reg]))
        else:
            epoch = sum(e[0] in ('call', 'store') for e in events)
            reads.append((op, addr, epoch))
            r[reg] = ('load', op, addr, epoch)
    elif op == 0:
        if f == 33:
            r[d] = add(r[s], r[t])
        elif f == 37 and t == 0:
            r[d] = r[s]
        elif f in (0, 3):
            r[d] = (f, r[t], h)
        elif f == 25:
            r['lo'] = ('mul', r[s], r[t])
        elif f == 18:
            r[d] = r['lo']
        elif f in (35, 37, 42):
            r[d] = (f, r[s], r[t])
        else:
            raise ValueError(w)
    elif op == 17:
        if s == 0:
            r[t] = r[32+d]
        elif s == 4:
            r[32+d] = r[t]
        elif s == 16 and f == 6:
            r[32+h] = r[32+d]
        elif s == 16 and f in (0, 1, 2, 3, 50, 60):
            r['cc' if f in (50, 60) else 32+h] = ('float', f, r[32+d], r[32+t])
        elif s == 16 and f in (4, 5, 13):
            r[32+h] = ('float', f, r[32+d])
        else:
            raise ValueError(w)
    elif op == 9:
        r[t] = add(r[s], n)
    elif op == 15:
        r[t] = u << 16
    elif op == 13 and isinstance(r[s], int):
        r[t] = r[s] | u
    elif op in (10, 12, 13):
        r[t] = (op, r[s], u)
    else:
        raise ValueError(w)
    assert r[0] == 0
