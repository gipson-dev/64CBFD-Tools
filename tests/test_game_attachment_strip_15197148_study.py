"""Private selector 2 attachment strip. Run test_owner under WSL before guest-only runs."""
import hashlib
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[2]
CONKER = ROOT / 'conker'
OUT = CONKER / 'build/game-attachment-strip-15197148-study'
ENTRY = 0x15197148
CALLER = 0x15147C4C
BOUND = '089c68bce317deacdcd85c91be9185f54d26243d393553c74ec2344dad5759e1'
CANDIDATE = r"""
typedef struct {
    u32 texture;
    u16 width, height;
    u8 field8, field9, fieldA;
} EffectTexture15197148;
typedef struct {
    u32 *texture;
    u8 field4, pad5;
    u16 width, height;
    u8 fieldA, fieldB;
} EffectMaterial15197148;
extern EffectTexture15197148 D_800915B0;
extern struct108 *D_800DBFF0;
f32 sqrtf(f32);
extern u32 D_800D2C9C;
void func_151D5D60(void *, s16, s32, Vtx **, u8 *);
Gfx *func_15142E24(Gfx *, void *, s32, s32, s32, s32, s32, u8, u8 *, u8 *, s32);
Gfx *func_15142B7C(Gfx *, u32, u32);
Gfx *func_15142C10(Gfx *, s32, s32, s32, s32, u8 *);
Gfx *func_1513F4E4(Gfx *, u8, u8 *);
Gfx *func_15142FBC(Gfx *, u32, u32, u8 *);


/* Draw a camera-facing strip through the attachment history, preserving texture wraps. */
Gfx *func_15197148(u8 *owner, Gfx *output, s16 view) {
    Vtx *cursor;
    s32 index;
    EffectPoint15196438 position, previousPosition;
    s32 previous;
    EffectRecord15196748 *entry, *entries;
    EffectPayload15196438 *profile;
    f32 dx, dy, dz, eyeX, eyeY, eyeZ;
    f32 normalZ, normalX, normalY;
    f32 crossY;
    u8 phase, previousPhase, sync;
    f32 firstWidth;
    f32 *eye;
    EffectMaterial15197148 material;
    u32 texture;
    f32 crossZ;
    f32 length, scale;
    s16 alpha, u;
    u32 textureBase;

    if (*(s8 *)(owner + 0x2C) >= 2) {
        func_151D5D60(owner + 0x84, view, (owner[0x25] << 5) + 160, &cursor, NULL);
        if (cursor) {
            eye = (f32 *)&D_800DBFF0[view].unk2F8;
            sync = 1;
            profile = *(EffectPayload15196438 **)(owner + 0x98);
            /* The material points to a local copy of the texture word. */
            texture = D_800915B0.texture;
            material.texture = &texture;
            material.field4 = D_800915B0.fieldA;
            material.width = D_800915B0.width;
            material.height = D_800915B0.height;
            material.fieldA = D_800915B0.field8;
            material.fieldB = D_800915B0.field9;
            entries = *(EffectRecord15196748 **)(owner + 0x94);
            output = func_15142E24(output, &material, 0, 0, 256, 256, 0, 4, NULL, &sync, 3);
            output = func_15142C10(output, profile->mode, profile->mode, profile->mode, 255, &sync);
            output = func_15142B7C(output, 1, 0x160600);
            output = func_1513F4E4(output, 11, &sync);
            output = func_15142FBC(output, D_800D2C9C | 0x80000 | 0x2CA0, 0x5049D8, &sync);
            if (*(u16 *)(owner + 0x1E) & 2) {
                index = *(s8 *)(owner + 0x2E) - 1;
                if (index < 0) index = owner[0x25] - 1;
                previousPosition = *(EffectPoint15196438 *)(owner + 0x10);
                entry = &entries[index];
                position = entry->point;
                phase = entry->field20;
                previousPhase = phase;
                firstWidth = profile->field5C;
            } else {
                previous = *(s8 *)(owner + 0x2E) - 1;
                if (previous < 0) previous = owner[0x25] - 1;
                index = previous - 1;
                if (index < 0) index = owner[0x25] - 1;
                previousPosition = entries[previous].point;
                entry = &entries[index];
                position = entry->point;
                previousPhase = entries[previous].field20;
                phase = entry->field20;
                firstWidth = entry->size;
            }
            eyeX = previousPosition.axis[0] - eye[0];
            eyeY = previousPosition.axis[1] - eye[1];
            dz = previousPosition.axis[2] - position.axis[2];
            dy = previousPosition.axis[1] - position.axis[1];
            eyeZ = previousPosition.axis[2] - eye[2];
            dx = previousPosition.axis[0] - position.axis[0];
            normalX = dy * eyeZ - eyeY * dz;
            normalY = dz * eyeX - eyeZ * dx;
            normalZ = dx * eyeY - eyeX * dy;
            length = sqrtf(normalX * normalX + normalY * normalY + normalZ * normalZ);
            if (length == 0.0f) normalX = normalY = normalZ = 0.0f;
            else {
                scale = firstWidth / length;
                normalX = normalX * scale;
                normalY = normalY * scale;
                normalZ = normalZ * scale;
            }
            textureBase = 0x4000;
            alpha = (entry->mark * entry->lifetime) >> 8;
            u = (previousPhase + 256) << 6;
            cursor->v.ob[0] = (s32)(previousPosition.axis[0] + normalX);
            cursor->v.ob[1] = (s32)(previousPosition.axis[1] + normalY);
            cursor->v.ob[2] = (s32)(previousPosition.axis[2] + normalZ);
            cursor->v.tc[0] = u;
            cursor->v.tc[1] = 0x47C0;
            cursor->v.cn[0] = 255;
            cursor->v.cn[1] = 255;
            cursor->v.cn[2] = 255;
            cursor->v.cn[3] = alpha;
            cursor->v.flag = 0;
            cursor++;
            cursor->v.ob[0] = (s32)(previousPosition.axis[0] - normalX);
            cursor->v.ob[1] = (s32)(previousPosition.axis[1] - normalY);
            cursor->v.ob[2] = (s32)(previousPosition.axis[2] - normalZ);
            cursor->v.tc[0] = u;
            cursor->v.tc[1] = textureBase;
            cursor->v.cn[0] = 255;
            cursor->v.cn[1] = 255;
            cursor->v.cn[2] = 255;
            cursor->v.cn[3] = alpha;
            cursor->v.flag = 0;
            cursor++;
            do {
                dz = previousPosition.axis[2] - position.axis[2];
                dy = previousPosition.axis[1] - position.axis[1];
                eyeX = position.axis[0] - eye[0];
                dx = previousPosition.axis[0] - position.axis[0];
                eyeZ = position.axis[2] - eye[2];
                eyeY = position.axis[1] - eye[1];
                normalX = dy * eyeZ - eyeY * dz;
                crossY = dz * eyeX - eyeZ * dx;
                crossZ = dx * eyeY - eyeX * dy;
                length = sqrtf(normalX * normalX + crossY * crossY + crossZ * crossZ);
                /* The tangent is consumed. Reuse dy and dz for the scaled side vector. */
                if (length == 0.0f) normalX = dy = dz = 0.0f;
                else {
                    scale = entry->size / length;
                    normalX = normalX * scale;
                    dy = crossY * scale;
                    dz = crossZ * scale;
                }
                alpha = entry->mark;
                alpha = (alpha * entry->lifetime) >> 8;
                u = (phase + 256) << 6;
                cursor->v.ob[0] = (s32)(position.axis[0] + normalX);
                cursor->v.ob[1] = (s32)(position.axis[1] + dy);
                cursor->v.ob[2] = (s32)(position.axis[2] + dz);
                cursor->v.tc[0] = u;
                cursor->v.tc[1] = 0x47C0;
                cursor->v.cn[0] = 255;
                cursor->v.cn[1] = 255;
                cursor->v.cn[2] = 255;
                cursor->v.cn[3] = alpha;
                cursor->v.flag = 0;
                cursor++;
                cursor->v.ob[0] = (s32)(position.axis[0] - normalX);
                cursor->v.ob[1] = (s32)(position.axis[1] - dy);
                cursor->v.ob[2] = (s32)(position.axis[2] - dz);
                cursor->v.tc[0] = u;
                cursor->v.tc[1] = textureBase;
                cursor->v.cn[0] = 255;
                cursor->v.cn[1] = 255;
                cursor->v.cn[2] = 255;
                cursor->v.cn[3] = alpha;
                cursor->v.flag = 0;
                cursor++;
                gSPVertex(output++, cursor - 4, 4, 0);
                gSP1Triangle(output++, 0, 1, 2, 0);
                gSP1Triangle(output++, 1, 3, 2, 0);
                if (previousPhase < phase) {
                    /* Preserve the next segment before shifting both emitted seam vertices. */
                    memcpy(cursor, cursor - 2, sizeof(Vtx) * 2);
                    cursor[-2].v.tc[0] -= 0x4000;
                    cursor++;
                    cursor[-2].v.tc[0] -= 0x4000;
                    cursor++;
                }
                previous = index--;
                if (index < 0) {
                    index = owner[0x25] - 1;
                }
                entry = &entries[index];
                previousPosition = entries[previous].point;
                position = entry->point;
                previousPhase = phase;
                phase = entry->field20;
            } while (previous != *(s8 *)(owner + 0x2D));
        }
    }
    return output;
}
"""


def retail(rom, pc, size):
    offset = pc - 0x15000000 + 0x2D4B0
    return rom[offset:offset + size]


class AttachmentStripStudy(unittest.TestCase):
    def test_owner(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_actor_state_tick_integration import same_functions, elf_slot_offset
        from tools.pad_generated_object import parse_object

        elf = (CONKER / 'build/conker.us.elf').read_bytes()
        rom = (CONKER / 'conker.us.bin').read_bytes()
        for pc, expected in ((CALLER, retail(rom, CALLER, 208)),
                             (0x8008A2A4 + 2 * 4, struct.pack('>I', ENTRY))):
            start = elf_slot_offset(elf, pc, len(expected))
            self.assertEqual(elf[start:start + len(expected)], expected)
        OUT.mkdir(exist_ok=True)
        source = (CONKER / 'src/game/generated_1C2C60.c').read_text()
        stub = 's32 func_15197148() {\n    return 0;\n}'
        self.assertEqual(source.count(stub), 1)
        control, _ = compile_owner(ROOT, OUT, source, 'control')
        source = source.replace(stub, CANDIDATE)
        obj, _ = compile_owner(ROOT, OUT, source, 'trial')
        name = 'func_15197148'
        text, functions, relocs = parse_object(obj)
        self.assertGreater(same_functions(control, obj, (name,)), 0)
        start = functions[name]['value']
        size = functions[name]['size']
        self.assertEqual(size, 556 * 4)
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
        target = retail(rom, ENTRY, 556 * 4)
        self.assertEqual(sum(body[i:i+4] == target[i:i+4] for i in range(0, size, 4)), 157)
        self.assertEqual(body[:29 * 4], target[:29 * 4])
        for code in (target, body):
            words = struct.unpack('>556I', code)
            self.assertEqual([i for i, word in enumerate(words) if word >> 26 == 3],
                             [34, 84, 92, 97, 101, 111, 490])
            for i, offset in ((128, 280), (129, 292), (147, 216), (160, 280),
                              (161, 292), (182, 216), (517, 280), (518, 292)):
                self.assertEqual(words[i] & 0xffff, offset, i)
        for i in (34, 84, 92, 97, 101, 111, 490):
            self.assertEqual(body[i*4:i*4+4], target[i*4:i*4+4])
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
        self.assertEqual(rom[0x22ED6C:0x22ED70], struct.pack('>I', ENTRY))
        actor, samples, vertices, dl, eye, profile = 0x12000, 0x13000, 0x14000, 0x15000, 0x16000, 0x18000
        helpers = (0x151462C8, 0x151D5D60, 0x15142E24, 0x15142C10, 0x15142B7C,
                   0x1513F4E4, 0x15142FBC, 0x10022EC0)

        def simulate(body):
            cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x200000)
            cpu.mem_map(0x15000000, 0x200000)
            cpu.mem_map(0x10022000, 0x1000)
            cpu.mem_write(CALLER, retail(rom, CALLER, 208))
            cpu.mem_write(ENTRY, bytes(body))
            cpu.mem_write(0x8A2AC, struct.pack('>I', ENTRY))
            cpu.mem_write(0xD2C9C, struct.pack('>I', 0x50))

            def helper(machine, pc, size, data):
                a, b, c, d = [machine.reg_read(reg.UC_MIPS_REG_A0 + j) for j in range(4)]
                # Compare arguments, including the stack tail of the material call.
                arity = (9, 5, 11, 6, 3, 3, 4, 3)[helpers.index(pc)]
                sp = machine.reg_read(reg.UC_MIPS_REG_SP)
                tail = bytes(machine.mem_read(sp + 16, max(0, arity - 4) * 4))
                args = list((a, b, c, d)[:arity] + struct.unpack('>' + 'I' * (len(tail) // 4), tail))
                if pc != 0x151462C8:
                    self.assertEqual(sp, 0x70000 - 56 - 312)
                if pc == 0x15142E24:
                    pointer, = struct.unpack('>I', machine.mem_read(b, 4))
                    self.assertEqual((pointer, b), (sp + 196, sp + 200))
                    args[1] = bytes(machine.mem_read(pointer, 4) + machine.mem_read(b + 4, 1)
                                    + machine.mem_read(b + 6, 6))
                    self.assertEqual(args[1], texture[:4] + texture[10:11] + texture[4:10])
                if pc in (0x15142E24, 0x15142C10, 0x1513F4E4, 0x15142FBC):
                    j = 9 if pc == 0x15142E24 else arity - 1
                    self.assertEqual(args[j], sp + 221)
                    self.assertEqual(machine.mem_read(args[j], 1), bytes([1]))
                    args[j] = 'sync'
                calls.append((pc, args))
                result = a + 8
                if pc == 0x151D5D60:
                    self.assertEqual(d, sp + 308)
                    self.assertEqual((a, b, c), (actor + 132, view & 0xFFFFFFFF, 32 * capacity + 160))
                    machine.mem_write(d, struct.pack('>I', vertices if available else 0))
                elif pc == 0x10022EC0:
                    self.assertEqual((b, c), (a - 32, 32))
                    machine.mem_write(a, bytes(machine.mem_read(b, c)))
                    result = a
                machine.reg_write(reg.UC_MIPS_REG_V0, result)
                machine.reg_write(reg.UC_MIPS_REG_PC, machine.reg_read(reg.UC_MIPS_REG_RA))

            for pc in helpers:
                cpu.hook_add(uc.UC_HOOK_CODE, helper, begin=pc, end=pc)
            for i in range(288):
                calls = []
                capacity, live, view = 3 + i % 7, i // 7 % 2, i % 9 - 4
                head, steps = i // 4 % capacity, 1 + i // 3 % (capacity - 1)
                count = (0, 1, 255)[i % 11] if i % 11 < 3 else capacity
                available = i % 13 != 0
                # Exercise the minimum drawable count with both history sources.
                edge = i >= 256
                if edge:
                    count, steps, live, available = 2, 1, i & 1, True
                    lifetime = (-32768, -1, 1, 32767)[(i >> 1) & 3]
                    mark = 255 if i & 8 else 0
                    phase = 255 if i & 16 else 0
                obj = bytearray(160)
                obj[49], obj[37], obj[44] = 2, capacity, count
                obj[45], obj[46] = (head - steps - 1 + live) % capacity, head
                struct.pack_into('>H', obj, 30, live * 2 + i % 2 * 32)
                struct.pack_into('>II', obj, 148, samples, profile)
                struct.pack_into('>3f', obj, 16, *(0 if i % 5 == 0 else (k * 47 - i) / 4 for k in range(3)))
                cpu.mem_write(actor, bytes(obj))
                cpu.mem_write(0xDBFF0, struct.pack('>I', eye - 760 - view * 2464))
                cpu.mem_write(eye, struct.pack('>3f', *((k * 31 - i) / 2 for k in range(3))))
                texture = bytes((k * 73 + i * 11) % 256 for k in range(12))
                cpu.mem_write(0x915B0, texture)
                cpu.mem_write(profile + 81, bytes([i & 255]))
                cpu.mem_write(profile + 92, struct.pack('>f', (i % 15 - 4) * 1.75))
                for j in range(capacity):
                    xyz = [0 if i % 5 == 0 else ((j * 37 + k * 43 + i * 17) % 89 - 41) * 2.25 for k in range(3)]
                    cpu.mem_write(samples + 36 * j, struct.pack(
                        '>3f12xfhxBB3x', *xyz, (j + 2) * 1.75,
                        lifetime if edge else (i + j * 17) % 513 - 128,
                        mark if edge else (i * 71 + j * 11) % 256,
                        phase if edge else (j * 47 + i * 13) % 256))
                cpu.mem_write(vertices, b'X' * 640)
                cpu.mem_write(dl, b'X' * 320)
                cpu.reg_write(reg.UC_MIPS_REG_SP, 0x70000)
                cpu.reg_write(reg.UC_MIPS_REG_RA, 0x15001000)
                cpu.reg_write(reg.UC_MIPS_REG_A0, dl - 8)
                cpu.reg_write(reg.UC_MIPS_REG_A1, actor)
                cpu.reg_write(reg.UC_MIPS_REG_A2, view & 0xFFFFFFFF)
                cpu.emu_start(CALLER, 0x15001000, count=8000)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_PC), 0x15001000)
                self.assertEqual(cpu.reg_read(reg.UC_MIPS_REG_SP), 0x70000)
                drawn = 2 <= count < 128 and available
                end = cpu.reg_read(reg.UC_MIPS_REG_V0)
                self.assertEqual(end, dl + (40 + steps * 24 if drawn else 0))
                expected = helpers[:7 if drawn else 2 if 2 <= count < 128 else 1]
                self.assertEqual(tuple(call[0] for call in calls[:len(expected)]), expected)
                self.assertTrue(all(call[0] == helpers[-1] for call in calls[len(expected):]))
                if edge:
                    for vertex in range(4):
                        data = cpu.mem_read(vertices + vertex * 16, 16)
                        self.assertEqual(data[15], ((mark * lifetime) >> 8) & 255)
                        self.assertEqual(struct.unpack_from('>HH', data, 8),
                                         ((phase + 256) << 6, 0x4000 if vertex & 1 else 0x47C0))
                yield calls, cpu.mem_read(samples, capacity * 36), cpu.mem_read(vertices, 640), cpu.mem_read(dl, 320)

        for i, (original, candidate) in enumerate(zip(simulate(retail(rom, ENTRY, 2224)), simulate(trial))):
            self.assertEqual(original, candidate, i)
