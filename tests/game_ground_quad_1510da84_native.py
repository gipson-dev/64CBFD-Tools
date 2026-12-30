"""Check both quad sources and audit every unguarded IDO instruction."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
u8 D_800BE9C0;
s32 D_800BE9E4;
static u8 rec[0x130], owner[0x200];
static int calls, fallback, hit, reject;
#define AT(t,p,n) (*(t *)((p)+(n)))

f32 sqrtf(f32 x){__asm__("fsqrt":"=t"(x):"0"(x));return x;}
f32 func_15048A40(u8 a){return 1;}
f32 func_150489B0(u8 a){return 0;}
s32 func_150A3FC4(f32 x,f32 z,void *p,s16 *v,f32 *g){
    *g = 5;
    return hit;
}
void func_1510E7A4(void *a,s16 *v,f32 *g,void *b,void *c,void *d,
                   f32 x,f32 y,f32 z,f32 h,s32 n,s32 m,f32 low,f32 high){
    fallback++;
    *g = 5;
}
s32 func_1510E388(void *t,void *v,f32 *x,f32 *z){
    calls++;
    *x = *z = 0;
    return !reject;
}
static int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
static int main(void){
    AT(u8 *,rec,0x110)=owner;
    AT(f32,owner,0x180)=5;
    AT(f32,owner,0x14C)=2;
    AT(u16,owner,0x160)=100;
    AT(u16,owner,0x7A)=0xe000;
    func_1510DA84(rec);
    if(rec[0x123] || calls || AT(f32,rec,0x11C)!=5)return 1;
    owner[4]=0x25;
    func_1510DA84(rec);
    if(!rec[0x123] || rec[0x122]!=160 || AT(s16,rec,0x94)!=-100 || AT(s16,rec,0xb4)!=100)return 2;
    D_800BE9C0=1;
    D_800BE9E4=3;
    rec[0x124]=1;
    rec[0x122]=248;
    AT(u16,owner,0x7A)=0x2000;
    func_1510DA84(rec);
    if(rec[0x122]!=255 || AT(s16,rec,0xd0)!=-100 || AT(s16,rec,0x94)!=-100)return 3;
    rec[0x120]=1;
    owner[0x6e]=1;
    func_1510DA84(rec);
    if(rec[0x123] || calls!=2)return 4;
    owner[0x6e]=0;
    AT(u8 *,owner,0x94)=owner;
    AT(s16,owner,0x12)=900;
    rec[0x124]=0;
    reject=1;
    func_1510DA84(rec);
    if(rec[0x123] || fallback!=1 || calls!=3)return 5;
    hit=1;
    reject=0;
    func_1510DA84(rec);
    return rec[0x123]!=1 || rec[0x122]!=40 || fallback!=1 || calls!=4;
}
"""

def check(source,conker):
    body='#include <ultra64.h>\nextern u8 D_800BE9C0;'+source.read_text().split('extern u8 D_800BE9C0;')[1]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        for opt in ('-O0','-O2','-O3'):
            subprocess.run(['gcc','-m32','-msse2','-mfpmath=sse',opt,'-fno-strict-aliasing','-DF3DEX_GBI_2',
                '-D_LANGUAGE_C','-D_FINALROM','-Iinclude','-Iinclude/2.0L','-Iinclude/2.0L/PR',
                str(p/'probe.c'),'-nostdlib','-static','-ffreestanding','-fno-pie','-o',str(p/'probe')],cwd=conker,check=True)
            subprocess.run([str(p/'probe')],check=True)

def compile_raw(source, conker, dest, ledger=None):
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
        fn = funcs['func_1510DA84']
        pos = fn['value']
        assert fn['size'] == 1692
        body = bytearray(text[pos:pos+1692])
        subprocess.run(['mips-linux-gnu-objcopy','-j','.rodata','-O','binary','owner.o','constants.bin'],cwd=p,check=True)
        rom=(conker/'conker.us.bin').read_bytes()
        orig=rom[0x13af34:0x13b5d0]
        assert (p/'constants.bin').read_bytes()==rom[0x2477e0:0x247810]
        addresses={'.rodata':0x800a2d20}
        bindings = {}
        for off, entries in relocs.items():
            if not pos <= off < pos+1692:
                continue
            ((kind, name),) = entries
            val = addresses[name] if name in addresses else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            if name=='.rodata':
                bindings[off-pos]=kind
            struct.pack_into('>I', body, off-pos, value+delta)
        assert len(bindings)==20
        # The update and render callbacks are eight bytes apart.
        assert struct.unpack_from('>I4xI',rom,0x230EA4)==(0x1510DA84,0x1510E120)
        import csv
        with (ledger or conker/'retail_word_patches.us.csv').open() as stream:
            rows = [row for row in csv.DictReader(stream) if row['function']=='func_1510DA84']
        delta = [i for i in range(0,1692,4) if body[i:i+4]!=orig[i:i+4]]
        assert len(delta)==56 and [int(row['offset'],0) for row in rows]==delta
        for off,row in zip(delta,rows):
            raw = struct.unpack_from('>I',text,pos+off)[0]
            expected = int(row['expected'],0)
            replacement = int(row['replacement'],0)
            assert raw==expected
            spec = '+'.join(k+':'+n for k,n in relocs.get(pos+off,[])) or '-'
            assert row['expected_relocations']==row['replacement_relocations']==spec
            assert not row['insert_after'] and row['omit']=='false'
            # A register change at a literal load retains the same relocation.
            bound = struct.unpack_from('>I',body,off)[0]
            assert replacement + (bound-raw)==struct.unpack_from('>I',orig,off)[0]
        audit(p,orig,body)
        dest.write_bytes(body)


def audit(p,retail,raw):
    import re
    def decode(blob):
        (p/'code.bin').write_bytes(blob)
        text=subprocess.check_output(['mips-linux-gnu-objdump','-D','-z','-bbinary',
                                      '-mmips:4300','-EB','code.bin'],cwd=p,text=True)
        return [line.split('\t',2)[2] for line in text.splitlines() if line.count('\t')>=2]
    a,b=decode(retail),decode(raw)
    assert len(a)==len(b)==423
    # The height rejection and slope setup must match without rescheduling.
    assert b[120:134] == a[120:134]
    for i, ins in enumerate(b):
        if 8 <= i <= 39:
            ins=ins.replace('v1','v0')
        if 141 <= i <= 154:
            ins=re.sub(r'\$f(4|6|10)\b',lambda m:'$f'+{'4':'10','6':'4','10':'6'}[m[1]],ins)
            if i==154:
                ins=ins.replace('$f2,$f4,$f10','$f2,$f10,$f4')
        if i in (204,217):  # angle spill across the trig calls
            ins=ins.replace('76(sp)','80(sp)')
        if 190 <= i <= 303:
            ins=re.sub(r'\$f(6|10)\b',lambda m:'$f6' if m[1]=='10' else '$f10',ins)
        assert ins==a[i],(i,ins,a[i])


if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_13AE20.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native ground quad cases and unguarded IDO owner passed')
