"""Selector 7 ribbon study. Run test_owner under WSL before guest-only runs."""
import hashlib
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[2]
CONKER = ROOT / 'conker'
OUT = CONKER / 'build/game-ribbon-150b4710-study'
ENTRY = 0x150B4710
CALLER = 0x15147C4C
BOUND = '62c37d2da330c1a89c61720a9a5fccd50e5c1d8b41188350e67d5adc1edb2f46'
CANDIDATE = r"""
#include <math.h>

extern u8 *D_800DBFF0;
extern u8 D_80091238[];
extern u32 D_800D2C9C;
void func_151D5D60(void *, s16, s32, Vtx **, u8 *);
Gfx *func_15142E24(Gfx *, void *, s32, s32, s32, s32, s32, u8, u8 *, u8 *, s32);
Gfx *func_15142B7C(Gfx *, u32, u32);
Gfx *func_15142C10(Gfx *, s32, s32, s32, s32, u8 *);
Gfx *func_1513F4E4(Gfx *, u8, u8 *);
Gfx *func_15142FBC(Gfx *, u32, u32, u8 *);

/* Build a camera-facing ribbon from the live ring, preserving texture seams. */
Gfx *func_150B4710(ParticleRingOwner150B40E8 *owner, Gfx *output, s16 view) {
    Vtx *cursor;
    s16 remaining;
    ParticlePosition150B3F5C position, previousPosition;
    s32 index, previous;
    ParticleRingAux150B40E8 *profile;
    f32 dx, dy, dz;
    ParticleRingRecord150B40E8 *entry;
    f32 normalX, normalY, normalZ;
    f32 eyeX, eyeY, eyeZ;
    ParticlePosition150B3F5C *eye;
    u8 phase, previousPhase;
    s16 alpha, previousAlpha;
    u8 sync, factor;
    f32 lengthSquared, scale;
    ParticleRingRecord150B40E8 *entries;

    if (owner->count >= 2) {
        func_151D5D60((u8 *)owner + 0x84, view, owner->capacity * 32 + 0xA0, &cursor, NULL);
        if (cursor != NULL) {
            eye = (ParticlePosition150B3F5C *)(D_800DBFF0 + view * 0x9A0 + 0x2F8);
            entries = owner->records;
            sync = 1;
            profile = owner->aux;
            factor = 0;
            if (profile->flags & 2) {
                remaining = profile->fadeInCount;
                index = owner->tail;
                /* Retail enters once even when the fade count initially equals zero. */
                do {
                    entries[index].opacity = factor;
                    factor += profile->fadeInStep;
                    index++;
                    if (index == owner->capacity) index = 0;
                    remaining = (s16)(remaining - 1);
                } while (remaining != 0 && index != owner->head);
            }
            /* The backward fade overwrites marks where the two passes overlap. */
            if (profile->flags & 4) {
                s32 backwardIndex;
                backwardIndex = owner->head - 1;
                remaining = profile->fadeOutCount;
                factor = 0;
                if (backwardIndex < 0) backwardIndex = owner->capacity - 1;
                do {
                    entries[backwardIndex].opacity = factor;
                    factor += profile->fadeOutStep;
                    backwardIndex--;
                    if (backwardIndex < 0) backwardIndex = owner->capacity - 1;
                    remaining = (s16)(remaining - 1);
                } while (remaining != 0 && backwardIndex != owner->head);
            }
            output = func_15142E24(output, D_80091238, 0, 0, 0, 0, 146, 0, NULL, &sync, 3);
            output = func_15142B7C(output, 1, 0x160600);
            output = func_1513F4E4(output, 77, &sync);
            output = func_15142C10(output, profile->color, profile->color, profile->color, 255, &sync);
            output = func_15142FBC(output, D_800D2C9C | 0x80000 | 0x2CA0, 0x5049D8, &sync);
            if (owner->ribbonFlags & 2) {
                index = owner->head - 1;
                if (index < 0) index = owner->capacity - 1;
                entry = &entries[index];
                previousPosition = owner->position;
                previousAlpha = (profile->alpha * entry->opacity) >> 8;
                previousPhase = entry->angle;
            } else {
                previous = owner->head - 1;
                if (previous < 0) previous = owner->capacity - 1;
                index = previous - 1;
                if (index < 0) index = owner->capacity - 1;
                entry = &entries[previous];
                previousPosition = entry->position;
                previousAlpha = (profile->alpha * entry->opacity) >> 8;
                previousPhase = entry->angle;
            }
            entry = &entries[index];
            position = entry->position;
            alpha = (entry->opacity * profile->alpha) >> 8;
            phase = entry->angle;
            dx = previousPosition.x - position.x;
            dy = previousPosition.y - position.y;
            dz = previousPosition.z - position.z;
            eyeX = previousPosition.x - eye->x;
            eyeY = previousPosition.y - eye->y;
            eyeZ = previousPosition.z - eye->z;
            normalX = dy * eyeZ - eyeY * dz;
            normalY = dz * eyeX - eyeZ * dx;
            normalZ = dx * eyeY - eyeX * dy;
            lengthSquared = normalX * normalX + normalY * normalY + normalZ * normalZ;
            if (lengthSquared == 0.0f) normalX = normalY = normalZ = 0.0f;
            else {
                scale = entries[index].extent / sqrtf(lengthSquared);
                normalX = normalX * scale;
                normalY = normalY * scale;
                normalZ = normalZ * scale;
            }
            cursor->v.ob[0] = (s32)(previousPosition.x + normalX);
            cursor->v.ob[1] = (s32)(previousPosition.y + normalY);
            cursor->v.ob[2] = (s32)(previousPosition.z + normalZ);
            /* The first pair also takes its U from the current sample. */
            cursor->v.tc[0] = entry->angle << 6;
            cursor->v.tc[1] = 0x43C0;
            cursor->v.cn[0] = 255;
            cursor->v.cn[1] = 255;
            cursor->v.cn[2] = 255;
            cursor->v.cn[3] = previousAlpha;
            cursor->v.flag = 0;
            cursor++;
            cursor->v.ob[0] = (s32)(previousPosition.x - normalX);
            cursor->v.ob[1] = (s32)(previousPosition.y - normalY);
            cursor->v.ob[2] = (s32)(previousPosition.z - normalZ);
            cursor->v.tc[0] = entry->angle << 6;
            cursor->v.tc[1] = 0x4000;
            cursor->v.cn[0] = 255;
            cursor->v.cn[1] = 255;
            cursor->v.cn[2] = 255;
            cursor->v.cn[3] = previousAlpha;
            cursor->v.flag = 0;
            cursor++;
            do {
                dx = previousPosition.x - position.x;
                dz = previousPosition.z - position.z;
                dy = previousPosition.y - position.y;
                eyeX = position.x - eye->x;
                eyeY = position.y - eye->y;
                eyeZ = position.z - eye->z;
                normalX = dy * eyeZ - eyeY * dz;
                normalY = dz * eyeX - eyeZ * dx;
                normalZ = dx * eyeY - eyeX * dy;
                lengthSquared = normalX * normalX + normalY * normalY + normalZ * normalZ;
                if (lengthSquared == 0.0f) normalX = normalY = normalZ = 0.0f;
                else {
                    scale = entry->extent / sqrtf(lengthSquared);
                    normalX = normalX * scale;
                    normalY = normalY * scale;
                    normalZ = normalZ * scale;
                }
                cursor->v.ob[0] = (s32)(position.x + normalX);
                cursor->v.ob[1] = (s32)(position.y + normalY);
                cursor->v.ob[2] = (s32)(position.z + normalZ);
                cursor->v.tc[0] = entry->angle << 6;
                cursor->v.tc[1] = 0x43C0;
                cursor->v.cn[0] = 255;
                cursor->v.cn[1] = 255;
                cursor->v.cn[2] = 255;
                cursor->v.cn[3] = alpha;
                cursor->v.flag = 0;
                cursor++;
                cursor->v.ob[0] = (s32)(position.x - normalX);
                cursor->v.ob[1] = (s32)(position.y - normalY);
                cursor->v.ob[2] = (s32)(position.z - normalZ);
                cursor->v.tc[0] = entry->angle << 6;
                cursor->v.tc[1] = 0x4000;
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
                    index = owner->capacity - 1;
                }
                entry = &entries[index];
                previousPosition = entries[previous].position;
                position = entry->position;
                alpha = (entry->opacity * profile->alpha) >> 8;
                previousPhase = phase;
                phase = entry->angle;
            } while (previous != owner->tail);
        }
    }
    return output;
}
"""


def retail(rom, pc, size):
    offset = pc - 0x15000000 + 0x2D4B0
    return rom[offset:offset + size]


class RibbonStudy(unittest.TestCase):
    def test_owner(self):
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.experiments.game_actor_state_tick_integration import same_functions, elf_slot_offset
        from tools.pad_generated_object import parse_object

        elf = (CONKER / 'build/conker.us.elf').read_bytes()
        rom = (CONKER / 'conker.us.bin').read_bytes()
        for pc, expected in ((CALLER, retail(rom, CALLER, 208)),
                             (0x8008A2A4 + 7 * 4, struct.pack('>I', ENTRY))):
            start = elf_slot_offset(elf, pc, len(expected))
            self.assertEqual(elf[start:start + len(expected)], expected)
        OUT.mkdir(exist_ok=True)
        source = (CONKER / 'src/game/generated_E1280.c').read_text()
        control, _ = compile_owner(ROOT, OUT, source, 'control')
        for old, new in (
                ('angleRange, pad32[4]', 'angleRange, fadeInCount, fadeInStep, fadeOutCount, fadeOutStep'),
                ('u8 pad1C[9];', 'u8 pad1C[2];\n    u16 ribbonFlags;\n    u8 pad20[5];'),
                ('s32 func_150B4710() {\n    return 0;\n}', CANDIDATE)):
            self.assertEqual(source.count(old), 1)
            source = source.replace(old, new)
        obj, _ = compile_owner(ROOT, OUT, source, 'trial')
        name = 'func_150B4710'
        text, functions, relocs = parse_object(obj)
        self.assertGreater(same_functions(control, obj, (name,)), 0)
        start = functions[name]['value']
        size = functions[name]['size']
        self.assertEqual(size, 596 * 4)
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
        target = retail(rom, ENTRY, 596 * 4)
        self.assertEqual(sum(body[i:i+4] == target[i:i+4] for i in range(0, size, 4)), 220)
        # Keep the retail frame, both endpoint slots, and the sync byte passed to helpers.
        self.assertEqual(body[:4], target[:4])
        for index, offset in ((166, 256), (217, 268)):
            self.assertEqual(struct.unpack_from('>H', body, 4 * index + 2)[0], offset)
        self.assertEqual(body[40 * 4:41 * 4], target[49 * 4:50 * 4])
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
        self.assertEqual(rom[0x22ED80:0x22ED84], struct.pack('>I', ENTRY))
        actor, samples, vertices, dl, eye, profile = 0x12000, 0x13000, 0x14000, 0x15000, 0x16000, 0x18000
        helpers = (0x151462C8, 0x151D5D60, 0x15142E24, 0x15142B7C, 0x1513F4E4,
                   0x15142C10, 0x15142FBC, 0x10022EC0)

        def simulate(body):
            cpu = uc.Uc(uc.UC_ARCH_MIPS, uc.UC_MODE_BIG_ENDIAN | uc.UC_MODE_MIPS32)
            cpu.mem_map(0, 0x200000)
            cpu.mem_map(0x15000000, 0x200000)
            cpu.mem_map(0x10022000, 0x1000)
            cpu.mem_write(CALLER, retail(rom, CALLER, 208))
            cpu.mem_write(ENTRY, bytes(body))
            cpu.mem_write(0x8A2C0, struct.pack('>I', ENTRY))
            cpu.mem_write(0xD2C9C, struct.pack('>I', 0x50))

            def helper(machine, pc, size, data):
                a, b, c, d = [machine.reg_read(reg.UC_MIPS_REG_A0 + j) for j in range(4)]
                # Compare arguments, including the stack tail of the material call.
                arity = (9, 5, 11, 3, 3, 6, 4, 3)[helpers.index(pc)]
                sp = machine.reg_read(reg.UC_MIPS_REG_SP)
                tail = bytes(machine.mem_read(sp + 16, max(0, arity - 4) * 4))
                calls.append((pc, (a, b, c, d)[:arity], tail))
                result = a + 8
                if pc == 0x151D5D60:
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
            for i in range(256):
                calls = []
                capacity, live, view = 3 + i % 7, i // 7 % 2, i % 9 - 4
                head, steps = i // 4 % capacity, 1 + i // 3 % (capacity - 1)
                count = (0, 1, 255)[i % 11] if i % 11 < 3 else capacity
                available = i % 13 != 0
                obj = bytearray(160)
                obj[49], obj[37], obj[44] = 7, capacity, count
                obj[45], obj[46] = (head - steps - 1 + live) % capacity, head
                struct.pack_into('>H', obj, 30, live * 2 + i % 2 * 32)
                struct.pack_into('>II', obj, 148, samples, profile)
                struct.pack_into('>3f', obj, 16, *(0 if i % 5 == 0 else (k * 47 - i) / 4 for k in range(3)))
                cpu.mem_write(actor, bytes(obj))
                cpu.mem_write(0xDBFF0, struct.pack('>I', eye - 760 - view * 2464))
                cpu.mem_write(eye, struct.pack('>3f', *((k * 31 - i) / 2 for k in range(3))))
                cpu.mem_write(profile + 28, bytes([2 * (i % 4)]))
                cpu.mem_write(profile + 36, struct.pack('>Bxh', i, -81 if i % 6 == 0 else 231))
                cpu.mem_write(profile + 50, bytes([i % capacity, 77, (i + 1) % capacity, 89]))
                for j in range(capacity):
                    xyz = [0 if i % 5 == 0 else ((j * 37 + k * 43 + i * 17) % 89 - 41) * 2.25 for k in range(3)]
                    cpu.mem_write(samples + 36 * j, struct.pack(
                        '>3f12xfH2xB3x', *xyz, (j + 2) * 1.75, (i + j * 17) % 256, (j * 47 + i * 13) % 256))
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
                yield calls, cpu.mem_read(samples, capacity * 36), cpu.mem_read(vertices, 640), cpu.mem_read(dl, 320)

        for i, (original, candidate) in enumerate(zip(simulate(retail(rom, ENTRY, 2384)), simulate(trial))):
            self.assertEqual(original, candidate, i)
