"""Compare tracking angle updates and sound cooldowns with controlled angle helpers."""
from pathlib import Path
import random
import struct
import math
import unittest

ENTRY, ANGLE, DELTA, SOUND = 0x15112520, 0x150484A0, 0x15048A70, 0x10010F30
NODE, LIMITS, SP, TEMP = 0x120000, 0x130000, 0x210000, 0x110000


def fp(x):
    return struct.unpack('>f', struct.pack('>f', x))[0]


def words(*args):
    return struct.pack('>'+'I'*len(args), *args)


def wrap(x):
    return fp(x+360) if x < 0 else fp(x-360) if x >= 360 else x


def cases():
    rng = random.Random(801)
    for i in range(1024):
        limits = list(map(fp, [0.1, 0.05, 15, 90, -90, 30, 40, -20, 20, 145, -10, 1000]))
        sound, delay = 27, [0, 8, 45, 1][i % 4]
        timer = [0, -1, 1, 27, -2, 0][(i//4) % 6]
        pitch, yaw = [fp(rng.uniform(0, 360)) for _ in range(2)]
        position = [rng.randint(-60, 60) for _ in range(3)]
        dx, dy, dz = [rng.randint(-200, 200) for _ in range(3)]
        if i % 5 == 0:
            dx = 1300
        if i % 5 == 1:
            dz = 620
        if i % 17 == 0:
            dx, dy, dz = 1000, 0, 0
        player = [position[0]+dx, position[1]+dy-65, position[2]+dz]
        events = []

        def difference(a, b):
            value = fp(b-a)
            if value > 180:
                value = fp(value-360)
            elif value < -180:
                value = fp(value+360)
            events.append((DELTA, a, b, value))
            return value

        distance = dx*dx + dy*dy + dz*dz
        rate, target_yaw, target_pitch = limits[1], limits[9], limits[10]
        if distance <= limits[11]**2:
            horizontal = fp(math.sqrt(dx*dx+dz*dz))
            for a, b in [(dx, dz), (dy, horizontal)]:
                events.append((ANGLE, a, b, fp(math.atan2(a, b))))
            azimuth, elevation = [wrap(fp(e[-1]*fp(57.2957763671875))) for e in events]
            offset = difference(limits[9], azimuth)
            if elevation > 180:
                elevation = fp(elevation-360)
            if limits[4]-limits[5] <= offset <= limits[3]+limits[5]:
                rate = limits[0]
                target_yaw = wrap(fp(limits[9]+max(limits[4], min(limits[3], offset))))
                target_pitch = (max(limits[7], min(limits[6], elevation))
                                if limits[7]-limits[8] <= elevation <= limits[6]+limits[8] else 0)
        turn = difference(yaw, target_yaw)
        tilt = difference(pitch, fp(360-wrap(target_pitch)))
        new_yaw = wrap(fp(yaw+fp(rate*max(-limits[2], min(limits[2], turn)))))
        new_pitch = wrap(fp(pitch+fp(rate*tilt)))
        new_timer = -1 if timer == 0 and max(abs(turn), abs(tilt)) > 4 else timer
        play = False
        if new_timer == -1 and delay:
            new_timer = delay
            play = int(fp(32000-fp(distance*fp(0.1)))) > 0
        elif new_timer > 0:
            new_timer -= 1
        yield (pitch, yaw, position, player, limits, sound, delay, timer, events,
               new_pitch, new_yaw, new_timer, distance, play)


class TrackingTests(unittest.TestCase):
    def test_tracking(self):
        try:
            import unicorn
        except ImportError:
            self.skipTest("Requires Unicorn")
        from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
        from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_SP, UC_MIPS_REG_RA, UC_MIPS_REG_PC
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        root = Path(__file__).resolve().parents[2] / 'conker'
        if not (root/'build/conker.us.elf').exists() or not (root/'conker.us.bin').exists():
            self.skipTest("Requires local build and retail image")
        elf = (root/'build/conker.us.elf').read_bytes()
        start = elf_slot_offset(elf, ENTRY, 1376)
        code = elf[start:start+1376]
        self.assertEqual(code, (root/'conker.us.bin').read_bytes()[0x13F9D0:0x13FF30])
        cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_BIG_ENDIAN)
        cpu.mem_map(0, 0x220000)
        cpu.mem_map(0x15000000, 0x200000)
        cpu.mem_map(0x10010000, 4096)
        cpu.mem_write(ENTRY, code)
        off = elf_slot_offset(elf, 0x800A2F50, 8)
        cpu.mem_write(0xA2F50, elf[off:off+8])

        def helper(u, pc, size, addr):
            if addr == SOUND:
                args = [u.reg_read(UC_MIPS_REG_A0+j) for j in range(4)]
                self.assertEqual(args, [sound, 32000, 64, 0])
                self.assertEqual(u.mem_read(u.reg_read(UC_MIPS_REG_SP)+16, 4), bytes(4))
                played.append(True)
            else:
                kind, x, y, result = events.pop(0)
                self.assertEqual(kind, addr)
                self.assertEqual(u.mem_read(TEMP, 8), struct.pack('>ff', x, y))
                u.mem_write(TEMP+8, struct.pack('>f', result))

        for addr in (ANGLE, DELTA, SOUND):
            cpu.mem_write(addr, words(0x3C080011, 0xE50C0000, 0xE50E0004, 0x03E00008, 0xC5000008))
            cpu.hook_add(UC_HOOK_CODE, helper, addr, addr+12, addr+12)
        for i, row in enumerate(cases()):
            pitch, yaw, pos, player, limits, sound, delay, timer, events, p, y, t, distance, play = row
            played = []
            node = bytearray(64)
            struct.pack_into('>ff8x3h', node, 0, pitch, yaw, *pos)
            struct.pack_into('>I', node, 60, LIMITS)
            cpu.mem_write(NODE, bytes(node))
            cpu.mem_write(LIMITS, struct.pack('>12fHH', *limits, sound, delay))
            cpu.mem_write(0xCC2E4, struct.pack('>fff', *player))
            cpu.mem_write(0x89234, struct.pack('>h', timer))
            cpu.reg_write(UC_MIPS_REG_A0, NODE)
            cpu.reg_write(UC_MIPS_REG_RA, ENTRY+2048)
            cpu.reg_write(UC_MIPS_REG_SP, SP)
            cpu.emu_start(ENTRY, ENTRY+2048, count=700)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_PC), ENTRY+2048)
            self.assertEqual(cpu.reg_read(UC_MIPS_REG_SP), SP)
            struct.pack_into('>ff', node, 0, p, y)
            self.assertEqual(cpu.mem_read(NODE, 64), node, i)
            self.assertEqual(cpu.mem_read(0xDBEC0, 4), struct.pack('>f', distance))
            self.assertEqual(cpu.mem_read(0x89234, 2), struct.pack('>h', t), i)
            self.assertEqual(played, [True] if play else [])
            self.assertFalse(events)
