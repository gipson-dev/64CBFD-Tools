"""Exercise the handwritten frustum test and its shared return."""
import ctypes
import itertools
import math
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

from tools.tests.game_animation_timeline_oracle import bits, floating
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK

ROOT = Path(__file__).resolve().parents[2]
ENTRY = 0x150A6360
VIEW, MATRIX = 0x12000, 0x13000

# The hardware conversion uses the current FCSR rounding direction.
REFERENCE = r"""
#include <math.h>
int depth(float *v, float *m, float *args, int mode) {
    float x=args[0], y=args[1], z=args[2], h=args[3], w=args[4];
    float d=(m[2]*x+m[6]*y)+(m[10]*z+m[14]);
    if (d-h > -args[6] || d+h < -args[5]) return 0;
    float u=(m[0]*x+m[4]*y)+(m[8]*z+m[12]);
    float t=(m[1]*x+m[5]*y)+(m[9]*z+m[13]);
    if (!(u*v[34]+d*v[36]>=-h) || !(u*v[37]+d*v[39]>=-h) ||
        !(t*v[41]+d*v[42]>=-w) || !(t*v[44]+d*v[45]>=-w)) return 0;
    float r=mode==0 ? nearbyintf(d) : mode==1 ? truncf(d) : mode==2 ? ceilf(d) : floorf(d);
    return r==0 ? 1 : (int)r;
}
"""


class Frustum(AreaOracle):
    def execute(self, word):
        fn = word & 63
        if word >> 21 == 0x230 and fn in (52, 53, 55, 36):
            a = floating(self.f[word >> 11 & 31])
            if fn == 36:
                self.f[word >> 6 & 31] = (round, math.trunc, math.ceil, math.floor)[self.fcsr](a) & 0xffffffff
            else:
                b = floating(self.f[word >> 16 & 31])
                self.condition = {52: a < b, 53: not a >= b, 55: not a > b}[fn]
        else:
            super().execute(word)


def cases():
    v = [0.] * 46
    v[34], v[37], v[41], v[44] = 1., -1., 1., -1.
    for i in (36, 39, 42, 45):
        v[i] = -1.
    m = [float(i % 5 == 0) for i in range(16)]
    for x,y,z in itertools.product((-13,-12,0,12,13),(-14,-13,0,13,14),(-10,-22,-23,1,2)):
        yield v,m,[x,y,z,2,3,20,1]
    for z in (-2.5,-1.5,-0.75,-0.5,-0.25,0,0.25,0.5,0.75,1.5):
        yield v,m,[0,0,z,5,5,50,0]
    for i in (34,37,41,44):
        changed = v.copy()
        changed[i] = math.nan
        yield changed,m,[1,1,-10,2,3,20,1]
    for i in range(12):
        transform = [(j%3-1)*0.25 for j in range(16)]
        transform[14] = -12.5
        yield v,transform,[i,3,-2,1,2,20,1]


def replay(words, native):
    seen = set()
    for j,(v,m,args) in enumerate(cases()):
        arrays = [(ctypes.c_float * len(a))(*a) for a in (v,m,args)]
        for mode in range(4):
            mem = {i:0xcd for i in range(STACK-512,STACK+128)}
            for addr,vals in ((VIEW,v),(MATRIX,m),(0x800d9b20,args[6:])):
                mem.update(enumerate(struct.pack('>'+str(len(vals))+'f',*vals),addr))
            vm = Frustum(words,mem,(VIEW,MATRIX,bits(args[0]),bits(args[1])),
                         phase=8*(j%2),entry=ENTRY,fcsr=mode)
            for i,value in enumerate(args[2:6]):
                vm.put(vm.r[29]+16+i*4,bits(value),4)
            vm.run()
            seen.update(vm.visits)
            expected = native(*arrays,mode)
            assert vm.r[2] == expected & 0xffffffff,(j,mode,expected,vm.r[2])
    return seen,(j+1)*4


class FrustumTests(unittest.TestCase):
    def test_depth(self):
        rom = (ROOT/'conker/conker.us.bin').read_bytes()
        retail = rom[0xd3810:0xd3970]
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        elf = (ROOT/'conker/build/conker.us.elf').read_bytes()
        pos = elf_slot_offset(elf,ENTRY,len(retail))
        self.assertEqual(elf[pos:pos+len(retail)],retail)
        with tempfile.TemporaryDirectory() as td:
            lib = Path(td)/'depth.so'
            for opt in ('-O0','-O2','-O3'):
                subprocess.run(['gcc','-fPIC','-shared',opt,'-ffp-contract=off','-Wall','-Werror',
                                '-x','c','-','-o',lib,'-lm'],input=REFERENCE,text=True,check=True)
                native = ctypes.CDLL(str(lib)).depth
                native.argtypes = [ctypes.POINTER(ctypes.c_float)]*3+[ctypes.c_int]
                seen,n = replay(struct.unpack('>88I',retail),native)
                self.assertEqual(n,604)
                self.assertEqual(seen,{ENTRY+i*4 for i in range(88)})
                lib = lib.with_name(lib.stem+'x.so')
