"""Exercise pivot lift transitions and audit the complete unguarded IDO instruction stream."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
s32 D_800BE9F0,D_800BE9E4=1;
s8 D_8008FD8C=2;
struct127 D_800CC2D0[26];
f32 D_800A3000=40000,D_800A3108=10000,D_800A310C=329,D_800A3110=549,D_800A3114=5625;
f32 D_800A3118=10000,D_800A311C=419,D_800A3120=10000,D_800A3124=.03f,D_800A3128=.2f;
f32 D_800A312C=.1f,D_800A3130=.1f,D_800A3134=.05f;
static PivotLift actor;
static u8 links[2][128];
static int calls, starts, sounds;
void func_15117DA4(TransformState15117DA4 *r,f32 x,f32 y,f32 z,f32 out[3]){
    if(r!=&actor.transform || x!=-13 || y!=76 || z!=354)__builtin_trap();
    calls++;
    out[0]=r->angleX;out[1]=100.5f;out[2]=-10.5f;
}
void func_15060A30(s32 n,struct127 *p){
    if(n!=363 || p!=D_800CC2D0+1)__builtin_trap();
    starts++;
}
s32 func_15114D24(u8 *a,s32 id,s32 volume,s16 pitch,s16 range,s32 flags){
    if(a!=(u8 *)&actor || volume!=32000 || pitch!=1500 || range!=3500)__builtin_trap();
    if((!sounds && (id!=1208 || flags)) || (sounds && (id!=20 || flags!=4)))__builtin_trap();
    return ++sounds;
}
int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
int main(void){
    int i;
    for(i=0;i<2;i++){
        D_800CC2D0[i].unk31C=(void *)links[i];
        D_800CC2D0[i].y_position=45;
        *(s16 *)((u8 *)&D_800CC2D0[i]+230)=55;
        ((f32 *)((u8 *)&actor+44))[i]=1;
    }
    *(f32 *)((u8 *)&actor+52)=1;
    ((u8 *)D_800CC2D0)[101]=1;
    func_15117F3C(&actor);
    if(calls || actor.packed)return 1;
    D_800BE9F0=1;
    func_15117F3C(&actor);
    if(calls!=3 || starts!=1 || actor.packed!=0x3103 || actor.flags!=2 || links[1][107]!=1)return 2;
    if(*(s16 *)(links[1]+110)!=100 || *(s16 *)(links[1]+112)!=-10)return 3;
    D_800BE9E4=60;
    func_15117F3C(&actor);
    if(actor.packed!=3 || links[1][107]!=1)return 4;
    actor.acceleration=.2f;actor.speed=31;actor.transform.angleX=11;
    func_15117F3C(&actor);
    if(actor.transform.angleX!=40 || actor.flags!=3 || links[1][107] || sounds!=2)return 5;
    actor.transform.angleX=.05f;
    func_15117F3C(&actor);
    if(actor.transform.angleX || actor.flags || actor.speed || actor.acceleration)return 6;
    actor.flags=4;calls=0;
    func_15117F3C(&actor);
    if(links[1][107]!=3 || calls!=2 || actor.flags!=4 || actor.packed!=3)return 7;
    func_15117F3C(&actor);
    return links[1][107]!=4 || actor.packed!=2 || starts!=2 || sounds!=2;
}
"""


def check(source,conker):
    text=source.read_text()
    body="""#include <ultra64.h>
#include "structs.h"
extern s32 D_800BE9F0,D_800BE9E4;
extern struct127 D_800CC2D0[26];
s32 func_15114D24(u8 *, s32, s32, s16, s16, s32);
"""
    end=text.index('} TransformState15117DA4;')
    body+=text[text.rindex('typedef struct {',0,end):end+len('} TransformState15117DA4;')]
    body+='\nvoid func_15117DA4(TransformState15117DA4 *,f32,f32,f32,f32 *);\n'
    body+=text[text.index('extern s8 D_8008FD8C;',end):text.index('#undef PIVOT_LINK')]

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
        fn = funcs['func_15117F3C']
        pos = fn['value']
        assert fn['size'] == 2608
        body = bytearray(text[pos:pos+2608])
        subprocess.run(['mips-linux-gnu-objcopy','-j','.rodata','-O','binary','owner.o','constants.bin'],cwd=p,check=True)
        rom=(conker/'conker.us.bin').read_bytes()
        orig=rom[0x1453ec:0x145e1c]
        table=struct.unpack('>65I',(p/'constants.bin').read_bytes()[:260])
        assert tuple(v-pos+0x15117f3c for v in table)==struct.unpack('>65I',rom[0x247ac4:0x247bc8])
        bindings = {}
        for off, entries in relocs.items():
            if not pos <= off < pos+2608:
                continue
            ((kind, name),) = entries
            val = 0x10003c40 if name=="allocate_memory" else 0x800a3004 if name==".rodata" else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            if name=='.rodata':
                bindings[off-pos]=kind
            struct.pack_into('>I', body, off-pos, value+delta)
        assert bindings=={76:'R_MIPS_HI16',84:'R_MIPS_LO16'}
        assert sum(body[i:i+4]!=orig[i:i+4] for i in range(0,2608,4))==200
        audit(p,orig,body)
        dest.write_bytes(body)


def audit(p,retail,raw):
    """Verify the delayed radius reload and closed FP register changes, including branch destinations."""
    import re
    def decode(blob):
        (p/'code.bin').write_bytes(blob)
        text=subprocess.check_output(['mips-linux-gnu-objdump','-D','-z','-bbinary',
                                      '-mmips:4300','-EB','code.bin'],cwd=p,text=True)
        return [line.split('\t',2)[2] for line in text.splitlines() if line.count('\t')>=2]
    a,b=decode(retail),decode(raw)
    assert len(a)==len(b)==652
    for i in range(652):
        j=i
        rename={}
        if i<=170:
            rename={2:12,12:14,14:16,16:18,18:2}
            if i>=166:
                j=166+(i-165)%5
        elif 184<=i<=302:
            j=i+1
            rename={14:16,16:18}
        elif 303<=i<=305:
            j=184 if i==303 else i
            rename={18:10,10:14}
        ins=re.sub(r'\$f(\d+)',lambda m:'$f'+str(rename.get(int(m[1]),int(m[1]))),b[j])
        if i in (199,214,232,245,261,317):
            op,target=ins.rsplit(',',1)
            ins=op+','+hex(int(target,16)-4)
        assert ins==a[i],(i,ins,a[i])


if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_142560.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native pivot lift cases and unguarded IDO owner passed')
