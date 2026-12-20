"""Check view matrix camera modes and audit the unpatched IDO instruction schedule."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
static f32 gains[4][96];
f32 (*D_800BE628)[96] = gains;
u8 D_800BE9C0;
static Mtx view[4];
Mtx *D_800DC2A0[2] = {view, view};
static ViewOffset samples[2];
void *D_800DC280[4] = {samples};
LookAt D_800D9B90[2];
ViewOffset D_800DCDE0[4];
f32 D_800DC2C0[4][26];
static struct108 c;
static u8 state[512], player[512];
static int pulse, reset, rot, trans, shakes, look, cat, smooth;
static f32 lastRoll, target, limit;
#define AT(t,n) (*(t *)((u8 *)&c+(n)))
#define CHECK(x) do { if (!(x)) __builtin_trap(); } while (0)
f32 sinf(f32 x){__asm__("fsin":"=t"(x):"0"(x));return x;}
f32 cosf(f32 x){__asm__("fcos":"=t"(x):"0"(x));return x;}
f32 sqrtf(f32 x){__asm__("fsqrt":"=t"(x):"0"(x));return x;}
void func_150495B0(f32 *a,f32 b,f32 *d,f32 e,f32 f,f32 g){
    smooth++; target=b; limit=f; *a=b;
}
void func_1512523C(struct108 *p){CHECK(p==&c);}
void func_15125594(struct108 *p){CHECK(p==&c);}
void func_150491EC(ViewPoint *a,ViewPoint *b,ViewPoint *d){
    d->x=3; d->y=0; d->z=4;
}
void func_15047B80(Mtx *m,LookAt *l,f32 x,f32 y,f32 z,f32 a,f32 b,f32 d,f32 e,f32 f,f32 g){
    CHECK(m==view+2 && l==D_800D9B90+1 && !e && f==1 && !g);
    CHECK(x==12 && a==((AT(u32,44)&0x40020)?10:20));
    look++;
}
void func_1512D070(u8 *p){pulse++;}
void func_1512D368(s32 p){reset++;}
void func_1512D2F8(u8 *p){shakes++;}
void func_150A7DF0(Mtx *m,f32 x,f32 y,f32 z){lastRoll=z;rot++;}
void func_150A7D00(volatile s16 *m,f32 x,f32 y,f32 z){trans++;}
void func_150A8050(f32 m[4][4],f32 x,f32 y,f32 z){CHECK(y==15 && !z);}
f32 func_15048FC8(ViewPoint *p){return 195;}
f32 func_150484A0(f32 y,f32 x){CHECK(!y && x==5);return 0;}
void guMtxCatL(Mtx *a,Mtx *b,Mtx *out){CHECK(a==out);cat++;}
void guMtxXFMF(f32 m[4][4],f32 x,f32 y,f32 z,f32 *a,f32 *b,f32 *d){
    CHECK(!x && !y && z==1); *a=1; *b=2; *d=3;
}
static void run(u32 mode){
    look=pulse=reset=rot=trans=shakes=cat=smooth=0;
    AT(u32,44)=mode;
    AT(f32,0x5EC)=8;
    AT(f32,0x854)=0;
    func_1512C490(&c);
    CHECK(look==1 && AT(f32,0x2E0)==20 && AT(f32,0x2EC)==12);
}
int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
int main(void){
    AT(u8 *,976)=player; AT(u8 *,980)=state;
    AT(f32,0x2F8)=12; AT(f32,0x2BC)=20; AT(f32,0x2A4)=10;
    AT(u8,572)=1; c.unk23D=2; D_800BE9C0=1;
    run(0x80000);
    CHECK(pulse==1 && reset==1 && !rot && !cat);
    run(0x40000);
    CHECK(pulse==1 && !reset && rot==1 && cat==1 && lastRoll==8);
    state[407]=1;
    AT(u8,0x84D)=2; AT(u8,0x84E)=1;
    samples[1].rotation.x=4; samples[1].position.z=11;
    run(0);
    CHECK(cat==3 && !pulse && !reset && rot==2 && trans==1 && shakes==1);
    CHECK(AT(f32,0x5EC)==10 && AT(f32,0x868)==11 && *(f32 *)(state+312)==3);
    state[407]=0;
    *(f32 *)(player+196)=16;
    run(128);
    CHECK(smooth==1 && !target && limit==8 && cat==3 && trans==1);
    AT(s16,664)=-1;
    run(128);
    CHECK(target==4 && limit==8);
    AT(u32,0x5F0)=128;
    run(1);
    CHECK(target==8 && limit==4 && rot==2 && pulse==1);
    run(64);
    CHECK(!target);
    run(0x8000);
    CHECK(rot==1 && cat==3);
    run(0x40020);
    CHECK(!smooth && !trans && cat==2);
    return 0;
}
"""

def check(source,conker):
    body=source.read_text().split('extern f32 D_800A36C0')[0]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        for opt in ('-O0','-O2'):
            subprocess.run(['gcc','-m32','-msse2','-mfpmath=sse',opt,'-fno-strict-aliasing','-DF3DEX_GBI_2',
                '-D_LANGUAGE_C','-D_FINALROM','-Iinclude','-Iinclude/2.0L','-Iinclude/2.0L/PR',
                str(p/'probe.c'),'-nostdlib','-static','-ffreestanding','-fno-pie','-o',str(p/'probe')],cwd=conker,check=True)
            subprocess.run([str(p/'probe')],check=True)

def compile_raw(source, conker, dest):
    """Resolve the raw IDO owner without applying retail word guards."""
    import sys
    import struct
    import shutil
    sys.path.insert(0, str(conker.parent))
    from tools.pad_generated_object import parse_object
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        shutil.copyfile(source, p/'owner.c')
        (p/'include').symlink_to(conker/'include')
        flags = ('-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared '
                 '-Wab,-r4300_mul -D_LANGUAGE_C -D_FINALROM -DF3DEX_GBI_2 -D_MIPS_SZLONG=32 '
                 '-woff 649,838 -I . -I include -I include/2.0L -I include/2.0L/PR '
                 '-I include/libc -O2 -g3 -mips2 -o32').split()
        (p/'ido').symlink_to(conker.parent/'ido/ido5.3_recomp')
        subprocess.run(['./ido/cc', *flags, '-o', 'owner.o', 'owner.c'], cwd=p, check=True, capture_output=True)
        text, funcs, relocs = parse_object(p/'owner.o')
        fn = funcs['func_1512C490']
        pos = fn['value']
        assert fn['size'] == 3040
        body = bytearray(text[pos:pos+3040])
        subprocess.run(['mips-linux-gnu-objcopy','-j','.rodata','-O','binary','owner.o','constants.bin'],cwd=p,check=True)
        rom=(conker/'conker.us.bin').read_bytes()
        orig=rom[0x159940:0x15a520]
        assert (p/'constants.bin').read_bytes()==rom[0x248160:0x248180]
        addresses={'sinf':0x15047d60,'cosf':0x15047c00,'.rodata':0x800a36a0,'guMtxCatL':0x151f00e0,'guMtxXFMF':0x151f0140}
        bindings = {}
        for off, entries in relocs.items():
            if not pos <= off < pos+3040:
                continue
            ((kind, name),) = entries
            val = addresses[name] if name in addresses else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            if name=='.rodata':
                bindings[off-pos]=kind
            struct.pack_into('>I', body, off-pos, value+delta)
        assert len(bindings)==16
        assert sum(body[i:i+4]!=orig[i:i+4] for i in range(0,3040,4))==17
        audit(p,orig,body)
        dest.write_bytes(body)


def audit(p,retail,raw):
    """Only independent setup instructions for the look-at call change position."""
    order=list(range(760))
    for cycle in ((244,247),(269,270),(272,274,273),(278,280),(281,282),
                  (284,287,285,286),(290,293)):
        for j,k in zip(cycle,cycle[1:]+cycle[:1]):
            order[j]=k
    for j,k in enumerate(order):
        assert raw[j*4:j*4+4]==retail[k*4:k*4+4],(j,k)


if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_159940.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native view matrix cases and unguarded IDO owner passed')
