"""Compare the queued text and icon drawer against US MIPS and native SDK32."""
from typing import NamedTuple
import struct
import subprocess
import tempfile
from pathlib import Path

from tools.tests.game_animation_timeline_oracle import signed, bits
from tools.tests.test_game_channel_dispatch import array
from tools.tests.test_game_image_grid import GridGuest
from tools.tests.test_game_channel_vertex import half
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

ROOT = Path(__file__).resolve().parents[2]
FN, ENTRY, OUT = 'func_15043384', 0x15043384, 0x200000
PROJECT, MEASURE, LENGTH = 0x1509563C, 0x150428D4, 0x10022EEC
TEXT, GRID, RELEASE = 0x150417AC, 0x151ED430, 0x10004074
HEAD, TAIL, TICK, IMAGE = 0x800CBD64, 0x800CBD68, 0x80085CD0, 0x80090060
ENTRY0, ANCHOR, ICONS = 0x310000, 0x320000, 0x800859E0


class Case(NamedTuple):
    queue: int = 1
    style: int = 0
    project: int = 0
    measure: int = 0
    icon: int = 2
    flags: int = 0
    tick: int = 0
    phase: int = 0
    alpha: int = 173


CASES = ([Case(0)] +
         [Case(1, s, p, m) for s in (0, 1, 2, 64, 65, 128, 129, 193, 194)
          for p in range(3) for m in (0, 1)] +
         [Case(2, flags=f, phase=t, alpha=a) for f in range(4)
          for t in (0, 1, 31, 32, 33, 63, 64, 127) for a in (0, 1, 255)] +
         [Case(2, icon=26, flags=3, tick=t, phase=17) for t in range(22)] +
         [Case(3, s, p, 1, 26, 3, 8, 32) for s in (1, 193) for p in range(3)])


class QueueGuest(GridGuest):
    def intercept(self, fn):
        a, b, c, d = self.r[4:8]
        sp = self.r[29]
        assert sp == self.STACK-self.frame
        result = 0xDEADBEEF
        if fn == PROJECT:
            assert self.get(0x80082FA4, 4) == 0
            args = [self.f[12], self.f[14], c, self.get(sp+28, 4)]
            for p, f in zip([d]+[self.get(sp+i, 4) for i in (16, 20, 24)],
                            [45.75, -27.25, 8., 12.]):
                assert sp+0x68 <= p < self.STACK
                self.put(p, bits(f), 4)
            result = int(self.case.project == 1)
        elif fn == MEASURE:
            args = [a-ENTRY0]
            for p, value in zip((b, c, d), (13, 7, 2)):
                assert sp+0x68 <= p < self.STACK
                self.put(p, value, 4)
        elif fn == LENGTH:
            args = [a-ENTRY0]
            assert [self.get(a+i, 1) for i in range(5)] == list(b'Test\0')
            result = 4
        elif fn == TEXT:
            args = [(a-OUT)//8, b, c, d-ENTRY0]+[self.get(sp+i, 4) for i in range(16, 44, 4)]
            result = a+16
        elif fn == GRID:
            assert b == IMAGE
            args = [(a-OUT)//8, self.get(b, 4), self.get(b+6, 2), self.get(b+8, 2), c, d]
            args += [self.get(sp+i, 4) for i in (16, 20, 24, 28)]
            result = a+24
        else:
            assert fn == RELEASE and a in (ENTRY0, ENTRY0+128)
            args = [a-ENTRY0, self.get(a+8, 2), self.get(a+10, 2), self.get(a+12, 1), self.get(a+17, 1)]
            for i in range(64):
                self.memory.pop(a+i, None)
        self.events.append((fn, *args))
        for i in (*range(1, 16), 24, 25):
            self.r[i] = 0xBAAD0000+i
        self.f[:20] = [bits(-99.)]*20
        self.r[2] = result

    def simulate(self, words, case):
        self.case = case
        self.frame = -half(words[0])
        self.memory.update(enumerate(bytes([165])*self.frame, self.STACK-self.frame))
        for addr, value in ((HEAD, ENTRY0 if case.queue else 0), (TAIL, 1), (TICK, case.tick),
                            (0x800BE9AC, case.phase), (0x80082FA4, 7), (0x8008FE1C, bits(1.5)),
                            (0x8008FE20, bits(.75)), (0x80098C64, bits(30000.)), (IMAGE, 77)):
            self.put(addr, value, 4)
        self.put(IMAGE+6, 32, 2)
        self.put(IMAGE+8, 32, 2)
        for i, x in enumerate((3., 1.25, -4.)):
            self.put(ANCHOR+20+i*4, bits(x), 4)
        for j in range(2):
            ptr = ENTRY0+128*j
            self.put(ptr, ANCHOR if case.project else 0, 4)
            self.put(ptr+4, bits(1.25), 4)
            self.put(ptr+8, -17, 2)
            self.put(ptr+10, 29, 2)
            self.put(ptr+12, case.style, 1)
            self.put(ptr+13, case.icon if case.queue == 2 or j else 0, 1)
            self.put(ptr+21, case.measure, 1)
            self.put(ptr+24, ENTRY0+128 if not j and case.queue == 3 else 0, 4)
            self.memory.update(enumerate(bytes([33, 88, 145, case.alpha]), ptr+14))
            self.memory.update(enumerate(b'Test\0', ptr+28))
            icon = ICONS+(case.icon-2+j)*8
            self.memory.update(enumerate(bytes([j+1, j+3, 192, case.flags]), icon))
            self.put(icon+4, 101+100*j, 4)
        self.memory.update(enumerate(bytes([165])*512, OUT))
        self.r[4] = OUT if case.queue else 0
        self.writes.clear()
        pc = 0
        for _ in range(3000):
            assert 0 <= pc < len(words)
            w = words[pc]
            op, rs, rt = w >> 26, w >> 21 & 31, w >> 16 & 31
            if op in (1, 4, 5, 20, 21):
                take = (self.r[rs] == self.r[rt]) == (op in (4, 20))
                if op == 1:
                    assert rt == 1
                    take = signed(self.r[rs]) >= 0
                if take or op < 20:
                    self.execute(words[pc+1])
                pc += 1+half(w) if take else 2
            elif w == 0x03E00008:
                self.execute(words[pc+1])
                break
            elif op == 3:
                self.r[31] = ENTRY+4*pc+8
                self.execute(words[pc+1])
                self.intercept(0x10000000 | ((w & 0x3FFFFFF) << 2))
                pc += 2
            else:
                self.execute(w)
                pc += 1
        else:
            raise AssertionError('queue did not drain')
        assert self.r[16:24]+self.r[28:] == self.before[16:24]+self.before[28:]
        cursor = self.r[2]
        assert (OUT <= cursor <= OUT+512 and cursor % 8 == 0) if case.queue else cursor == 0
        assert [self.get(0x800CBD60+i, 1) for i in range(4)] == [255]*4
        assert [self.get(0x800CBD6C+i, 1) for i in range(4)] == [0, 0, 0, 128]
        assert self.get(HEAD, 4) == self.get(TAIL, 4) == self.get(0x800CBD78, 4) == 0
        assert self.get(0x800CBD70, 2) == self.get(0x800CBD72, 2) == 10
        assert self.get(0x800CBD74, 1) == 0 and self.get(0x800CBD80, 4) == bits(1.)
        assert self.get(TICK, 4) == case.tick+1
        assert self.get(IMAGE+6, 2) == self.get(IMAGE+8, 2) == 32
        return self.events, [self.get(p, 4) for p in range(OUT, cursor, 4)], self.get(IMAGE, 4)


def native_inputs(c, gold, line):
    fixtures=[]
    for case in CASES:
        events,data,resource=QueueGuest([0., 0., 0.]).simulate(gold, case)
        fixtures.append((case,len(events),events or [(0,)],len(data),data or [0],resource))
    header,body=c.split('/* Drain the text',1)
    return ("""
#include <ultra64.h>
s32 D_80082FA4, D_800CBD64;
u8 D_800CBD60, D_800CBD61, D_800CBD62, D_800CBD63, D_800CBD74;
s16 D_800CBD70, D_800CBD72;
u32 D_800CBD78;
f32 D_800CBD80;
void func_10004074(void *);
""" + line + header + """
/* Drain the text""" + body + """
s32 D_80085CD0, D_800BE9AC;
TextLine *D_800CBD68;
u8 D_800CBD6C, D_800CBD6D, D_800CBD6E, D_800CBD6F;
Gfx D_800859A0;
TextImage D_80090060;
TextIcon D_800859E0[26];
f32 D_8008FE1C=1.5f, D_8008FE20=.75f, D_80098C64=30000.0f;
static TextAnchor actor = {{0},3.0f,1.25f,-4.0f};
typedef union { TextLine e; char bytes[128]; } Cell;
static Cell cells[2];
static Gfx out[66];
static const struct {
    struct { s32 queue, style, project, measure, icon, flags, tick, phase, alpha; } input;
    int count;
    u32 events[16][12];
    int words;
    u32 data[64];
    s32 resource;
} cases[] = FIXTURES;
static int k, calls, error;
#define IN cases[k].input
#define EVENT(...) do { u32 row[] = {__VA_ARGS__}; check(row,sizeof(row)/4); } while (0)
#define OFFSET(p) ((u32)(p)-(u32)cells)
static void check(u32 *words, int n) {
    if (calls >= cases[k].count) {error = 1; return;}
    for (int i=0;i<n;i++) if (cases[k].events[calls][i] != words[i]) error=2;
    calls++;
}
static u32 raw(f32 x) {union {f32 f;u32 u;} f={x};return f.u;}
s32 func_1509563C(f32 x, f32 y, f32 z, f32 *sx, f32 *sy, f32 *depth, f32 *dist, f32 limit) {
    if (D_80082FA4) error=3;
    EVENT(0x1509563C,raw(x),raw(y),raw(z),raw(limit));
    *sx=45.75f; *sy=-27.25f; *depth=8.0f; *dist=12.0f;
    return IN.project==1;
}
void func_150428D4(u8 *s,s32 *w,s32 *h,s32 *b) {
    EVENT(0x150428D4, OFFSET(s));
    *w=13; *h=7; *b=2;
}
size_t strlen(const char *s) {
    EVENT(0x10022EEC, OFFSET(s));
    for (int i=0;i<5;i++) if(s[i]!="Test"[i]) error=4;
    return 4;
}
Gfx *func_150417AC(Gfx *p,f32 x,f32 y,char *s,s32 r,s32 g,s32 b,s32 a,f32 u,f32 v,s32 len) {
    EVENT(0x150417AC,p-out-1,raw(x),raw(y),OFFSET(s),r,g,b,a,raw(u),raw(v),len);
    return p+2;
}
Gfx *func_151ED430(Gfx *p,u8 *img,s32 x,s32 y,s32 w,s32 h,f32 scale,s32 mode) {
    if (img != (u8 *)&D_80090060) error=5;
    EVENT(0x151ED430,p-out-1,D_80090060.resource,D_80090060.width,D_80090060.height,x,y,w,h,raw(scale),mode);
    return p+3;
}
void func_10004074(void *p) {
    TextLine *e=p;
    EVENT(0x10004074,OFFSET(p),(u16)e->x,(u16)e->y,e->flags,e->alpha);
    e->next=(TextLine *)1;
}
int run(void) {
    if(sizeof(Cell)!=128 || OFFSET(cells[0].e.text)!=28 || sizeof(TextIcon)!=8) return 9;
    for (k=0;k<(int)(sizeof(cases)/sizeof(cases[0]));k++) {
        error=calls=0;
        D_80082FA4=7;
        D_800CBD64=IN.queue ? (s32)&cells[0] : 0;
        D_800CBD68=&cells[0].e; D_800CBD78=D_800CBD74=1;
        D_800CBD60=D_800CBD61=D_800CBD62=D_800CBD63=5;
        D_800CBD6C=D_800CBD6D=D_800CBD6E=D_800CBD6F=9;
        D_800CBD70=D_800CBD72=0; D_800CBD80=0;
        D_80085CD0=IN.tick; D_800BE9AC=IN.phase;
        D_80090060.resource=77;
        D_80090060.width=D_80090060.height=32;
        for (int j=0;j<2;j++) {
            TextLine *e=&cells[j].e;
            e->anchor=IN.project ? (u32)&actor : 0;
            e->scale=1.25f; e->x=-17; e->y=29; e->flags=IN.style;
            e->alpha2=IN.measure; e->highlight=IN.queue==2 || j ? IN.icon : 0;
            e->red=33; e->green=88; e->blue=145; e->alpha=IN.alpha;
            e->next=IN.queue==3 && !j ? &cells[1].e : 0;
            for(int i=0;i<5;i++) cells[j].bytes[28+i]="Test"[i];
            D_800859E0[IN.icon-2+j]=(TextIcon){j+1,j+3,192,IN.flags,101+100*j};
        }
        for(int i=0;i<66;i++) out[i].words.w0=out[i].words.w1=0xA5A5A5A5;
        Gfx *end=func_15043384(IN.queue ? out+1 : 0);
        if(error || calls!=cases[k].count) return 10+error;
        if(end!=(IN.queue ? out+1+cases[k].words/2 : 0)) return 20;
        if(D_80090060.resource!=cases[k].resource || D_80090060.width!=32 || D_80090060.height!=32) return 21;
        if(D_80085CD0!=IN.tick+1 || D_800CBD64 || D_800CBD68 || D_800CBD78 || D_800CBD74) return 22;
        if(D_800CBD60!=255 || D_800CBD61!=255 || D_800CBD62!=255 || D_800CBD63!=255) return 23;
        if(D_800CBD6C || D_800CBD6D || D_800CBD6E || D_800CBD6F!=128) return 24;
        if(D_800CBD70!=10 || D_800CBD72!=10 || D_800CBD80!=1.0f) return 25;
        for(int i=0;i<132;i++) {
            u32 word=i>=2 && i<cases[k].words+2 ? cases[k].data[i-2] : 0xA5A5A5A5;
            if(word==0x800859A0) word=(u32)&D_800859A0;
            if ((i%2 ? out[i/2].words.w1 : out[i/2].words.w0)!=word) return 26;
        }
    }
    return 0;
}
""").replace('FIXTURES',array(fixtures))+START
def native(source, opt='-O2', expect=0):
    with tempfile.TemporaryDirectory() as temp:
        src,exe=Path(temp)/'queue.c',Path(temp)/'queue'
        src.write_text(source)
        proc=subprocess.run([*native_command(opt),'-mstackrealign','-fno-strict-aliasing','-fno-builtin',str(src),'-o',str(exe)],cwd=ROOT,capture_output=True,text=True)
        assert proc.returncode==0,proc.stderr[:1500]
        q=subprocess.run([str(exe)],timeout=5)
        assert q.returncode==expect,(opt,q.returncode)


MUTATIONS = [
 ('entry->x + 1','entry->x + 2',12),
 ('entry->x -= width >> 1;','entry->x -= width >> 2;',12),
 ('D_80090060.height = 16;', 'D_80090060.height = 8;',12),
 ('pulse = 10 - pulse;', 'pulse = 9 - pulse;',12),
 ('D_800CBD6F = 128;', 'D_800CBD6F = 127;',24),
 ('0x00504240', '0x00504241',26),
 ('D_80090060.width = 32;','D_80090060.width = 31;',21)]
