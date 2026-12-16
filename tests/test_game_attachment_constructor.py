"""Check the paired attachment constructor, including the original caller and memcpy."""
from pathlib import Path
import struct
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_random_dispatch as native
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.game_owner_float_payload_oracle import FactoryOracle, STACK, data, public
from tools.tests.test_game_point_transform_match import put

RECORD, OWNER = 0x30000, 0x50000
CHILDREN = (0x70000, 0x71000, 0x72000, 0x73000)
ENTRY, CALLER, COPY = 0x150F9BB0, 0x15071830, 0x10022EC0
FACTORY, RANDOM, FIRST, SECOND = 0x15149130, 0x150ADA20, 0x1513D2F0, 0x151407D0
EVENT, NOTICE = 0x151D8868, 0x15160A58
OWNER_PTR, ORIGIN, TABLE = 0x800D154C, 0x800A5480, 0x800A4AA0
NEG = 0xFFFFFFFF


def word(mem, addr):
    return int.from_bytes(data(mem, addr, 4), 'big')


class ConstructorMachine(FactoryOracle):
    def record_call(self, target):
        counts = {ENTRY: 3, COPY: 3, FACTORY: 9, RANDOM: 0, FIRST: 12, SECOND: 10,
                  EVENT: 4, NOTICE: 16}
        args = tuple(x & NEG for x in self.arguments(counts[target]))
        self.calls.append((target, args))

    def hook(self, target):
        args = self.calls[-1][1]
        result = 0
        if target == FACTORY:
            result = RECORD if self.allocate else 0
            self.memory[OWNER+59] = 0x83
        elif target == RANDOM:
            result = (0x80000002 | ((self.random >> self.index) & 1))
        elif target in (FIRST, SECOND):
            i = self.index
            self.index += 1
            descriptor = args[0] if target == FIRST else args[2]
            self.descriptors.append(data(self.memory, descriptor, 88))
            result = CHILDREN[i] if self.mask & (1 << i) else 0
            if target == SECOND:
                self.settings.append(data(self.memory, args[0], args[1]))
                if result:
                    for j, byte in enumerate(self.settings[-1]):
                        self.memory[result+0x110+j] = byte
            if i == 1:
                self.memory[OWNER+59] = 0xB2
        elif target == EVENT:
            self.event = data(self.memory, args[0], 8)
        else:
            assert target == NOTICE
        for i in range(4):
            put(self.memory, self.r[29]+4*i, 0xAA000000+i)
        for i in (1, 2, 3, *range(4, 16), 24, 25):
            self.r[i] = 0xA5000000+i
        self.r[2] = result
        self.f[:20] = [0xA6000000+i for i in range(20)]


class ConstructorTests(unittest.TestCase):
    run_host = native.GameRandomDispatchTests.run_host

    @classmethod
    def setUpClass(cls):
        cls.conker = Path(__file__).resolve().parents[2]/'conker'
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.path = Path(cls.directory.name)
        rom = (cls.conker/'conker.us.bin').read_bytes()
        elf = (cls.conker/'build/conker.us.elf').read_bytes()

        def original(addr, off, size):
            start = elf_slot_offset(elf, addr, size)
            raw = elf[start:start+size]
            if raw != rom[off:off+size]:
                raise AssertionError(hex(addr))
            return raw

        cls.body = struct.unpack('>386I', original(ENTRY, 0x127060, 1544))
        cls.parent = struct.unpack('>12I', original(CALLER, 0x9ECE0, 48))
        cls.copy = struct.unpack('>11I', original(COPY, 0x22EC0, 44))
        cls.globals = {}
        for addr, off, size in ((ORIGIN, 0x249F40, 12), (0x800A1D60, 0x246820, 52)):
            cls.globals.update({addr+i: x for i, x in enumerate(original(addr, off, size))})

    def check(self, mask, random, link, allocate=True):
        channel, context = (255, 1) if link else (0xA3, 0xABCD0021)
        home = STACK-552-(24 if link else 0)
        mem = {STACK+i: (i*17+random*31+mask) & 255 for i in range(-1024, 128)}
        mem.update(self.globals)
        put(mem, OWNER_PTR, OWNER)
        mem[OWNER+59] = 0xA7
        put(mem, OWNER+0x14C, bits(3.25))
        put(mem, OWNER+0x150, bits(-0.75))
        for addr in (RECORD, *CHILDREN):
            mem.update({addr+j: 0x55 for j in range(0x190)})
        want = dict(mem)
        code = {COPY+4*i: w for i, w in enumerate(self.copy)}
        if link:
            code.update({ENTRY+4*i: w for i, w in enumerate(self.body)})
        vm = ConstructorMachine(self.parent if link else self.body, mem,
                                entry=CALLER if link else ENTRY, connected=code,
                                arguments=(0xDD,) if link else (OWNER, channel | 0xFFFF0000, context))
        vm.random, vm.mask, vm.allocate, vm.index = random, mask, allocate, 0
        vm.settings, vm.descriptors = [], []
        vm.run()
        calls = [(ENTRY, (OWNER, 255, 1))] if link else []
        calls.append((FACTORY, (70, NEG, 77, NEG, 1, 51, 24, channel, context)))
        want[OWNER+59] = 0x83
        if allocate:
            calls.append((COPY, (RECORD+40, home+0x20C, 24)))
            put(want, RECORD+40, OWNER)
            want[RECORD+44] = 0xA7
            for j in range(5, 8):
                want[RECORD+40+j] = want[home+0x20C+j]
            for i, addr in enumerate(CHILDREN):
                active = mask & (1 << i)
                put(want, RECORD+48+4*i, addr if active else 0)
                if i < 2:
                    calls.append((RANDOM, ()))
                    variant = 3 if random & (1 << i) else 1
                    calls.append((FIRST, (home+0x154, TABLE, 0, 37, 0, 29, variant,
                                          0, 0, 92, channel, context)))
                    if active:
                        calls.append((COPY, (addr+0x110, home+0x1AC, 92)))
                else:
                    calls.append((SECOND, (home+0xF8, 120, home+0xA0, 0, 42, 0, 0,
                                           NEG, channel, context)))
                    if active:
                        calls.append((COPY, (addr+0x170, home+0x88, 24)))
            want[OWNER+59] = 0xB2
            self.check_records(vm, want, home, mask)
        calls.extend([(EVENT, (home+128, 0, channel, context)),
                      (NOTICE, (OWNER, 1, 0x800A1CC0, 3, 70, 40, 255, 255, 255, 255,
                                0, NEG, 0, 0, channel, context))])
        self.assertEqual(vm.calls, calls)
        self.assertEqual(vm.event[0], 1)
        self.assertEqual(vm.event[2:7], bytes((0, 70, 8, 1, 255)))
        self.assertEqual(public(vm.memory), public(want))

    def check_records(self, vm, want, home, mask):
        origin = data(want, ORIGIN, 12)
        descriptors = []
        for first in (True, False):
            d = bytearray(data(want, home+(0x154 if first else 0xA0), 88))
            struct.pack_into('>BBHH', d, 0, 95 if first else 96, 8 if first else 3, 0x2203, 300)
            size = 0.0 if first else 100.0
            struct.pack_into('>IIIff', d, 8, 0, 0, NEG, size, size)
            d[28:52] = origin*2
            struct.pack_into('>3fI4BI', d, 52, 1, 1, 1, 0x40EC0000 if first else 0xCD2002,
                             0 if first else 255, 255, 0, 7, 0)
            if not first:
                d[76] = 255
            descriptors.extend([bytes(d)]*2)
        self.assertEqual(vm.descriptors, descriptors)
        settings = bytearray(data(want, home+0xF8, 92)+descriptors[0][:28])
        values = [word(want, 0x800A1D60+4*j) for j in range(13)]
        struct.pack_into('>9I', settings, 0, *[values[j] for j in (8, 8, 9, 9, 10, 10)],
                         bits(1.), values[11], values[12])
        settings[36:68] = bytes([255])*32
        struct.pack_into('>If', settings, 68, 0, 1.)
        settings[76:90] = bytes(12)+bytes((15, 255))
        self.assertEqual(vm.settings, [settings, settings])
        for i, addr in enumerate(CHILDREN):
            if not mask & (1 << i):
                continue
            if i < 2:
                child = bytearray(data(want, home+0x1AC, 92))
                struct.pack_into('>IBB', child, 0, OWNER, 0x83, i)
                struct.pack_into('>7I4fI6fIfB', child, 8, *[values[j] for j in (0, 3, 1, 4, 2, 6, 5)],
                                 0, 0, 160, 95, values[7], 0, 0, 1, 1, 1, 1, RECORD, 1.25, 0)
            else:
                child = bytearray(settings[:96]+data(want, home+0x88, 24))
                struct.pack_into('>H', child, 96, 0)
                struct.pack_into('>fIB', child, 100, 1., RECORD, i-2)
                struct.pack_into('>IB', child, 112, OWNER, 0xB2)
            for j, byte in enumerate(child):
                want[addr+0x110+j] = byte

    def test_constructor(self):
        for mask in range(16):
            for random in range(4):
                self.check(mask, random, False)
        self.check(15, 0, False, False)

    def test_caller(self):
        for mask in range(16):
            self.check(mask, mask % 4, True)
        self.check(15, 0, True, False)

    def test_native(self):
        source = (self.conker/'src/game/generated_126F60.c').read_text()
        body = source[source.index('extern struct17 D_800A1CCC'):source.index('/* Track two attachment')]
        self.fixture = '#include <ultra64.h>\n#include "structs.h"\n' + body + DRIVER
        self.run_host(CASES)


DRIVER = r'''
static struct { u8 header[40]; LinkedPayloadA1B8 payload; } record;
static struct127 owner;
static union { LinkedChildA1B8 child; u8 storage[0x188]; } children[4];
static int mask, choice, index, allocate, error, events, randoms;
struct17 D_800A5480, D_800A1CC0;
u8 D_800A4AA0[4];
const f32 D_800A1D60=1, D_800A1D64=2, D_800A1D68=3, D_800A1D6C=4;
const f32 D_800A1D70=5, D_800A1D74=6, D_800A1D78=7, D_800A1D7C=8;
const f32 D_800A1D80=9, D_800A1D84=10, D_800A1D88=11, D_800A1D8C=12, D_800A1D90=13;
void *memcpy(void *dst, const void *src, u32 size) {
    u8 *out=dst;
    const u8 *in=src;
    while (size--) *out++=*in++;
    return dst;
}
void *func_15149130(s16 life,s8 a,s8 slot,s8 b,u8 c,u8 kind,s32 size,u8 channel,s32 context) {
    if (life!=70 || a!=-1 || slot!=77 || b!=-1 || c!=1 || kind!=51 ||
        size!=24 || channel!=255 || context!=1) error=1;
    owner.unique_id=0x83;
    return allocate ? &record : NULL;
}
s32 func_150ADA20(void) { randoms++; return (choice>>index)&1; }
void *func_1513D2F0(void *p,s32 table,u8 a,u8 b,u8 c,u8 d,u8 variant,s32 e,s32 f,
                    s32 size,u8 channel,s32 context) {
    AttachmentDescriptor9BB0 *desc=p;
    int i=index++;
    if (i>=2 || table!=(s32)D_800A4AA0 || a || b!=37 || c || d!=29 ||
        variant!=1+2*((choice>>i)&1) || e || f || size!=92 || channel!=255 || context!=1 ||
        desc->mode!=95 || desc->kind!=8 || desc->optionsMask!=0x40EC0000 ||
        desc->life!=300 || desc->width!=0 || desc->axes[1]!=1) error=2;
    if (i==1) owner.unique_id=0xB2;
    return mask&(1<<i) ? children[i].storage : NULL;
}
u8 *func_151407D0(void *p,s32 n,u8 *d,u8 a,u8 b,u8 c,u8 e,s8 sel,u8 channel,s32 context) {
    AttachmentSettings9BB0 *settings=p;
    AttachmentDescriptor9BB0 *desc=(void *)d;
    int i=index++;
    if (i<2 || i>=4 || n!=120 || a || b!=42 || c || e || sel!=-1 || channel!=255 ||
        context!=1 || settings->values[5]!=11 || settings->bytes[4]!=15 ||
        settings->bytes[5]!=-1 || settings->first.mode!=95 || ((u8 *)p)[92]!=95 ||
        desc->mode!=96 || desc->width!=100 || desc->tail[0]!=255) error=3;
    if (!(mask&(1<<i))) return NULL;
    memcpy(children[i].storage+0x110,p,n);
    return children[i].storage;
}
u8 *func_151D8868(u8 *p,s32 flag,u8 channel,s32 context) {
    AttachmentEvent9BB0 *ev=(void *)p;
    if (events++ || ev->type!=1 || ev->timer!=70 || ev->enabled!=1 || ev->value!=8 ||
        ev->code!=-1 || flag || channel!=255 || context!=1) error=4;
    return NULL;
}
struct225 *func_15160A58(u8 *obj,u8 b,void *v,u8 d,s16 e,s32 f,s32 g,s32 h,s32 i,
                         s32 j,s32 k,s8 l,s32 m,u8 n,u8 channel,s32 context) {
    if (events++!=1 || obj!=(u8 *)&owner || b!=1 || v!=&D_800A1CC0 || d!=3 || e!=70 ||
        f!=40 || g!=255 || h!=255 || i!=255 || j!=255 || k || l!=-1 || m || n ||
        channel!=255 || context!=1) error=5;
    return NULL;
}
'''

CASES = r'''
int i;
if (sizeof(PrimaryState9BB0)!=92 || sizeof(SecondaryState9BB0)!=24 ||
    sizeof(AttachmentDescriptor9BB0)!=88 || sizeof(AttachmentSettings9BB0)!=180 ||
    sizeof(LinkedPayloadA1B8)!=24) return 10;
for (allocate=0; allocate<2; allocate++) for (mask=0; mask<16; mask++) for (choice=0; choice<4; choice++) {
    owner.unique_id=0xA7;
    owner.xz_scale=3.25f;
    owner.y_scale=-0.75f;
    events=index=randoms=error=0;
    func_150F9BB0(&owner,255,1);
    if (error) return error;
    if (events!=2 || index!=4*allocate || randoms!=2*allocate) return 11;
    if (!allocate) continue;
    if (record.payload.owner!=&owner || record.payload.identity!=0xA7) return 12;
    for (i=0;i<4;i++) {
        LinkedChildA1B8 *child=i<2 ? record.payload.first[i] : record.payload.second[i-2];
        if (child!=(mask&(1<<i) ? &children[i].child : NULL)) return 13;
        if (!child) continue;
        if (i<2) {
            PrimaryState9BB0 p;
            memcpy(&p,children[i].storage+0x110,92);
            if (p.index!=i || p.owner!=&owner || p.identity!=0x83 || p.scale!=1.25f ||
                p.record!=(struct260 *)&record || p.width!=1 || p.height!=1 || p.flags ||
                p.parameters[6]!=6 || p.parameters[11]!=8) return 14;
        } else {
            SecondaryState9BB0 s;
            memcpy(&s,children[i].storage+0x170,24);
            if (s.index!=i-2 || s.owner!=&owner || s.identity!=0xB2 || s.scale!=1 ||
                s.timer || s.record!=(struct260 *)&record) return 15;
        }
    }
}
'''
