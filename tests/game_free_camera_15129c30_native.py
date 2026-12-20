"""Test free camera controls and verify the IDO float register permutation."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
s32 D_800BEA08=1;
f32 D_80089560[4],D_80089570[4],D_80089580[4];
static struct108 camera;
static struct { u16 buttons; s8 x,y; } pad;
static int queries;
#define FIELD(t,n) (*(t *)((u8 *)&camera+(n)))

f32 sinf(f32 x){__asm__("fsin":"=t"(x):"0"(x));return x;}
f32 cosf(f32 x){__asm__("fcos":"=t"(x):"0"(x));return x;}
f32 sqrtf(f32 x){__asm__("fsqrt":"=t"(x):"0"(x));return x;}
void func_1510E7A4(s32 a,s32 b,s32 c,s32 d,s32 e,s32 f,f32 x,f32 y,f32 z,
                   f32 y2,u16 mask,s32 flags,f32 bottom,f32 y3){
    s32 p=(s32)&camera;
    if(a!=p+0x644 || b!=p+0x648 || !c || d!=p+0x360 || e!=p+0x640 || f)__builtin_trap();
    if(x!=camera.unk2F8 || y!=camera.unk2FC || z!=camera.unk300 || y!=y2 || y!=y3 ||
       mask || flags || bottom!=-10000.0f)__builtin_trap();
    queries++;
}
int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
int main(void){
    camera.unk23D=2;
    camera.unk36C=&pad.buttons;
    FIELD(f32,0x394)=42;
    pad.x=-4;pad.y=4;
    func_15129C30(&camera);
    if(camera.unk37C || camera.unk300 || camera.unk2C4!=-600 || FIELD(f32,0x394)!=42)return 1;
    pad.x=0;pad.y=80;pad.buttons=R_CBUTTONS|U_CBUTTONS;
    func_15129C30(&camera);
    if(camera.unk300!=-49 || camera.unk2F8!=.4f || camera.unk2FC!=.2f || camera.unk2C4!=-649)return 2;
    pad.x=80;pad.y=0;pad.buttons=Z_TRIG|L_CBUTTONS|A_BUTTON|D_CBUTTONS;
    camera.unk388=-89;FIELD(f32,0x5EC)=-43;
    D_80089560[2]=40;D_80089570[2]=100;D_80089580[2]=8;
    func_15129C30(&camera);
    if(camera.unk37C!=-1 || camera.unk388!=-89.5f || FIELD(f32,0x5EC)!=-45)return 3;
    if(D_80089560[2]!=40 || D_80089570[2]!=100 || D_80089580[2]!=8 || camera.unk2FC!=-40)return 4;
    camera.unk36A=D_JPAD;camera.unk5F0=123;
    pad.buttons=B_BUTTON|Z_TRIG|R_CBUTTONS;
    func_15129C30(&camera);
    if(FIELD(u32,0x5F0)!=0x8000007b || FIELD(f32,0x394)!=-1 || camera.unk37C!=-1)return 5;
    camera.unk388=89;FIELD(f32,0x5EC)=44;pad.x=-80;
    func_15129C30(&camera);
    if(camera.unk5F0!=123 || camera.unk37C || camera.unk388!=89.5f || FIELD(f32,0x5EC)!=45)return 6;
    if(FIELD(f32,0x394)!=-1 || camera.unk380 || camera.unk3A0 || D_80089560[2])return 7;
    camera.unk36A=0;pad.buttons=0;pad.x=5;pad.y=-5;
    func_15129C30(&camera);
    return queries!=6 || camera.unk37C>=0 || D_80089580[2] || D_80089570[2] || D_80089560[0];
}
"""


def check(source,conker):
    body=source.read_text().split('void func_1512A360(')[0]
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
        fn = funcs['func_15129C30']
        pos = fn['value']
        assert fn['size'] == 1840
        body = bytearray(text[pos:pos+1840])
        subprocess.run(['mips-linux-gnu-objcopy','-j','.rodata','-O','binary','owner.o','constants.bin'],cwd=p,check=True)
        rom=(conker/'conker.us.bin').read_bytes()
        orig=rom[0x1570e0:0x157810]
        assert (p/'constants.bin').read_bytes()==rom[0x2480e0:0x248110]
        addresses={'sinf':0x15047d60,'cosf':0x15047c00,'.rodata':0x800a3620}
        bindings = {}
        for off, entries in relocs.items():
            if not pos <= off < pos+1840:
                continue
            ((kind, name),) = entries
            val = addresses[name] if name in addresses else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            if name=='.rodata':
                bindings[off-pos]=kind
            struct.pack_into('>I', body, off-pos, value+delta)
        assert len(bindings)==24
        assert sum(body[i:i+4]!=orig[i:i+4] for i in range(0,1840,4))==19
        audit(p,orig,body)
        dest.write_bytes(body)


def audit(p,retail,raw):
    """Only FP register names change. In particular both paths must reach the correct yaw store."""
    import re
    def decode(blob):
        (p/'code.bin').write_bytes(blob)
        text=subprocess.check_output(['mips-linux-gnu-objdump','-D','-z','-bbinary',
                                      '-mmips:4300','-EB','code.bin'],cwd=p,text=True)
        return [line.split('\t',2)[2] for line in text.splitlines() if line.count('\t')>=2]
    a,b=decode(retail),decode(raw)
    assert len(a)==len(b)==460
    for i,ins in enumerate(b):
        if i in (114,116,131,133,147,226,244):
            ins=ins.replace('$f16','$f12')
        if i in (202,204,207,209,210,211,331,333,336,338,339,340):
            ins=re.sub(r'\$f(2|12)\b',lambda m:'$f16' if m[1]=='2' else '$f2',ins)
        assert ins==a[i],(i,ins,a[i])


if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_1570E0.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native free camera cases and unguarded IDO owner passed')
