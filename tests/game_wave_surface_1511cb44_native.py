"""Check surface categories, phase, vertex colors, texture rotation and raw IDO output."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
f32 D_800A31F4=22000.0f,D_800A31F8=.453f,D_800A31FC=.1f;
s32 D_800BE9E4=1,D_800BE9F0,D_800902D8=1234;
u8 D_800BE9C0;
static WaveSurface mesh;
static Vtx dst[2][3],src[3];
static u32 pool[3][8];
static int calls,created,rotations;
s32 allocate_memory(s32 n,s32 a,s32 b,s32 c){
    int sizes[]={28,3,12};
    if(calls>=3 || n!=sizes[calls] || a!=1 || b || c)__builtin_trap();
    return (s32)pool[calls++];
}
f32 func_150489B0(u8 angle){return angle==0 ? 1.0f : -1.0f;}
s32 func_15195FB0(u8 *m,s32 id,s32 a,s32 b,s32 c,s32 d,s32 e){
    if(m!=(u8 *)&mesh || id!=1234 || a || b || c || d || e!=8)__builtin_trap();
    created++;
    return 456;
}
void func_15094AB8(Vtx *v,s16 *uv,s32 n,f32 a,s32 w,s32 h){
    if(v!=dst[1] || n!=3 || w!=32 || h!=32 || uv[0]!=-2 || uv[1]!=3)__builtin_trap();
    if(a!=(rotations ? 359.875f : 0.0f))__builtin_trap();
    rotations++;
}
int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
int main(void){
    WaveSurfaceState *s;
    mesh.buffers[0]=dst[0];mesh.buffers[1]=dst[1];mesh.base=src;
    mesh.count=3;mesh.variant=242;mesh.x=3;mesh.y=5;
    src[0].v.ob[2]=22000;src[1].v.ob[2]=11990;src[2].v.ob[2]=12000;
    src[0].v.tc[0]=8190;src[0].v.tc[1]=8195;
    func_1511CB44(&mesh);
    if(calls || mesh.state)return 1;
    D_800BE9F0=4;
    func_1511CB44(&mesh);
    s=mesh.state;
    if(calls!=2 || s->phase[1]!=(u8)1001 || s->angle!=(u16)-237 || s->pulse)return 2;
    if(dst[0][0].v.ob[1]!=105 || dst[0][1].v.ob[2]!=11991 || dst[0][2].v.ob[2]!=12000)return 3;
    if(dst[0][0].v.cn[0]!=255 || dst[0][1].v.cn[1]!=222 || dst[0][2].v.cn[2]!=190)return 4;
    calls=0;mesh.state=0;mesh.variant=241;
    func_1511CB44(&mesh);
    if(!mesh.state->pulse || mesh.alpha!=50 || mesh.state->fade!=2 || created)return 5;
    calls=0;mesh.state=0;mesh.variant=254;D_800BE9F0=19;D_800BE9C0=1;
    func_1511CB44(&mesh);
    s=mesh.state;
    if(calls!=3 || s->handle!=456 || s->angle!=(u16)-601 || s->rotation!=.453f)return 6;
    if(dst[1][0].v.ob[1]!=41 || dst[1][0].v.ob[0]!=3)return 7;
    s->rotation=359.875f;
    func_1511CB44(&mesh);
    return rotations!=2 || created!=1 || calls!=3 || s->rotation<.327f || s->rotation>.329f;
}
"""

def check(source,conker):
    text = source.read_text()
    if 'void func_1511CB44(' not in text:
        origin = text.index('void func_1511CB2C(')
        text = text[:text.index('\n}', origin) + 2] + '\n' + source.with_name('wave_surface.c').read_text()
    body="""#include <ultra64.h>
extern u8 D_800BE9C0;
extern s32 D_800BE9E4,D_800BE9F0;
extern f32 D_800A31F4;
s32 allocate_memory(s32,s32,s32,s32);
s32 func_15195FB0(u8 *,s32,s32,s32,s32,s32,s32);
f32 func_150489B0(u8);
"""
    body+=text[text.index('void func_1511CB2C('):text.index('\n}',text.index('void func_1511CB44('))+2]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        for opt in ('-O0','-O2'):
            subprocess.run(['gcc','-m32','-msse2','-mfpmath=sse',opt,'-fno-strict-aliasing','-DF3DEX_GBI_2',
                '-D_LANGUAGE_C','-D_FINALROM','-Iinclude','-Iinclude/2.0L','-Iinclude/2.0L/PR',
                str(p/'probe.c'),'-nostdlib','-static','-ffreestanding','-fno-pie','-o',str(p/'probe')],cwd=conker,check=True)
            subprocess.run([str(p/'probe')],check=True)

def compile_raw(source, conker, dest, manifest=None):
    """Resolve the raw IDO owner without applying retail word guards."""
    import sys
    import struct
    import shutil
    sys.path.insert(0, str(conker.parent))
    from tools.pad_generated_object import parse_object
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        split = 'void func_1511CB44(' not in source.read_text()
        unit = source.with_name('wave_surface.c') if split else source
        shutil.copyfile(unit, p/'owner.c')
        (p/'include').symlink_to(conker/'include')
        flags = ('-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared '
                 '-Wab,-r4300_mul -D_LANGUAGE_C -D_FINALROM -DF3DEX_GBI_2 -D_MIPS_SZLONG=32 '
                 '-woff 649,838 -I . -I include -I include/2.0L -I include/2.0L/PR '
                 '-I include/libc -O2 -g3 -mips2 -o32').split()
        (p/'ido').symlink_to(conker.parent/'ido/ido5.3_recomp')
        subprocess.run(['./ido/cc', *flags, '-o', 'owner.o', 'owner.c'], cwd=p, check=True, capture_output=True)
        text, funcs, relocs = parse_object(p/'owner.o')
        fn = funcs['func_1511CB44']
        pos = fn['value']
        assert fn['size'] == 2128
        body = bytearray(text[pos:pos+2128])
        subprocess.run(['mips-linux-gnu-objcopy','-j','.rodata','-O','binary','owner.o','constants.bin'],cwd=p,check=True)
        # Earlier callbacks can add switch tables ahead of these two compact literals.
        first, = struct.unpack_from('>H',body,968+2)
        second, = struct.unpack_from('>H',body,976+2)
        assert second == first+4
        assert (p/'constants.bin').read_bytes()[first:second+4]==struct.pack('>ff',0.81,12000)
        bindings = {}
        for off, entries in relocs.items():
            if not pos <= off < pos+2128:
                continue
            ((kind, name),) = entries
            val = 0x10003c40 if name=="allocate_memory" else (0x800a3200-first) if name==".rodata" else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            if name=='.rodata':
                bindings[off-pos]=kind
            struct.pack_into('>I', body, off-pos, value+delta)
        orig = (conker/'conker.us.bin').read_bytes()[0x149ff4:0x14a844]
        import csv
        # Only the two literal addresses need retail storage bindings.
        # The texture rotation arguments must already use the correct stack slots.
        assert bindings == {964: 'R_MIPS_HI16', 968: 'R_MIPS_LO16',
                            972: 'R_MIPS_HI16', 976: 'R_MIPS_LO16'}
        with (manifest or conker/'retail_word_patches.us.csv').open() as stream:
            rows = [row for row in csv.DictReader(stream) if row['function'] == 'func_1511CB44']
        if split:
            # The dedicated unit owns exactly these two constants at offsets 0 and 4.
            assert not rows and first == 0 and second == 4
            assert body == orig
            dest.write_bytes(body)
            return
        assert len(rows) == len(bindings)
        for row, (offset, kind) in zip(sorted(rows, key=lambda r: int(r['offset'], 0)),
                                       sorted(bindings.items())):
            symbol = 'D_800A3200' if offset < 972 else 'D_800A3204'
            assert int(row['offset'], 0) == offset
            assert row['expected_relocations'] == kind + ':.rodata'
            assert row['replacement_relocations'] == kind + ':' + symbol
            word, = struct.unpack_from('>I', text, pos + offset)
            assert int(row['expected'], 0) == word
            assert int(row['replacement'], 0) == word & 0xFFFF0000
        assert body == orig
        dest.write_bytes(body)

if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_142560.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native wave surface cases and unguarded IDO owner passed')
