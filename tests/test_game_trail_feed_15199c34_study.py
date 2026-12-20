"""Trail feed regression. Run test_owner under WSL before guest-only runs."""
import hashlib
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[2]
CONKER = ROOT / 'conker'
OUT = CONKER / 'build/game-trail-feed-15199C34-study'
ENTRY = 0x15199C34
CALLER = 0x15147740
BOUND = '182a0a4c6e9ae298dade91ae10d42805e9ca077275547044c7f967c13fe68367'
CANDIDATE = r'''
typedef struct {
    u8 *source;
    u8 identity, matrix, pad06[2];
    KinematicVector local, localEnd;
    f32 acceleration, rate, limit, width, growth;
    u8 gap34[6], opacity, gap3B[85];
    KinematicVector localBurst;
    f32 burstRate, burstRange;
    s32 count, countRange;
    s16 lifetime, lifetimeRange;
    f32 gravity, gravityRange, speed, speedRange, spread, threshold, thresholdRange;
    s16 alpha, alphaRange, fieldD0, fieldD2;
    KinematicVector localSprite;
    f32 spriteRate, spriteRange;
    s16 duration, durationRange, fade, fadeRange;
    f32 size, sizeRange, launch, launchRange, radius, drag, dragRange;
    s16 field10C, field10E;
    KinematicVector previous, previousEnd;
    f32 elapsed, pending, field130, field134, bursts, sprites, field140, textureU;
    u8 gap148[8], flags;
    s8 timer;
    s16 countdown;
} TrailFeed15199C34;

typedef struct {
    f32 gravity;
    KinematicVector velocity;
    f32 threshold, field14;
    u8 flags, kind, channel, alpha;
    s16 field1C, field1E;
} BurstMotion15199C34;

typedef struct {
    u32 flags, settings;
    s16 code, duration;
    s32 field0C, field10;
    u8 color[7], fade, field1C, palette;
    s16 field1E, field20, field22;
    f32 scale, sizeX, sizeY;
    KinematicVector position, rotation, velocity;
    f32 drag;
    s32 mode, field5C;
    u8 field60, field61;
    s8 field62, field63, field64, field65;
    u8 gap66[2];
    s16 field68;
    u8 gap6A[2];
    f32 coefficient;
} TrailSprite15199C34;

extern f32 D_800A8AE0, D_800A8AE4;
void func_15145740(u8 *, KinematicVector *, KinematicVector *, KinematicVector *, f32);
s32 func_15146078(KinematicVector *, KinematicVector *, KinematicVector *);
void func_15143874(s16, f32, f32 *, f32 *);
u8 *func_15130280(void *, u8, void *, s32, u8, s32);
u8 *func_151D8868(u8 *, s32, u8, s32);

/* Second timer selector 12 feeds the trail ring from an attached actor. */
s32 func_15199C34(u8 *owner) {
    u8 *savedOwner = owner;
    RingPoint15199A10 *points;
    TrailFeed15199C34 *feed = *(TrailFeed15199C34 **)(savedOwner + 152);
    KinematicVector start, end, burst, sprite;
    u8 *actor;
    struct17 *inputs[4], *outputs[4];
    points = *(RingPoint15199A10 **)(savedOwner + 148);
    actor = feed->source;
    if (!*(s32 *)actor || feed->identity != actor[59]) return 0;
    if ((actor[116] & 15) == 15) feed->flags |= 16;
    else feed->flags &= ~16;
    if (*(u8 **)(actor + 468)) {
        inputs[0] = (struct17 *)&feed->local;
        inputs[1] = (struct17 *)&feed->localEnd;
        inputs[2] = (struct17 *)&feed->localBurst;
        inputs[3] = (struct17 *)&feed->localSprite;
        outputs[0] = (struct17 *)&start;
        outputs[1] = (struct17 *)&end;
        outputs[2] = (struct17 *)&burst;
        outputs[3] = (struct17 *)&sprite;
        func_15145EA4(inputs, outputs, *(u8 **)(actor + 468) + feed->matrix * 64, 4);
        feed->flags &= ~1;
    } else {
        KinematicVector forward, side;
        f32 length;
        func_15145740(actor, &forward, &side, NULL, 0.0f);
        length = D_800A8AE0;
        start.x = *(f32 *)(actor + 20);
        start.y = *(f32 *)(actor + 24) + 33.0f;
        start.z = *(f32 *)(actor + 28);
        end.x = forward.x * length + start.x;
        end.y = forward.y * length + start.y;
        end.z = forward.z * length + start.z;
        feed->flags |= 1;
    }
    *(KinematicVector *)(savedOwner + 16) = start;
    feed->pending += feed->rate * D_800BE9A4;
    if (feed->pending > 1) {
        f32 elapsed, step, inverse;
        KinematicVector delta, endDelta, current, currentEnd, advance, endAdvance;
        RingPoint15199A10 *point;
        inverse = 1 / feed->pending;
        elapsed = feed->elapsed + D_800BE9A4;
        step = elapsed * inverse;
        current = feed->previous;
        currentEnd = feed->previousEnd;
        delta.x = start.x - feed->previous.x;
        delta.y = start.y - feed->previous.y;
        delta.z = start.z - feed->previous.z;
        endDelta.x = end.x - feed->previousEnd.x;
        endDelta.y = end.y - feed->previousEnd.y;
        endDelta.z = end.z - feed->previousEnd.z;
        advance.x = delta.x * inverse;
        advance.y = delta.y * inverse;
        advance.z = delta.z * inverse;
        endAdvance.x = endDelta.x * inverse;
        endAdvance.y = endDelta.y * inverse;
        endAdvance.z = endDelta.z * inverse;
        do {
            point = &points[*(s8 *)(savedOwner + 46)];
            point->position = current;
            point->velocity.x = currentEnd.x - current.x;
            point->velocity.y = currentEnd.y - current.y;
            point->velocity.z = currentEnd.z - current.z;
            point->width = feed->width;
            point->length = 0.0f;
            point->opacity = feed->opacity;
            point->textureU = feed->textureU;
            func_1519BE1C(&point->position, &point->velocity, feed->acceleration, elapsed);
            point->width += feed->growth * elapsed;
            if (++*(s8 *)(savedOwner + 46) == savedOwner[37]) savedOwner[46] = 0;
            ++*(s8 *)(savedOwner + 44);
            if (*(s8 *)(savedOwner + 45) == *(s8 *)(savedOwner + 46)) {
                if (++*(s8 *)(savedOwner + 45) == savedOwner[37]) savedOwner[45] = 0;
                --*(s8 *)(savedOwner + 44);
            }
            current.x += advance.x;
            current.y += advance.y;
            current.z += advance.z;
            currentEnd.x += endAdvance.x;
            currentEnd.y += endAdvance.y;
            currentEnd.z += endAdvance.z;
            elapsed -= step;
            feed->pending -= 1.0f;
        } while (feed->pending > 1.0f);
        feed->previous = current;
        feed->previousEnd = currentEnd;
        feed->elapsed = elapsed;
    }
    if (*(u8 **)(actor + 468) && (actor[116] & 15) != 15) {
        feed->bursts += (feed->burstRate + func_150ADA68() * feed->burstRange) * D_800BE9A4;
        if (feed->bursts > 1.0f) {
            EffectRequest15196438 request;
            BurstMotion15199C34 motion;
            ChildRender15198D88 render;
            KinematicVector direction, side, up;
            f32 v, u, speed;
            s32 angle;
            render.field00 = 0;
            render.field04 = 0x200005;
            render.flags = 0x1F0600;
            render.field0C = 3;
            render.field10 = 34;
            render.field14 = 128;
            render.field18 = 32;
            render.field1C = 0;
            render.field1D = 7;
            request.flags = 21;
            request.kind = 1;
            request.gap14 = -1;
            motion.flags = 104;
            motion.kind = 10;
            motion.channel = 255;
            motion.field14 = D_800A8AE4;
            motion.field1C = feed->fieldD0;
            motion.field1E = feed->fieldD2;
            do {
                request.count = (u32)func_150ADA20() % (feed->countRange + 1) + feed->count;
                request.lifetime = (u32)func_150ADA20() % (feed->lifetimeRange + 1) + feed->lifetime;
                motion.gravity = func_150ADA68() * feed->gravityRange + feed->gravity;
                request.point = *(EffectPoint15196438 *)&start;
                direction = burst;
                direction.x -= request.point.axis[0];
                direction.y -= request.point.axis[1];
                direction.z -= request.point.axis[2];
                if (func_15146078(&direction, &side, &up)) {
                    speed = func_150ADA68() * feed->speedRange + feed->speed;
                    angle = func_150ADA20();
                    func_15143874(angle & 255, func_150ADA68() * feed->spread, &u, &v);
                    motion.velocity.x = (side.x * u + up.x * v + direction.x) * speed;
                    motion.velocity.y = (side.y * u + up.y * v + direction.y) * speed;
                    motion.velocity.z = (side.z * u + up.z * v + direction.z) * speed;
                    motion.threshold = func_150ADA68() * feed->thresholdRange + feed->threshold;
                    motion.alpha = func_150ADA68() * feed->alphaRange + feed->alpha;
                    func_15147DA0(&request, &motion, 0, 1, 0, 0, 0, 0, 0, 0, 0,
                                  &render, 0, savedOwner[12], savedOwner[1]);
                }
                feed->bursts -= 1.0f;
            } while (feed->bursts > 1.0f);
        }
    }
    if (*(u8 **)(actor + 468) && (actor[116] & 15) != 15) {
        feed->sprites += (feed->spriteRate + func_150ADA68() * feed->spriteRange) * D_800BE9A4;
        if (feed->sprites > 1.0f) {
            TrailSprite15199C34 packet;
            KinematicVector direction, side, up;
            f32 v, u, speed;
            s32 angle;
            packet.palette = 40;
            packet.code = 0x2203;
            packet.settings = 0x1F0600;
            packet.flags = 0x200005;
            packet.field0C = packet.field10 = 0;
            packet.color[0] = 255;
            packet.color[1] = 255;
            packet.color[2] = 255;
            packet.color[3] = 255;
            packet.color[4] = 255;
            packet.color[5] = 255;
            packet.color[6] = 255;
            packet.position = start;
            packet.rotation.x = 0.0f;
            packet.rotation.y = 0.0f;
            packet.rotation.z = 0.0f;
            packet.field1E = feed->field10C;
            packet.field20 = feed->field10E;
            packet.field22 = 1;
            packet.scale = 1.0f;
            packet.mode = 0xC207;
            packet.field60 = 6;
            packet.field61 = 8;
            packet.field62 = packet.field63 = packet.field64 = -1;
            packet.field65 = 0;
            do {
                packet.duration = (u32)func_150ADA20() % (feed->durationRange + 1) + feed->duration;
                packet.fade = (u32)func_150ADA20() % (feed->fadeRange + 1) + feed->fade;
                packet.sizeX = packet.sizeY = func_150ADA68() * feed->sizeRange + feed->size;
                direction = sprite;
                direction.x -= packet.position.x;
                direction.y -= packet.position.y;
                direction.z -= packet.position.z;
                if (func_15146078(&direction, &side, &up)) {
                    speed = func_150ADA68() * feed->launchRange + feed->launch;
                    angle = func_150ADA20();
                    func_15143874(angle & 255, func_150ADA68() * feed->radius, &u, &v);
                    packet.velocity.x = (side.x * u + up.x * v + direction.x) * speed;
                    packet.velocity.y = (side.y * u + up.y * v + direction.y) * speed;
                    packet.velocity.z = (side.z * u + up.z * v + direction.z) * speed;
                    packet.drag = func_150ADA68() * feed->dragRange + feed->drag;
                    func_15130280(&packet, 1, NULL, 0, savedOwner[12], savedOwner[1]);
                }
                feed->sprites -= 1.0f;
            } while (feed->sprites > 1.0f);
        }
    }
    feed->timer += D_800BE9E4;
    if (feed->timer > 60) {
        if (feed->source && *(u8 **)(feed->source + 796)) {
            ++*(s16 *)(*(u8 **)(feed->source + 796) + 426);
        }
        feed->timer = 0;
    }
    if ((feed->flags & 8) && *(u8 **)(actor + 792)) {
        feed->countdown -= D_800BE9E4;
        if (feed->countdown < 0) {
            struct { u8 type, pad; s16 duration; u8 intensity, mask, index, reserved; } event;
            event.type = 1;
            event.duration = (u32)func_150ADA20() % 21 + 20;
            event.mask = 1 << (*(u8 **)(actor + 792))[573];
            event.intensity = (u32)func_150ADA20() % 7 + 2;
            event.index = 255;
            func_151D8868((u8 *)&event, 0, savedOwner[12], savedOwner[1]);
            feed->countdown = (u32)func_150ADA20() % 21 + 120;
        }
    }
    return 1;
}
'''


def retail(rom, pc, size):
    offset = pc - 0x15000000 + 0x2D4B0
    return rom[offset:offset + size]


class TrailFeedStudy(unittest.TestCase):
    def test_owner(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_actor_state_tick_integration import same_functions, elf_slot_offset
        from tools.pad_generated_object import parse_object

        elf = (CONKER / 'build/conker.us.elf').read_bytes()
        rom = (CONKER / 'conker.us.bin').read_bytes()
        for pc, expected in ((CALLER, retail(rom, CALLER, 400)),
                             (0x8008A26C, struct.pack('>I', ENTRY))):
            start = elf_slot_offset(elf, pc, len(expected))
            self.assertEqual(elf[start:start + len(expected)], expected)
        OUT.mkdir(exist_ok=True)
        source = (CONKER / 'src/game/generated_1C2C60.c').read_text()
        stub = 's32 func_15199C34() {\n    return 0;\n}'
        self.assertEqual(source.count(stub), 1)
        control, _ = compile_owner(ROOT, OUT, source, 'control')
        source = source.replace(stub, CANDIDATE)
        obj, _ = compile_owner(ROOT, OUT, source, 'trial')
        name = 'func_15199C34'
        text, functions, relocs = parse_object(obj)
        self.assertEqual(same_functions(control, obj, (name,)), 68)
        start = functions[name]['value']
        size = functions[name]['size']
        self.assertEqual(size, 860 * 4)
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
        target = retail(rom, ENTRY, 860 * 4)
        self.assertEqual(sum(body[i:i+4] == target[i:i+4] for i in range(0, size, 4)), 336)
        for code in (body, target):
            self.assertEqual(code[:4], bytes.fromhex('27bdfd50'))

        def calls(code):
            return [(i, w) for i, (w,) in enumerate(struct.iter_unpack('>I', code)) if w >> 26 == 3]

        self.assertEqual(len(calls(body)), 30)
        for n, ((i, x), (j, y)) in enumerate(zip(calls(body), calls(target))):
            self.assertEqual(x, y)
            self.assertEqual(j - i, {1: 1, 2: 2}.get(n, 0))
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
        self.assertEqual(rom[0x22ED2C:0x22ED30], struct.pack('>I', ENTRY))
        owner, feed, points, actor = 0x12000, 0x13000, 0x14000, 0x15000
        matrix, player, counter = 0x16000, 0x17000, 0x18000
        cleanup = 0x1516972C
        helpers = (0x15145EA4, 0x15145740, 0x1519BE1C, 0x150ADA68, 0x150ADA20,
                   0x15146078, 0x15143874, 0x15147DA0, 0x15130280, 0x151D8868, cleanup)
        coverage = set()

        def simulate(body):
            cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x200000)
            cpu.mem_map(0x15000000, 0x200000)
            cpu.mem_write(CALLER, retail(rom, CALLER, 400))
            cpu.mem_write(ENTRY, body)
            cpu.mem_write(0x8A26C, struct.pack('>I', ENTRY))
            offset = 0x22ED64 + 0xA8AE0 - 0x8A2A4
            cpu.mem_write(0xA8AE0, rom[offset:offset+8])

            def read(addr, size):
                return bytes(cpu.mem_read(addr, size))

            def helper(machine, pc, size, user):
                nonlocal serial, attempts
                coverage.add(pc)
                a, b, c, d = (cpu.reg_read(reg.UC_MIPS_REG_A0 + j) for j in range(4))
                sp = cpu.reg_read(reg.UC_MIPS_REG_SP)
                result, fp = 0, None
                if pc == cleanup:
                    self.assertEqual(a, owner)
                    args = (a,)
                elif pc == 0x15145EA4:
                    self.assertEqual((c, d), (matrix + 128, 4))
                    src = struct.unpack('>4I', read(a, 16))
                    self.assertEqual(src, tuple(feed + n for n in (8, 20, 144, 212)))
                    args = tuple(read(x, 12) for x in src)
                    for j, addr in enumerate(struct.unpack('>4I', read(b, 16))):
                        x, y, z = struct.unpack('>3f', args[j])
                        cpu.mem_write(addr, struct.pack('>3f', x + 12, y - 6, z + 3))
                elif pc == 0x15145740:
                    self.assertEqual((a, d, read(sp + 16, 4)), (actor, 0, bytes(4)))
                    cpu.mem_write(b, struct.pack('>3f', 0.5, 0.25, -0.75))
                    cpu.mem_write(c, struct.pack('>3f', -0.5, 0, 0.5))
                    args = (a,)
                elif pc == 0x1519BE1C:
                    self.assertEqual(b, a + 12)
                    self.assertTrue(points <= a < points + 40 * capacity)
                    args = (a, read(a, 40), c, d)
                    gravity, elapsed = struct.unpack('>ff', struct.pack('>II', c, d))
                    x, y, z, vx, vy, vz = struct.unpack('>6f', read(a, 24))
                    vy += gravity * elapsed
                    cpu.mem_write(a, struct.pack('>6f', x + vx*elapsed, y + vy*elapsed, z + vz*elapsed, vx, vy, vz))
                elif pc in (0x150ADA68, 0x150ADA20):
                    serial += 1
                    result = (1664525 * i + serial * 1013904223) & 0xffffffff
                    if pc == 0x150ADA68:
                        fp = (result & 1023) / 1024
                    args = (serial,)
                elif pc == 0x15146078:
                    attempts += 1
                    result = int((i + attempts) % 3 != 0)
                    args = (read(a, 12), result)
                    cpu.mem_write(a, struct.pack('>3f', 0.25, -0.5, 1))
                    cpu.mem_write(b, struct.pack('>3f', 1, 0.125, 0))
                    cpu.mem_write(c, struct.pack('>3f', 0, 1, 0.375))
                    coverage.add(('basis', result))
                elif pc == 0x15143874:
                    args = (a, b)
                    scale, = struct.unpack('>f', struct.pack('>I', b))
                    cpu.mem_write(c, struct.pack('>f', scale * 0.5))
                    cpu.mem_write(d, struct.pack('>f', scale * -0.25))
                elif pc == 0x15147DA0:
                    tail = struct.unpack('>11I', read(sp + 16, 44))
                    self.assertEqual((c, d, *tail[:7], *tail[8:]), (0, 1, *([0]*8), 7, 9))
                    args = (read(a, 22), read(b, 32), read(tail[7], 30))
                elif pc == 0x15130280:
                    self.assertEqual((b, c, d, *struct.unpack('>2I', read(sp + 16, 8))), (1, 0, 0, 7, 9))
                    # Only compare bytes initialized by the retail packet writer.
                    args = (read(a, 28), read(a+29, 63), read(a+96, 6))
                else:
                    self.assertEqual((pc, b, c, d), (0x151D8868, 0, 7, 9))
                    args = (read(a, 1), read(a+2, 5))
                calls.append((pc, args))
                for j in (*range(1, 16), 24, 25):
                    cpu.reg_write(reg.UC_MIPS_REG_0 + j, 0xA1000000 + j)
                for j in range(20):
                    cpu.reg_write(reg.UC_MIPS_REG_F0 + j, 0x41800000 + j)
                cpu.reg_write(reg.UC_MIPS_REG_V0, result)
                if fp is not None:
                    cpu.reg_write(reg.UC_MIPS_REG_F0, struct.unpack('>I', struct.pack('>f', fp))[0])
                cpu.reg_write(reg.UC_MIPS_REG_PC, cpu.reg_read(reg.UC_MIPS_REG_RA))

            for pc in helpers:
                cpu.hook_add(uc.UC_HOOK_CODE, helper, begin=pc, end=pc)
            for i in range(512):
                calls, serial, attempts = [], 0, 0
                capacity = 3 + i % 13
                count = i % capacity
                head = (i // 3) % capacity
                obj, desc, src = bytearray(160), bytearray(340), bytearray(800)
                obj[1], obj[12], obj[37], obj[48] = 9, 7, capacity, 12
                obj[44:47] = bytes((count, (head-count) % capacity, head))
                struct.pack_into('>II', obj, 148, points, feed)
                valid = i % 17 != 0 and i % 19 != 0
                attached = i % 4 != 0
                hidden = i % 5 == 0
                struct.pack_into('>I', src, 0, int(i % 17 != 0))
                struct.pack_into('>3f', src, 20, 10, 15, -12)
                src[59], src[116] = 23 if i % 19 else 22, 0x3F if hidden else 0x32
                struct.pack_into('>I', src, 468, matrix if attached else 0)
                struct.pack_into('>II', src, 792, player if i % 7 else 0, counter if i % 11 else 0)
                struct.pack_into('>IBB', desc, 0, actor, 23, 2)
                for j, pos in enumerate((8, 20, 144, 212, 272, 284)):
                    struct.pack_into('>3f', desc, pos, j+1, -j*2, j*0.5)
                struct.pack_into('>5f', desc, 32, -0.25, (i % 6)*0.5, 100, 7, -0.125)
                desc[58] = 213
                struct.pack_into('>2f2i2h7f4h', desc, 156, 1, 0.5, 3, 4, 10, 5,
                                 -1, 0.25, 2, 3, 0.75, 1, 0.125, 52, 72, -1, 12)
                struct.pack_into('>2f4h7f2h', desc, 224, 0.5, 1, 55, 15, 3, 6,
                                 6, 4, 5, 3, 0.25, -0.5, 0.375, 30, -21)
                struct.pack_into('>2f', desc, 296, 0.75, (i % 8)*0.5)
                struct.pack_into('>4f', desc, 312, (i % 4)*0.75, (i % 6)*0.5, 0, -17)
                struct.pack_into('>Bbh', desc, 336, i & 31, 58 + i % 5, i % 6 - 2)
                ticks = 1 + i % 3
                cpu.mem_write(0xBE9A4, struct.pack('>f', ticks * 0.5))
                cpu.mem_write(0xBE9E4, struct.pack('>i', ticks))
                cpu.mem_write(owner, bytes(obj))
                cpu.mem_write(actor, bytes(src))
                cpu.mem_write(feed, bytes(desc))
                cpu.mem_write(player + 573, bytes([i % 4]))
                cpu.mem_write(counter + 426, struct.pack('>h', 17))
                cpu.mem_write(points - 8, b'Q' * (40*capacity + 16))
                cpu.mem_write(0x6F000, (b'\xA5' if body is trial else b'\x5A') * 4096)
                cpu.reg_write(reg.UC_MIPS_REG_SP, 0x70000)
                cpu.reg_write(reg.UC_MIPS_REG_RA, 0x15001000)
                cpu.reg_write(reg.UC_MIPS_REG_A0, owner)
                saved = [reg.UC_MIPS_REG_0 + j for j in (*range(16, 24), 28, 30)]
                saved += [reg.UC_MIPS_REG_F0 + j for j in range(20, 32)]
                for j, register in enumerate(saved):
                    cpu.reg_write(register, 0x42200000 + j)
                cpu.emu_start(CALLER, 0x15001000, count=30000)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), 0x15001000)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_SP), 0x70000)
                self.assertEqual([cpu.reg_read(r) for r in saved], [0x42200000 + j for j in range(len(saved))])
                sequence = [pc for pc, _ in calls]
                self.assertEqual(cleanup in sequence, not valid)
                if valid:
                    steps = max(0, (i % 8)*0.5 + (i % 6)*0.25*ticks - 1)
                    added = int(steps) + int(steps > int(steps))
                    self.assertEqual(sequence.count(0x1519BE1C), added)
                    kept = min(count + added, capacity - 1)
                    cursor = (head + added) % capacity
                    self.assertEqual(read(owner+44, 3), bytes((kept, (cursor-kept) % capacity, cursor)))
                    coverage.add(('overwrite', count + added >= capacity))
                    flags = (desc[336] & ~17) | (16 if hidden else 0) | int(not attached)
                    self.assertEqual(read(feed + 336, 1), bytes([flags]))
                    self.assertEqual(sequence[0], 0x15145EA4 if attached else 0x15145740)
                    self.assertEqual(read(owner + 16, 12), struct.pack('>3f', *((
                        13, -6, 3) if attached else (10, 48, -12))))
                    timer = desc[337] + ticks
                    self.assertEqual(read(feed + 337, 1), bytes([0 if timer > 60 else timer]))
                    enabled = bool(flags & 8 and i % 7)
                    remaining = i % 6 - 2 - (ticks if enabled else 0)
                    fired = enabled and remaining < 0
                    self.assertEqual(sequence.count(0x151D8868), int(fired))
                    countdown, = struct.unpack('>h', read(feed + 338, 2))
                    if fired:
                        self.assertTrue(120 <= countdown <= 140)
                        kind, event = next(args for pc, args in calls if pc == 0x151D8868)
                        duration, intensity, mask, index = struct.unpack('>hBBB', event)
                        self.assertEqual((kind, mask, index), (bytes([1]), 1 << (i % 4), 255))
                        self.assertTrue(20 <= duration <= 40 and 2 <= intensity <= 8)
                    else:
                        self.assertEqual(countdown, remaining)
                    coverage.add(('event', fired))
                    if hidden or not attached:
                        self.assertEqual(attempts, 0)
                    self.assertEqual(read(counter+426, 2), struct.pack('>h', 17 + int(i % 11 != 0 and desc[337]+ticks > 60)))
                self.assertEqual(read(points-8, 8) + read(points+40*capacity, 8), b'Q'*16)
                yield calls, read(owner, 160), read(feed, 340), read(points, capacity*40), read(counter+426, 2)

        for i, pair in enumerate(zip(simulate(retail(rom, ENTRY, 860*4)), simulate(trial), strict=True)):
            self.assertEqual(*pair, msg=i)
        self.assertEqual(i, 511)
        self.assertTrue(set(helpers) <= coverage)
        for key in ('basis', 'overwrite', 'event'):
            self.assertTrue({(key, False), (key, True)} <= coverage)
