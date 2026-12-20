"""Compile the vertex job initializer, exercise it on i386 and bind raw IDO text."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
static VertexObject15177A94 model;
static Vtx vertices[4];
static VertexJob15177A94 job, prior;
static u8 phases[4], angles[4];
static f32 weights[4];
VertexJob15177A94 *D_800DD410[2];
u8 D_800DD418;
static int allocations, fail, mode, lookups, directions;
#define CHECK(x) do { if (!(x)) __builtin_trap(); } while (0)
s32 allocate_memory(s32 bytes,s32 a,s32 b,s32 c) {
    CHECK(a==1 && !b && !c);
    switch (++allocations) {
        case 1: CHECK(bytes==44); return fail ? 0 : (s32)&job;
        case 2: CHECK(bytes==model.count); return (s32)phases;
        case 3:
            if ((mode & 3)==2) {
                CHECK(bytes==model.count);
                return (s32)angles;
            }
            break;
        default: CHECK(allocations==4);
    }
    CHECK((mode & 4) && bytes==4*model.count);
    return (s32)weights;
}
VertexObject15177A94 *func_151149AC(s32 id) {
    CHECK(id==233 && D_800DD410[D_800DD418-1]==&job);
    lookups++;
    return &model;
}
f32 sinf(f32 a) { CHECK(a==0); return 0; }
f32 cosf(f32 a) { CHECK(a==0); return 1; }
f32 sqrtf(f32 a) { __asm__("fsqrt":"=t"(a):"0"(a)); return a; }
f32 func_150484A0(f32 x, f32 z) {
    CHECK(x==0 && (z==0 || z==40000 || z==160000));
    directions++;
    return 1.0f;
}
static void run(int flags) {
    mode=flags;
    allocations=lookups=directions=0;
    D_800DD418=1;
    D_800DD410[0]=&prior;
    D_800DD410[1]=0;
    func_15177410(flags,233,10,-20,30,0.0f,400,32.0f,-106,-15,1,2,3,245,246,247);
    if (fail) {
        CHECK(allocations==1 && D_800DD418==1 && !lookups && !D_800DD410[1]);
        return;
    }
    CHECK(lookups==1 && D_800DD418==2 && job.id==233 && job.flags==flags);
    CHECK(job.inPlace==(prior.id==233));
    CHECK(allocations==2+((flags&3)==2)+!!(flags&4));
    CHECK(job.parameters.range==400 && job.parameters.speed==-106);
    CHECK(job.parameters.frequency==-15 && !job.parameters.phase);
    CHECK(job.parameters.inverse==0.0625f && job.parameters.amplitude==32.0f);
    CHECK(!job.parameters.origin[0] && !job.parameters.origin[1] && !job.parameters.origin[2]);
}
int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
int main(void) {
    model.offset[0]=10; model.offset[1]=-20; model.offset[2]=30;
    model.original=vertices;
    fail=1; run(6);
    fail=0; run(1);
    CHECK(job.extra[0]==1 && job.extra[2]==3 && job.extra[3]==245 && job.extra[5]==247);
    prior.id=233;
    model.count=4;
    vertices[1].v.ob[2]=200;
    vertices[2].v.ob[2]=-200;
    vertices[3].v.ob[2]=400;
    run(6);
    CHECK(directions==4 && angles[0]==40 && angles[2]==40);
    CHECK(phases[0]==0 && phases[1]==226 && phases[2]==226 && phases[3]==196);
    CHECK(weights[0]==32 && weights[1]==8 && weights[2]==8 && weights[3]==0);
    run(22);
    CHECK(!directions && !angles[1] && !angles[2]);
    CHECK(phases[1]==226 && phases[2]==30 && weights[2]==8);
    return 0;
}
"""

def check(source,conker):
    body=source.read_text().split('/* Dispatch all')[0]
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
        fn = funcs['func_15177410']
        pos = fn['value']
        assert fn['size'] == 1668
        body = bytearray(text[pos:pos+1668])
        subprocess.run(['mips-linux-gnu-objcopy','-j','.rodata','-O','binary','owner.o','constants.bin'],cwd=p,check=True)
        rom=(conker/'conker.us.bin').read_bytes()
        orig=rom[0x1a48c0:0x1a4f44]
        assert (p/'constants.bin').read_bytes()==rom[0x24bc80:0x24bc94]+bytes(12)
        addresses={'sinf':0x15047d60,'cosf':0x15047c00,'.rodata':0x800a71c0,'allocate_memory':0x10003c40}
        bindings = {}
        for off, entries in relocs.items():
            if not pos <= off < pos+1668:
                continue
            ((kind, name),) = entries
            val = addresses[name] if name in addresses else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            if name=='.rodata':
                bindings[off-pos]=kind
            struct.pack_into('>I', body, off-pos, value+delta)
        assert len(bindings)==10
        assert body == orig
        dest.write_bytes(body)


if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_1A48C0.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native vertex job cases and unguarded IDO owner passed')
