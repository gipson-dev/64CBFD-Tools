"""Run the HUD update with deterministic fragment, sound and piece helpers."""
import struct

ENTRY, END = 0x1508F0D4, 0x151FFFF0
TAG, DROP, ADD, SOUND = 0x100043B4, 0x1508F7BC, 0x1508F9C4, 0x10010F30
HEAD, SCALE, POS, ROT, VEL = 0x800D245C, 0x800D2410, 0x800D2428, 0x800D2438, 0x800D2890
SHOWN, REQUEST, TARGET = 0x800D2456, 0x800D2457, 0x800CC49A
NODES = [0x80100000 + 256*i for i in range(3)]
CASES = 512


def replay(code, rom):
    from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
    from unicorn import mips_const as r

    cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
    cpu.mem_map(0, 0x200000)
    cpu.mem_map(0x15000000, 0x200000)
    cpu.mem_map(0x10004000, 0x1000)
    cpu.mem_map(0x10010000, 0x1000)
    cpu.mem_write(ENTRY, code)
    start = 0x2275E0 + 0x9DCB4 - 0x82B20
    cpu.mem_write(0x9DCB4, rom[start:start+104])

    def put(addr, value, fmt='I'):
        cpu.mem_write(addr & 0x1FFFFFFF, struct.pack('>' + fmt, value))

    def get(addr, size=4):
        return int.from_bytes(cpu.mem_read(addr & 0x1FFFFFFF, size), 'big')

    def node_id(ptr):
        return 1 + NODES.index(ptr) if ptr else 0

    def helper(u, pc, size, _):
        args = [u.reg_read(r.UC_MIPS_REG_A0 + i) for i in range(4)]
        count = get(SHOWN, 1)
        if pc == TAG:
            assert args[1] == 3
            event = 10 + node_id(args[0])
            put(args[0] - 4, 3, 'B')
        elif pc == DROP:
            assert count > 0
            put(SHOWN, count-1, 'B')
            event = 20
        elif pc == ADD:
            assert count < 6
            put(SCALE + count*4, 0)
            put(SHOWN, count+1, 'B')
            event = 30
        else:
            assert args == [0x1A6, 0x7FFF, 0x40, 0]
            assert get(u.reg_read(r.UC_MIPS_REG_SP)+16) == 0
            event = 40
        events.append(event)
        u.reg_write(r.UC_MIPS_REG_PC, u.reg_read(r.UC_MIPS_REG_RA))

    for pc in (TAG, DROP, ADD, SOUND):
        cpu.hook_add(UC_HOOK_CODE, helper, begin=pc, end=pc)
    for case in range(CASES):
        events = []
        ticks = (0, 1, 2, 5)[case % 4]
        put(0x800BE9E4, ticks)
        put(0x800D2444, (0, 1, 9, 240)[case // 4 % 4])
        put(POS, (-600., -625., -1400., -1500.)[case // 16 % 4], 'f')
        shown = (case // 64) % 7
        put(SHOWN, shown, 'B')
        put(REQUEST, shown if case % 5 or case // 16 % 4 == 0 else 3, 'B')
        put(TARGET, shown if case % 3 else (case // 11) % 7, 'B')
        for i in range(6):
            put(SCALE+4*i, (0., 0.25, 0.98, 1., 1.25, 0.8)[(case+i) % 6], 'f')
        for i in range(3):
            put(ROT+4*i, i*7.5-4., 'f')
            put(VEL+4*i, i*0.25-1., 'f')
        put(HEAD, NODES[0] if case % 9 else 0)
        for i, node in enumerate(NODES):
            put(node-4, 0, 'B')
            put(node+128, NODES[i+1] if i < 2 else 0)
            for j in range(12):
                put(node+132+4*j, i*3.5+j-5., 'f')
            put(node+180, (case//7+i*2) % 7, 'B')
        cpu.reg_write(r.UC_MIPS_REG_SP, 0x80180000)
        cpu.reg_write(r.UC_MIPS_REG_RA, END)
        cpu.emu_start(ENTRY, END, count=10000)
        assert cpu.reg_read(r.UC_MIPS_REG_PC) == END
        assert cpu.reg_read(r.UC_MIPS_REG_SP) == 0x80180000
        words = [node_id(get(HEAD)), get(SHOWN, 1), get(REQUEST, 1), get(0x800D2444), get(POS)]
        for addr, size in ((SCALE, 6), (ROT, 3), (VEL, 3)):
            words.extend(get(addr+4*i) for i in range(size))
        for node in NODES:
            words.extend((get(node-4, 1), node_id(get(node+128)), get(node+180, 1)))
            words.extend(get(node+132+4*j) for j in range(12))
        yield events, words


def packed(events, words):
    return struct.pack('<' + 'I'*(1+len(events)+len(words)), len(events), *events, *words)
