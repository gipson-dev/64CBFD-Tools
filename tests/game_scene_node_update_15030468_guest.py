"""Paired execution of the two-pass scene-node update with controlled helpers."""
import struct


def replay(code):
    import unicorn as uc
    from unicorn import mips_const as reg

    machine = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_MIPS32 | uc.UC_MODE_BIG_ENDIAN)
    machine.mem_map(0, 0x400000)
    machine.mem_map(0x15000000, 0x200000)
    entry, stack, stop = 0x15030468, 0x80300000, 0x151FFF00
    machine.mem_write(entry, code)
    first, root, last = 0x80100000, 0x80100100, 0x80100200
    actor, joint, parent = 0x80110000, 0x80120000, 0x80130000
    attachment, output, transform = 0x80140000, 0x80150000, 0x80160000
    matrix = struct.pack('>16f', 3, 4, 0, 9, 0, -3, 4, 8, 2, 0, 0, 7, 11, 12, 13, 6)
    callback = 0x151FFE00
    write = lambda p, data: machine.mem_write(p & 0xFFFFFF, data)
    read = lambda p, size: bytes(machine.mem_read(p & 0xFFFFFF, size))

    def put(p, value, size=4):
        write(p, value.to_bytes(size, 'big'))

    def word(p):
        return int.from_bytes(read(p, 4), 'big')

    def helper(machine, pc, size, data):
        a, b, c, e = [machine.reg_read(reg.UC_MIPS_REG_A0 + i) for i in range(4)]
        result = 0
        if pc == 0x15083E90:
            trace.append(('actor', a))
            result = 0 if a == 1 and failure == 1 else actor
        elif pc == callback:
            trace.append(('callback', a, b, read(a + 5, 1)))
            result = int(failure == 2)
        elif pc == 0x15030158:
            trace.append(('remove', a, b, read(a + 5, 1)))
            put(a + 0x54, 0)
        elif pc == 0x1503195C:
            trace.append(('parent', a, b, c))
            result = 0 if failure == 3 else parent
        elif pc == 0x15031070:
            trace.append(('resolve', a, b))
            put(c, joint)
            put(e, joint + 64)
            result = int(failure != 4)
        elif pc == 0x151EFEB8:
            trace.append(('convert', b))
            write(a, matrix)
        elif pc == 0x150A9B0C:
            trace.append(('local', b, c, e, read(stack - 720 + 16, 12)))
            write(a, matrix)
        elif pc == 0x150A8050:
            trace.append(('spin', b, c, e))
            write(a, matrix)
        elif pc == 0x150A7A48:
            trace.append(('multiply', read(a, 64), read(b, 64)))
            write(c, read(b, 64))
        elif pc == 0x150A7790:
            trace.append(('publish', b, read(a, 64)))
            write(b, read(a, 64))
        elif pc == 0x1503F4B0:
            pointer = word(a + 0x3E0 + bank * 4)
            value = read(pointer, 64) if pointer else None
            trace.append(('refresh', a, 'temporary' if stack - 720 <= pointer < stack else pointer, value))
        else:
            raise AssertionError(hex(pc))
        machine.reg_write(reg.UC_MIPS_REG_V0, result)

    for address in (0x15083E90, callback, 0x15030158, 0x1503195C, 0x15031070,
                    0x151EFEB8, 0x150A9B0C, 0x150A8050, 0x150A7A48, 0x150A7790, 0x1503F4B0):
        machine.mem_write(address, bytes.fromhex('03e0000800000000'))
        machine.hook_add(uc.UC_HOOK_CODE, helper, begin=address, end=address)

    visited = set()

    def visit(machine, pc, size, data):
        visited.add((pc - entry) // 4)

    machine.hook_add(uc.UC_HOOK_CODE, visit, begin=entry, end=entry + len(code) - 1)
    results = []
    for case in range(512):
        trace = []
        bank = case & 1
        kind = (case >> 1) & 7
        failure = case >> 6
        dependent = bool(case & 16)
        write(first, bytes(0x300))
        write(stack - 720, b'\xCD' * 720)
        write(output, bytes(128))
        write(joint, matrix * 3)
        write(transform, struct.pack('>6f', 14, -4, 5, 7, 8, 9))
        write(attachment + 0x3E0, bytes(8))
        put(0x800C3EE0, first if case else 0)
        put(0x800841C8, callback)
        put(0x800BE9C0, bank, 1)
        put(0x800BE9E4, 3)
        put(actor + 0x1D4, 0 if failure == 5 else joint)
        put(actor + 0x84, 12, 2)
        put(parent + 0x48, attachment if case & 32 else 0)
        for n, index, link in ((first, 1, root), (root, 2, last), (last, 3, 0)):
            put(n, index, 1)
            put(n + 0x54, link)
            put(n + 0x1C, 0xFFFF, 2)
        put(first + 2, 1, 1)
        put(first + 7, 2, 1)
        put(first + 0x1E, 7 if dependent else 0, 2)
        put(first + 0x20, 2, 2)
        put(first + 0x1C, (0, 1, 3, 10, 65535)[case % 5], 2)
        if failure >= 6:
            put(first + 10, 3, 2)
            put(first + (12 if bank else 14), 12 if failure == 6 else 15, 2)
        put(first + 0x34, output if kind >= 2 else 0)
        put(first + 0x48, attachment if kind % 2 else 0)
        put(first + 0x44, transform if kind >= 6 else 0)
        put(first + 0x16, 4 if kind in (4, 5) else 1, 1)
        put(first + 0x22, 0xC000 if case & 32 else 0, 2)
        write(first + 0x40, struct.pack('>f', 2.5))
        machine.reg_write(reg.UC_MIPS_REG_SP, stack)
        machine.reg_write(reg.UC_MIPS_REG_RA, stop)
        machine.emu_start(entry, stop, count=5000)
        assert machine.reg_read(reg.UC_MIPS_REG_PC) == stop
        assert machine.reg_read(reg.UC_MIPS_REG_SP) == stack
        results.append((trace, read(first, 0x300), read(joint, 192), read(output, 128)))
    return results, visited
