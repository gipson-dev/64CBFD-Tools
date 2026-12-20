"""Private trail update regression. Run test_owner under WSL before guest-only runs."""
import hashlib
import math
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[2]
CONKER = ROOT / 'conker'
OUT = CONKER / 'build/game-trail-update-1519A9A4-study'
ENTRY = 0x1519A9A4
CALLER = 0x15147740
BOUND = '1a267c40f6179de384831d12b9f8af0ce79ad80c9e5389acd3469f37f7628de7'
FIXTURE_SHA256 = '264bb09ee9f7f4dd7d93824bf5701994e77f0cd56f4c7cd1cbe797dfe478b05b'
CANDIDATE = r'''
typedef struct {
    KinematicVector velocity, endVelocity;
    f32 gravity, damping, endDamping, field24;
    s16 field28, field2A;
} TrailMotion1519A9A4;

typedef struct {
    u8 kind, field01;
    u16 flags;
    s16 lifetime;
    u8 reserved06[2];
    s32 field08, field0C;
    u8 color[4];
    f32 width, height;
    KinematicVector start, end, axis;
    u32 field40;
    u8 count, field45, field46, field47;
    s32 field48;
} TrailRequest1519A9A4;

typedef struct {
    u8 *source;
    u8 reserved04[36];
    f32 limit, width;
    u8 reserved30[5];
    s8 callback;
    u8 reserved36[4], opacity, reserved3B;
    f32 fadeStart, scroll, repeat;
    u8 reserved48[4];
    f32 rate, rateRange;
    s16 lifetime, lifetimeRange;
    f32 childWidth, childHeight, widthRange, heightRange;
    f32 speed, speedRange, gravity, gravityRange;
    f32 damping, endDamping;
    s16 field80, field82;
    f32 fraction;
    u8 count, countRange, reserved8A[2];
    f32 field8C;
    u8 reserved90[0xA4];
    f32 pending;
    u8 reserved138[8];
    f32 fadeOpacity, textureU, field148, length;
    u8 flags;
} TrailProfile1519A9A4;

extern u8 D_800A4AA0[];
extern f32 D_800A8AE8, D_800A8AEC, D_800A8AF0;
extern void (*D_8008F8A8[])(u8 *);
s32 func_150AC9C0(f32, f32, f32, f32, f32, f32, s32, void *,
                  f32 *, f32 *, f32 *, f32 *, s32 *, s32, f32);
f32 func_15143E64(KinematicVector *);
f32 func_15144528(f32, f32, f32);
void func_15143794(s16, s16, f32, KinematicVector *);
void *func_1513D2F0(void *, s32, u8, u8, u8, u8, u8, s32, s32, s32, u8, s32);
void func_1508B20C(f32, f32, f32, f32);

/* Clip the trail from newest to oldest, update its strip and emit offset segments. */
s32 func_1519A9A4(u8 *owner) {
    TrailProfile1519A9A4 *profile = *(TrailProfile1519A9A4 **)(owner + 0x98);
    RingPoint15199A10 *points = *(RingPoint15199A10 **)(owner + 0x94);
    f32 limit = profile->limit;
    RingPoint15199A10 *point;

    if ((profile->flags & 4) && *(s8 *)(owner + 44) >= 2) {
        u8 *origin;
        KinematicVector *end, hit;
        f32 x, y, z, dx, dy, distance, dz;
        s32 index;
        origin = profile->source;
        if (*(u16 *)(owner + 30) & 2) {
            end = (KinematicVector *)(owner + 16);
        } else {
            index = *(s8 *)(owner + 46) - 1;
            if (index < 0) index = owner[37] - 1;
            end = &points[index].position;
        }
        x = *(f32 *)(origin + 20);
        y = *(f32 *)(origin + 24) + 48.0f;
        z = *(f32 *)(origin + 28);
        dx = end->x - x;
        dy = end->y - y;
        dz = end->z - z;
        if (func_150AC9C0(x, y, z, dx, dy, dz,
                0, NULL, &hit.x, &hit.y, &hit.z, &distance, NULL, 0, 0.0f) && distance < limit) {
            limit = distance;
        }
    }
    if (*(s8 *)(owner + 44) >= 2) {
        s32 index = *(s8 *)(owner + 46);
        KinematicVector delta, *previous;
        f32 fraction;
        profile->length = 0.0f;
        if (*(u16 *)(owner + 30) & 2) {
            previous = (KinematicVector *)(owner + 16);
        } else {
            if (--index < 0) index = owner[37] - 1;
            previous = &points[index].position;
        }
        do {
            if (--index < 0) index = owner[37] - 1;
            point = &points[index];
            delta.x = point->position.x - previous->x;
            delta.y = point->position.y - previous->y;
            delta.z = point->position.z - previous->z;
            point->length = func_15143E64(&delta);
            profile->length += point->length;
            if (profile->length > limit) {
                if (0 != point->length) {
                    fraction = (profile->length - limit) / point->length;
                    point->position.x -= delta.x * fraction;
                    point->position.y -= delta.y * fraction;
                    point->position.z -= delta.z * fraction;
                    point->length *= 1.0f - fraction;
                }
                while (*(s8 *)(owner + 45) != index) {
                    if (++*(s8 *)(owner + 45) == owner[37]) owner[45] = 0;
                    --*(s8 *)(owner + 44);
                }
                profile->length = limit;
            }
            previous = &point->position;
        } while (index != *(s8 *)(owner + 45));
    }
    if (*(s8 *)(owner + 44) >= 2) {
        f32 threshold, range, inverse, distance;
        s32 index;
        threshold = profile->length * profile->fadeStart;
        range = profile->length - threshold;
        inverse = 1 / range;
        distance = 0.0f;
        index = *(s8 *)(owner + 46);
        do {
            if (--index < 0) index = owner[37] - 1;
            point = &points[index];
            distance += point->length;
            if (distance > threshold) {
                point->opacity = profile->fadeOpacity * ((range - (distance - threshold)) * inverse);
            } else {
                point->opacity = profile->opacity;
            }
        } while (index != *(s8 *)(owner + 45));
    }
    if (*(s8 *)(owner + 44) >= 2) {
        s32 index;
        f32 distance;
        f32 upper = D_800A8AE8;
        profile->textureU += profile->scroll * D_800BE9A4;
        profile->textureU = func_15144528(profile->textureU, upper, -16384.0f);
        distance = 0.0f;
        index = *(s8 *)(owner + 46);
        do {
            if (--index < 0) index = owner[37] - 1;
            point = &points[index];
            distance += point->length;
            point->textureU = func_15144528(profile->textureU + distance * profile->repeat, upper, -16384.0f);
        } while (index != *(s8 *)(owner + 45));
    }
    if (*(s8 *)(owner + 44) >= 3 && (!(profile->flags & 0x20) || !(profile->flags & 0x10))
            && profile->length >= limit) {
        profile->pending += (profile->rate + func_150ADA68() * profile->rateRange)
                * points[*(s8 *)(owner + 45)].width * D_800BE9A4;
        if (profile->pending > 1.0f) {
            RingPoint15199A10 *first, *second;
            s32 tail, next;
            f32 widthScale;
            TrailRequest1519A9A4 request;
            TrailMotion1519A9A4 motion;
            RingPoint15199A10 *previous;
            f32 width = 0.0f;
            f32 distance = 0.0f;
            f32 fraction;
            KinematicVector position;
            f32 target;
            KinematicVector direction;
            s32 index, found;
            tail = *(s8 *)(owner + 45);
            next = tail + 1;
            if (next == owner[37]) next = 0;
            target = profile->length * profile->fraction;
            found = 0;
            previous = NULL;
            index = *(s8 *)(owner + 46);
            do {
                if (--index < 0) index = owner[37] - 1;
                point = &points[index];
                distance += point->length;
                if (distance >= target) {
                    found = 1;
                    if (previous && 0.0f != point->length) {
                        fraction = (distance - target) / point->length;
                        position.x = point->position.x + (previous->position.x - point->position.x) * fraction;
                        position.y = point->position.y + (previous->position.y - point->position.y) * fraction;
                        position.z = point->position.z + (previous->position.z - point->position.z) * fraction;
                        width = point->width + (previous->width - point->width) * fraction;
                        direction.x = point->position.x - previous->position.x;
                        direction.y = point->position.y - previous->position.y;
                        direction.z = point->position.z - previous->position.z;
                    } else {
                        position = point->position;
                        width = point->width;
                        direction.x = direction.y = direction.z = 0.0f;
                    }
                }
                previous = point;
            } while (index != *(s8 *)(owner + 45) && !found);
            request.field08 = request.field0C = 0;
            motion.damping = profile->damping;
            motion.endDamping = profile->endDamping;
            motion.field24 = profile->field8C;
            motion.field28 = profile->field80;
            motion.field2A = profile->field82;
            request.flags = 0x2203;
            request.field01 = 0;
            request.color[0] = 255;
            request.color[1] = 255;
            request.color[2] = 255;
            request.color[3] = 255;
            request.axis.x = 1.0f;
            request.axis.y = 0;
            request.axis.z = 1.0f;
            request.field40 = 0x40CC05E1;
            request.field45 = 255;
            request.field46 = 0;
            request.field47 = 7;
            request.field48 = 0;
            widthScale = D_800A8AEC;
            do {
                f32 w, h, speed;
                void *child;
                s32 flags;
                s32 yaw, pitch;
                KinematicVector offset;
                u32 kind;
                first = &points[tail];
                second = &points[next];
                w = func_150ADA68() * profile->widthRange + profile->childWidth;
                h = func_150ADA68() * profile->heightRange + profile->childHeight;
                speed = func_150ADA68() * profile->speedRange + profile->speed;
                request.width = widthScale * w;
                request.height = D_800A8AF0 * h;
                motion.velocity.x = second->velocity.x * speed;
                motion.velocity.y = second->velocity.y * speed;
                motion.velocity.z = second->velocity.z * speed;
                motion.endVelocity.x = first->velocity.x * speed;
                motion.endVelocity.y = first->velocity.y * speed;
                motion.endVelocity.z = first->velocity.z * speed;
                motion.gravity = func_150ADA68() * profile->gravityRange + profile->gravity;
                kind = func_150ADA20();
                request.kind = (kind & 1) ? 19 : 20;
                request.lifetime = (u32)func_150ADA20() % (profile->lifetimeRange + 1) + profile->lifetime;
                yaw = func_150ADA20();
                pitch = func_150ADA20();
                func_15143794(yaw & 255, (pitch & 127) - 63, width, &offset);
                request.start.x = position.x + offset.x;
                request.start.y = position.y + offset.y;
                request.start.z = position.z + offset.z;
                request.end.x = request.start.x + direction.x;
                request.end.y = request.start.y + direction.y;
                request.end.z = request.start.z + direction.z;
                request.count = (u32)func_150ADA20() % (profile->countRange + 1) + profile->count;
                flags = ((func_150ADA20() & 1) ? 1 : 0) | 2;
                child = func_1513D2F0(&request, (s32)D_800A4AA0, 31, 34, 0, 26,
                        flags, 0, 0, sizeof(motion), owner[12], owner[1]);
                if (child) memcpy((u8 *)child + 272, &motion, sizeof(motion));
                profile->pending -= 1.0f;
            } while (profile->pending > 1.0f);
        }
    }
    if (profile->callback != -1) D_8008F8A8[profile->callback](owner);
    if ((profile->flags & 2) && *(s8 *)(owner + 44) >= 2) {
        KinematicVector *start, *end;
        s32 index;
        f32 length = profile->length;
        s32 tail = *(s8 *)(owner + 45);
        if (*(u16 *)(owner + 30) & 2) {
            start = (KinematicVector *)(owner + 16);
        } else {
            index = *(s8 *)(owner + 46) - 1;
            if (index < 0) index = owner[37] - 1;
            start = &points[index].position;
        }
        end = &points[tail].position;
        func_1508B20C((end->x + start->x) * 0.5f, (end->y + start->y) * 0.5f,
                       (end->z + start->z) * 0.5f, length * 0.5f);
    }
    return 1;
}
'''

def retail(rom, pc, size):
    offset = pc - 0x15000000 + 0x2D4B0
    return rom[offset:offset + size]


def presets(test, rom, uc, reg):
    """Replay each direct factory through its return, including child setup."""
    call = 0x0C000000 | ((0x151994B8 >> 2) & 0x3FFFFFF)
    code = rom[0x2D4B0:0x22ED64]
    found = tuple(0x15000000 + 4 * i for i, (w,) in enumerate(struct.iter_unpack('>I', code)) if w == call)
    constructor = 0x151994B8
    factories = (0x1506F1A8, 0x1506F54C, 0x15070898, 0x1519C9C4)
    sites = (0x1506F50C, 0x1506F8A8, 0x15070C00, 0x1519CD30)
    test.assertEqual(found, sites)
    for factory, site, fraction in zip(factories, sites, (0.392, 0.369, 0.307, 0.436)):
        cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
        cpu.mem_map(0, 0x200000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_map(0x10022000, 0x1000)
        end = site + (52 if factory == 0x1519C9C4 else 24)
        cpu.mem_write(factory, retail(rom, factory, end - factory))
        cpu.mem_write(0x1519BEB8, retail(rom, 0x1519BEB8, 0x1519C200 - 0x1519BEB8))
        cpu.reg_write(reg.UC_MIPS_REG_RA, 0x15001000)
        cpu.mem_write(constructor, retail(rom, constructor, 0x15199834 - constructor))
        cpu.mem_write(0x8A2A4, rom[0x22ED64:0x22ED64 + 0x22000])
        cpu.mem_write(0xD154C, struct.pack('>I', 0x15000))
        cpu.mem_write(0x16028, struct.pack('>I', 0x15000))
        cpu.mem_write(0x151D4, struct.pack('>I', 0x17000))
        cpu.mem_write(0x12098, struct.pack('>I', 0x13000))
        cpu.reg_write(reg.UC_MIPS_REG_SP, 0x70000)
        cpu.reg_write(reg.UC_MIPS_REG_A0, 0x16000)
        cpu.emu_start(factory, constructor, count=400)
        test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), constructor)
        arg = cpu.reg_read(reg.UC_MIPS_REG_A1)
        request = bytes(cpu.mem_read(arg, 284))
        # Supply a matrix transform stub and an allocated actor. Stop at memcpy
        # before sound initialization, setup callbacks and optional child creation.
        start = constructor
        for end, result in ((0x15145EA4, 0), (0x15147A80, 0x12000), (0x10022EC0, None)):
            cpu.emu_start(start, end, count=600)
            test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), end)
            if result is not None:
                cpu.reg_write(reg.UC_MIPS_REG_V0, result)
                start = cpu.reg_read(reg.UC_MIPS_REG_RA)
        test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_A0), 0x13000)
        test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_A2), 340)
        profile = bytes(cpu.mem_read(cpu.reg_read(reg.UC_MIPS_REG_A1), 340))
        test.assertEqual(profile[76:144], request[88:156])
        test.assertAlmostEqual(struct.unpack_from('>f', profile, 132)[0], fraction, places=6)
        test.assertEqual(struct.unpack_from('>I', request)[0], 15)
        # Continue after the payload copy. Run the retail setup callback,
        # child constructor and factory epilogue with external services stubbed.
        cpu.mem_write(0x13000, profile)
        cpu.mem_write(0x1503B, bytes(cpu.mem_read(0xA8A9C, 1)))
        cpu.mem_write(0xE0900, struct.pack('>I', 0x19000))
        cpu.mem_write(0x19014, b'\x7f')
        cpu.mem_write(0x16030, b'FACTORY!')
        cpu.reg_write(reg.UC_MIPS_REG_V0, 0x13000)
        start = cpu.reg_read(reg.UC_MIPS_REG_RA)

        def resume_until(pc, result):
            nonlocal start
            cpu.emu_start(start, pc, count=600)
            test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), pc)
            args = tuple(cpu.reg_read(reg.UC_MIPS_REG_A0 + j) for j in range(3))
            cpu.reg_write(reg.UC_MIPS_REG_V0, result)
            start = cpu.reg_read(reg.UC_MIPS_REG_RA)
            return args

        test.assertIn(profile[55], (0, 255))
        if profile[55] == 0:
            resume_until(0x1519BF8C, 0x1234)
        resume_until(0x151602C0, 0x18000)
        copies = [(0x18018, 32), (0x18038, 4)]
        if factory == 0x1519C9C4:
            copies.append((0x13158, 8))
        for dst, size in copies:
            out, src, n = resume_until(0x10022EC0, dst)
            test.assertEqual((out, n), (dst, size))
            cpu.mem_write(dst, bytes(cpu.mem_read(src, n)))
        cpu.emu_start(start, 0x15001000, count=200)
        test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), 0x15001000)
        test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_SP), 0x70000)
        test.assertEqual(cpu.mem_read(0x18038, 4), struct.pack('>I', 0x12000))
        test.assertEqual(cpu.mem_read(0x19014, 1)[0], 0 if profile[52] == 0 else 127)
        final = bytes(cpu.mem_read(0x13000, 340))
        expected = bytearray(profile)
        struct.pack_into('>H', expected, 304, 0x1234 if profile[55] == 0 else 0)
        struct.pack_into('>I', expected, 328, 0x18000)
        test.assertEqual(final, expected)
        if factory == 0x1519C9C4:
            test.assertEqual(cpu.mem_read(0x13158, 8), b'FACTORY!')
        # Keep the pre-service profile for the pinned update fixtures.
        yield request, profile


def triangle_hit(test, rom, uc, reg, distance):
    """Exercise the retail narrow phase for a ray directed at the x=0 plane."""
    cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
    cpu.mem_map(0, 0x100000)
    cpu.mem_map(0x150AC000, 0x2000)
    start = 0x150AC9C0
    cpu.mem_write(start, retail(rom, start, 0x150AD75C - start))
    cpu.mem_write(0xDBE3C, struct.pack('>3I', 0x10000, 0x11000, 0x12000))
    cpu.mem_write(0x10000, struct.pack('>3I', 0x13000, 0x13006, 0x1300C))
    cpu.mem_write(0x13000, struct.pack('>9h', 0, -16, -16, 0, 16, -16, 0, 0, 16))
    cpu.mem_write(0x11000, struct.pack('>4h', 0, -16, 0, 16))
    cpu.mem_write(0x12000, struct.pack('>2h', -16, 16))
    # Use the update's 15-argument ABI. Only x, dx and the four output
    # pointers are nonzero. New Unicorn registers and memory start at zero.
    cpu.reg_write(reg.UC_MIPS_REG_SP, 0x70000)
    cpu.reg_write(reg.UC_MIPS_REG_RA, 0x150AD800)
    cpu.reg_write(reg.UC_MIPS_REG_F12, struct.unpack('>I', struct.pack('>f', distance))[0])
    cpu.reg_write(reg.UC_MIPS_REG_A3, struct.unpack('>I', struct.pack('>f', -distance))[0])
    cpu.mem_write(0x70020, struct.pack('>4I', 0x14004, 0x14008, 0x1400C, 0x14000))
    cpu.mem_write(0x14000, b'X' * 16)

    def run(begin, end):
        cpu.emu_start(begin, end, count=400)
        test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), end)

    # Skip the external service and substitute one triangle for scene traversal.
    run(start, 0x1510F800)
    cpu.hook_add(uc.UC_HOOK_CODE, lambda machine, *_: machine.emu_stop(),
                 begin=0x150ACB48, end=0x150ACB48)
    cpu.emu_start(cpu.reg_read(reg.UC_MIPS_REG_RA), 0x150AD800, count=400)
    test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), 0x150ACB48)
    cpu.reg_write(reg.UC_MIPS_REG_T2, 0)
    cpu.reg_write(reg.UC_MIPS_REG_RA, 0x150AD1CC)
    run(0x150AD364, 0x150AD1CC)
    test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_S0), 1)
    run(0x150AD1CC, 0x150AD800)
    test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_SP), 0x70000)
    test.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_V0), 1)
    hit = bytes(cpu.mem_read(0x14000, 16))
    test.assertEqual(struct.unpack('>4f', hit), (distance, 0, 0, 0))
    return hit


class TrailUpdateStudy(unittest.TestCase):
    def test_owner(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_actor_state_tick_integration import same_functions, elf_slot_offset
        from tools.pad_generated_object import parse_object

        elf = (CONKER / 'build/conker.us.elf').read_bytes()
        rom = (CONKER / 'conker.us.bin').read_bytes()
        for pc, expected in ((CALLER, retail(rom, CALLER, 400)),
                             (0x8008A284, struct.pack('>I', ENTRY))):
            start = elf_slot_offset(elf, pc, len(expected))
            self.assertEqual(elf[start:start + len(expected)], expected)
        OUT.mkdir(exist_ok=True)
        source = (CONKER / 'src/game/generated_1C2C60.c').read_text()
        stub = 's32 func_1519A9A4() {\n    return 0;\n}'
        self.assertEqual(source.count(stub), 1)
        control, _ = compile_owner(ROOT, OUT, source, 'control')
        source = source.replace('u8 retained1C[4];', 'f32 length;')
        obj, _ = compile_owner(ROOT, OUT, source.replace(stub, CANDIDATE), 'trial')
        name = 'func_1519A9A4'
        text, functions, relocs = parse_object(obj)
        self.assertEqual(same_functions(control, obj, (name,)), 68)
        start = functions[name]['value']
        size = functions[name]['size']
        self.assertEqual(size, 709 * 4)
        body = bytearray(text[start:start + size])
        for offset, refs in relocs.items():
            if start <= offset < start + size:
                ((kind, symbol),) = refs
                addr = 0x10022EC0 if symbol == 'memcpy' else int(symbol.split('_')[1], 16)
                add = {'R_MIPS_HI16': (addr + 32768) >> 16, 'R_MIPS_LO16': addr & 65535,
                       'R_MIPS_26': (addr >> 2) & 0x3FFFFFF}[kind]
                word, = struct.unpack_from('>I', body, offset - start)
                struct.pack_into('>I', body, offset - start, word + add)
        self.assertEqual(hashlib.sha256(body).hexdigest(), BOUND)
        target = retail(rom, ENTRY, 709 * 4)
        self.assertEqual(sum(body[i:i+4] == target[i:i+4] for i in range(0, size, 4)), 313)
        for code in (body, target):
            self.assertEqual(code[:4], bytes.fromhex('27bdfdf0'))

        def calls(code):
            return [word for word, in struct.iter_unpack('>I', code) if word >> 26 == 3]

        self.assertEqual(calls(body), calls(target))
        self.assertEqual(body[644*4:645*4], target[644*4:645*4])
        retail_sites = [i for i, (word,) in enumerate(struct.iter_unpack('>I', target)) if word >> 26 == 3]
        self.assertEqual(len(retail_sites), 19)
        for i, site in enumerate(retail_sites):
            pos = site + int(5 <= i < 16)
            self.assertEqual(body[pos*4:pos*4+4], target[site*4:site*4+4])

        # Both clipping exits must run the same two operations, including
        # the taken-only delay slot of bc1fl. The other exit falls through.
        trial = struct.unpack('>709I', body)
        original = struct.unpack('>709I', target)
        self.assertEqual(trial[127:133], original[127:133])
        self.assertEqual(trial[135:137], original[135:137])
        self.assertEqual(trial[138:145], original[138:145])
        self.assertEqual(trial[146:171], original[146:171])
        self.assertEqual(trial[172:180], original[172:180])
        self.assertEqual(trial[182:190], original[182:190])
        for site, shift in ((133, 16), (134, 16), (145, 11)):
            self.assertEqual(trial[site], original[site] ^ ((16 ^ 12) << shift))
        # bnel compares the same registers in reverse order.
        self.assertEqual(trial[171], original[171] ^ ((13 ^ 2) * ((1 << 21) + (1 << 16))))
        for start in (137, 180):
            self.assertEqual((trial[start], trial[181]), (original[181], original[start]))

        # Unsigned alpha conversion through FCSR restore. Both streams use
        # identical relative branches. Only the input and scratch FPRs differ.
        for site in range(219, 250):
            word, = struct.unpack_from('>I', target, site * 4)
            if site in (222, 230):
                word ^= (8 ^ 4) << 11
            if site in (222, 230, 233):
                word ^= (4 ^ 6) << 6
            if site in (228, 233, 239, 245):
                word ^= (4 ^ 6) << 11
            if site == 230:
                word ^= (4 ^ 6) << 16
            self.assertEqual(struct.unpack_from('>I', body, (site + 2) * 4)[0], word, site)
        (OUT / 'bound.bin').write_bytes(body)

    def test_z_dispatch(self):
        try:
            import unicorn as uc
            from unicorn import mips_const as reg
        except ImportError:
            self.skipTest('Requires Unicorn MIPS')
        rom = (CONKER / 'conker.us.bin').read_bytes()
        trial = (OUT / 'bound.bin').read_bytes()
        self.assertEqual(hashlib.sha256(trial).hexdigest(), BOUND)
        self.assertEqual(rom[0x22ED44:0x22ED48], struct.pack('>I', ENTRY))
        actor, profile, points, origin, child = 0x12000, 0x13000, 0x14000, 0x15000, 0x18000
        profiles = list(presets(self, rom, uc, reg))
        callbacks = (0x1519C948, 0x1519C970, 0x1519C998)
        self.assertEqual(struct.unpack_from('>3I', rom, 0x22ED64 + 0x8F8A8 - 0x8A2A4), callbacks)
        cleanup = 0x1516972C
        helpers = (0x150AC9C0, 0x15143E64, 0x15144528, 0x150ADA68, 0x150ADA20,
                   0x15143794, 0x1513D2F0, 0x10022EC0, *callbacks, 0x1508B20C, cleanup)
        coverage = set()

        fixtures = bytearray()

        def simulate(body, force_miss=False, trace=None):
            probe = force_miss or trace is not None
            if trace is not None:
                hit = triangle_hit(self, rom, uc, reg, trace)
            cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x200000)
            cpu.mem_map(0x15000000, 0x200000)
            cpu.mem_map(0x10022000, 0x1000)
            cpu.mem_write(CALLER, retail(rom, CALLER, 400))
            cpu.mem_write(ENTRY, bytes(body))
            cpu.mem_write(0x8A284, struct.pack('>I', ENTRY))
            for addr, size in ((0x8F8A8, 12), (0xA8AE8, 12)):
                off = 0x22ED64 + addr - 0x8A2A4
                cpu.mem_write(addr, rom[off:off + size])
            cpu.mem_write(0xBE9A4, struct.pack('>f', 0.5))

            def read(addr, n):
                return bytes(cpu.mem_read(addr, n))

            def fp(n):
                return cpu.reg_read(reg.UC_MIPS_REG_F0 + n) & 0xffffffff

            def value(u):
                return struct.unpack('>f', struct.pack('>I', u))[0]

            # Track the update frame independently of the initial poison.
            # Helpers read request and motion through the Python API, so
            # those input spans also need explicit initialization checks.
            written = set()

            # Memory hooks raised a guest exception on the Windows runner.
            # Observe sb, sh, sw and swc1 at their instruction addresses.
            words = struct.unpack('>709I', body)
            widths = {40: 1, 41: 2, 43: 4, 57: 4}

            def store(machine, pc, size, user):
                word = words[(pc - ENTRY) // 4]
                base = cpu.reg_read(reg.UC_MIPS_REG_0 + ((word >> 21) & 31))
                addr = base + (word & 65535) - ((word & 32768) << 1)
                if 0x6FC00 <= addr < 0x70000:
                    written.update(range(addr, addr + widths[word >> 26]))

            for index, word in enumerate(words):
                if word >> 26 in widths:
                    pc = ENTRY + index * 4
                    cpu.hook_add(uc.UC_HOOK_CODE, store, begin=pc, end=pc)

            def helper(machine, pc, size, user):
                nonlocal serial, children
                coverage.add(pc)
                a, b, c, d = [cpu.reg_read(reg.UC_MIPS_REG_A0 + j) for j in range(4)]
                sp = cpu.reg_read(reg.UC_MIPS_REG_SP)
                result = 0
                f = None
                if pc == 0x150AC9C0:
                    stack = struct.unpack('>11I', read(sp + 16, 44))
                    self.assertEqual(stack[2:4] + stack[8:], (0, 0, 0, 0, 0))
                    args = (fp(12), fp(14), c, d, *stack[:2])
                    for ptr in stack[4:8]:
                        self.assertTrue(sp + 128 <= ptr <= sp + 524)
                        cpu.mem_write(ptr, struct.pack('>f', 14.0 + i % 16))
                    if trace is not None:
                        self.assertEqual(tuple(map(value, args)), (trace, 0, 0, -trace, 0, 0))
                        for j, ptr in enumerate(stack[4:7], 1):
                            cpu.mem_write(ptr, hit[4*j:4*j+4])
                        cpu.mem_write(stack[7], hit[:4])
                    result = i % 3 != 0
                elif pc == 0x15143E64:
                    args = struct.unpack('>3f', read(a, 12))
                    f = math.sqrt(sum(x * x for x in args))
                    coverage.add(("zero_segment", f == 0))
                elif pc == 0x15144528:
                    args = (fp(12), fp(14), c)
                    self.assertEqual((value(args[1]), value(c)), (16383.0, -16384.0))
                    f = (value(args[0]) + 16384.0) % 32768.0 - 16384.0
                elif pc in (0x150ADA68, 0x150ADA20):
                    site = (cpu.reg_read(reg.UC_MIPS_REG_RA) - ENTRY) // 4 - 2
                    if site == 320:
                        # Exclude earlier trace, clipping and wrap temporaries.
                        written.clear()
                    if site == 482 + int(body is trial):
                        if trace is not None:
                            self.assertEqual(read(profile + 332, 4), struct.pack('>f', trace))
                            self.assertEqual(read(profile + 132, 4), bytes.fromhex('3edf3b65'))
                            self.assertEqual(read(actor + 44, 1), b'\x03')
                            tail_index = read(actor + 45, 1)[0]
                            retained = read(points + 40 * tail_index + 28, 4)
                            self.assertEqual(retained, struct.pack('>f', 0 if trace < 2**-15 else trace))
                        for offset in (220, 236):
                            self.assertTrue(written.issuperset(range(sp + offset, sp + offset + 12)),
                                            f'unwritten interpolation vector at sp+{offset}')
                        coverage.add(('interpolated', body is trial))
                    if site == 597 + int(body is trial):
                        # Each allocator call must set all eight stack arguments.
                        written.difference_update(range(sp + 16, sp + 48))
                    serial += 1
                    args = (serial,)
                    result = ((i + 5) * 1664525 + serial * 1013904223) & 0xffffffff
                    if pc == 0x150ADA68:
                        f = (result & 1023) / 1024.0
                elif pc == 0x15143794:
                    args = (a, b, c)
                    cpu.mem_write(d, struct.pack('>3f', value(c), a * 0.25, (b & 127) * 0.5))
                elif pc == 0x1513D2F0:
                    self.assertEqual(a, sp + 308)
                    self.assertTrue(written.issuperset(range(sp + 16, sp + 48)))
                    self.assertTrue(written.issuperset(range(a, a + 6)))
                    self.assertTrue(written.issuperset(range(a + 8, a + 76)))
                    if body is trial:
                        self.assertTrue(written.issuperset(range(sp + 128, sp + 132)))
                        self.assertEqual(read(sp + 128, 4), struct.pack('>I', b))
                    tail = struct.unpack('>8I', read(sp + 16, 32))
                    self.assertEqual((b, c, d, *tail[:2], *tail[3:]), (0x800A4AA0, 31, 34, 0, 26, 0, 0, 44, 7, 9))
                    self.assertIn(tail[2], (2, 3))
                    # Request bytes 6 and 7 are unused alignment.
                    args = (tail, read(a, 6), read(a + 8, 68))
                    children += 1
                    self.assertLessEqual(children, 12)
                    result = child + children * 512 if (i + children) % 3 else 0
                    coverage.add(('allocated', bool(result)))
                elif pc == 0x10022EC0:
                    self.assertEqual((a, c), (child + children * 512 + 272, 44))
                    self.assertEqual(b, sp + 264)
                    self.assertTrue(written.issuperset(range(b, b + c)))
                    args = (a, read(b, c))
                    cpu.mem_write(a, args[1])
                    result = a
                elif pc == 0x1508B20C:
                    args = (fp(12), fp(14), c, d)
                else:
                    self.assertEqual(pc, callback)
                    self.assertEqual(a, actor)
                    args = (a,)
                    if i % 4 == 0:
                        cpu.mem_write(profile + 336, bytes([2]))
                if body is not trial and not probe:
                    fixtures.extend(struct.pack('<I', pc))
                    if pc == 0x15143E64:
                        fixtures.extend(struct.pack('<4f', *args, f))
                    elif pc == 0x15144528:
                        fixtures.extend(struct.pack('<3If', *args, f))
                    elif pc == 0x1513D2F0:
                        fixtures.extend(struct.pack('<8I', *args[0]))
                        fixtures.extend(args[1] + bytes(2) + args[2])
                    elif pc == 0x10022EC0:
                        fixtures.extend(args[1])
                    elif pc in (0x150AC9C0, 0x15143794, 0x1508B20C):
                        fixtures.extend(struct.pack('<' + 'I' * len(args), *args))
                calls.append((pc, args))
                # Treat helper calls as clobbering volatile registers.
                for j in (*range(1, 16), 24, 25):
                    cpu.reg_write(reg.UC_MIPS_REG_0 + j, 0xA1000000 + j)
                for j in range(20):
                    cpu.reg_write(reg.UC_MIPS_REG_F0 + j, 0x41800000 + j)
                cpu.reg_write(reg.UC_MIPS_REG_V0, int(result))
                if f is not None:
                    cpu.reg_write(reg.UC_MIPS_REG_F0, struct.unpack('>I', struct.pack('>f', f))[0])
                cpu.reg_write(reg.UC_MIPS_REG_PC, cpu.reg_read(reg.UC_MIPS_REG_RA))

            for pc in helpers:
                cpu.hook_add(uc.UC_HOOK_CODE, helper, begin=pc, end=pc)
            cases = (323,) if trace is not None else (2,) if force_miss else range(512)
            for i in cases:
                preset = (i - 320) % 4 if i >= 320 else None
                calls, serial, children = [], 0, 0
                capacity = 4 + i % 6
                count = i % 3 if i % 11 == 0 else capacity - i % 2
                if preset is not None:
                    capacity = 15
                    count = 15 - (i // 4) % 4
                head, live = i // 3 % capacity, i // 5 % 2
                obj, desc = bytearray(160), bytearray(340)
                obj[1], obj[12] = 9, 7
                obj[37], obj[44], obj[45], obj[46] = capacity, count, (head - count) % capacity, head
                struct.pack_into('>H', obj, 30, 16 | (2 * live))
                struct.pack_into('>3f', obj, 16, -1.5, 3.0, 4.5)
                struct.pack_into('>II', obj, 148, points, profile)
                struct.pack_into('>I', desc, 0, origin)
                struct.pack_into('>f', desc, 40, (19.0, 32.0, 55.0, 300.0)[i % 4])
                desc[53], desc[58] = (0 if i % 3 else 255), 231
                struct.pack_into('>3f', desc, 60, 0.375, -3.5, 13.0)
                struct.pack_into('>2f2h', desc, 76, 0.25, 0.5, 14, 5)
                struct.pack_into('>10f2hf2B2xf', desc, 88, 4, 5, 1, 2, 0.5, 0.25, -1, 3, 0.75, 0.5,
                                 7, -9, (i % 5) * 0.25, 3, 9, 2.75)
                struct.pack_into('>f', desc, 308, (i % 4) * 0.75)
                struct.pack_into('>2f', desc, 320, 231.0, 16380.0)
                desc[336] = (0, 2, 4, 6, 32, 48, 52)[i % 7]
                if preset is not None:
                    desc[:] = profiles[preset][1]
                    struct.pack_into('>f', desc, 308, (0.0, 1.25, 2.5)[(i // 8) % 3])
                if force_miss:
                    struct.pack_into('>f', desc, 132, 2.0)
                callback = callbacks[desc[53]] if desc[53] != 255 else None
                cpu.mem_write(actor, bytes(obj))
                cpu.mem_write(profile, bytes(desc))
                cpu.mem_write(origin + 20, struct.pack('>3f', 13.0, 16.0, -23.0))
                if trace is not None:
                    # The update adds 48 to the source height.
                    cpu.mem_write(origin + 20, struct.pack('>3f', trace, -48, 0))
                for j in range(capacity):
                    age = (head - j - 1) % capacity
                    # Duplicate adjacent samples without collapsing the whole strip.
                    x = (1 if i % 9 == 0 and count >= 4 and age == 1 else age + 1) * 8.0
                    if preset is not None:
                        limit = struct.unpack_from('>f', desc, 40)[0]
                        x = (age + 1) * limit / (6 + (i // 4) % 11)
                    if trace is not None:
                        # Repeated newest positions, then an exactly 1024-unit segment.
                        cpu.mem_write(points + j * 40, struct.pack('>8fB3xf',
                            0 if age < 2 else 1024, 0, 0, 0, 0, 0, 1, 0, 127, 0))
                        continue
                    cpu.mem_write(points + j * 40, struct.pack('>8fB3xf', x, -x * 0.25, x * 0.5,
                                                               j + 1, j - 3, j * 2, j + 1, 0, 127, 0))
                if body is not trial and not probe:
                    fixtures.extend(bytes(obj) + bytes(desc) + read(points, capacity * 40))
                cpu.mem_write(child, b'X' * 6656)
                cpu.mem_write(0x6FC00, (b'\xA5' if body is trial else b'\x5A') * 1024)
                cpu.reg_write(reg.UC_MIPS_REG_SP, 0x70000)
                cpu.reg_write(reg.UC_MIPS_REG_RA, 0x15001000)
                saved = [reg.UC_MIPS_REG_0 + j for j in (*range(16, 24), 28, 30)]
                saved += [reg.UC_MIPS_REG_F0 + j for j in range(20, 32)]
                for j, register in enumerate(saved):
                    cpu.reg_write(register, 0x42200000 + j)
                before = [cpu.reg_read(register) for register in saved]
                cpu.reg_write(reg.UC_MIPS_REG_A0, actor)
                written.clear()
                cpu.emu_start(CALLER, 0x15001000, count=30000)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), 0x15001000, i)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_SP), 0x70000)
                self.assertEqual([cpu.reg_read(register) for register in saved], before)
                # Verify the post-callback count and flag gates independently.
                final_count = read(actor + 44, 1)[0]
                self.assertLessEqual(final_count, count)
                sequence = [pc for pc, _ in calls]
                self.assertEqual(sequence.count(0x150AC9C0), int(bool(desc[336] & 4) and count >= 2))
                self.assertEqual(sequence.count(0x15144528), final_count + 1 if final_count >= 2 else 0)
                self.assertEqual(sequence.count(0x1508B20C),
                                 int(bool(read(profile + 336, 1)[0] & 2) and final_count >= 2))
                self.assertEqual(sequence.count(0x150ADA20), 6 * children)
                self.assertEqual(sequence.count(0x10022EC0), sum((i + j) % 3 != 0 for j in range(1, children + 1)))
                if children:
                    # Recompute the selection scan with single precision rounding.
                    def single(x):
                        return struct.unpack('>f', struct.pack('>f', x))[0]
                    length = struct.unpack('>f', read(profile + 332, 4))[0]
                    fraction = struct.unpack_from('>f', desc, 132)[0]
                    target = single(length * fraction)
                    distance = 0.0
                    for age in range(final_count):
                        offset = (head - age - 1) % capacity * 40
                        segment = struct.unpack('>f', read(points + offset + 28, 4))[0]
                        distance = single(distance + segment)
                        if distance >= target:
                            break
                    self.assertGreaterEqual(distance, target, (i, preset, length, fraction))
                    coverage.add(('emitted', preset, live))
                coverage.add(('children', min(children, 2)))
                coverage.add(('clipped', read(actor + 44, 1)[0] < count))
                if count >= 2:
                    self.assertIn(0x15143E64, [pc for pc, _ in calls])
                self.assertEqual(sum(pc == callback for pc, _ in calls), int(callback is not None))
                if body is not trial and not probe:
                    fixtures.extend(read(actor, 160) + read(profile, 340) + read(points, capacity * 40))
                yield calls, read(actor, 160), read(profile, 340), read(points, capacity * 40), read(child, 6656)

        for i, (original, candidate) in enumerate(zip(simulate(retail(rom, ENTRY, 709 * 4)), simulate(trial))):
            for index, (left, right) in enumerate(zip(original, candidate)):
                self.assertEqual(left, right, (i, index))
        self.assertTrue({('interpolated', False), ('interpolated', True)} <= coverage)
        self.assertTrue({('children', n) for n in range(3)} <= coverage)
        self.assertTrue({('clipped', False), ('clipped', True)} <= coverage)
        self.assertIn(("zero_segment", True), coverage)
        for preset in range(4):
            for live in (0, 1):
                self.assertIn(('emitted', preset, live), coverage)
        self.assertTrue(set(helpers[:-1]) <= coverage)
        self.assertTrue({('allocated', False), ('allocated', True)} <= coverage)
        self.assertEqual(hashlib.sha256(fixtures).hexdigest(), FIXTURE_SHA256)
        # A target twice the available length deliberately violates the
        # four presets' range. Stop before any uninitialized vector is used.
        for body in (retail(rom, ENTRY, 709 * 4), trial):
            with self.assertRaisesRegex(AssertionError, 'unwritten interpolation vector at sp[+]220'):
                next(simulate(body, force_miss=True))
            # The fourth preset can also miss with a tiny triangle hit.
            # At 1024 the gap to the preceding binary32 number is 2**-14.
            with self.assertRaisesRegex(AssertionError, 'unwritten interpolation vector at sp[+]220'):
                next(simulate(body, trace=2.0 ** -16))
        positive = [next(simulate(body, trace=2.0 ** -14)) for body in (retail(rom, ENTRY, 709 * 4), trial)]
        self.assertEqual(*positive)
        self.assertIn(0x1513D2F0, [pc for pc, args in positive[0][0]])
        (OUT / 'trail-fixtures.bin').write_bytes(fixtures)
