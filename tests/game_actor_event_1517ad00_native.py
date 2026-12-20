"""Test the actor shape cache and account for raw IDO scheduling differences."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
MorphActor1517 D_800CC2D0[2];
s32 D_800D19A0[60], D_800DD460[2], D_800BE9E4=1;
u8 D_800BE9C0, D_800BEAC0;
s32 *D_800C4020[60];
u16 D_800C4310[60];
CacheDescriptor1517 D_800A7230[2]={{0,16,{2,1,1}},{58,7,{1,1,1}}};
static MorphState1517 state;
static CacheEntry1517 entries[16];
static CacheEntry1517 *rows[1];
static MorphPoint1517 points[2][2]={{{-5,0,9},{1,2,3}},{{4,15,-7},{4,6,8}}};
static Vtx out[2];
static s32 offset, allocations, frees, loads, flushes;
s32 func_150849A0(u8 *p){return 0;}
s32 allocate_memory(s32 n,s32 a,s32 b,s32 c){
    allocations++;
    return n==4?(s32)rows:(s32)entries;
}
void bzero(void *p,int n){while(n)((u8 *)p)[--n]=0;}
void func_10004074(void *p){frees++;}
void *func_1502B5C8(s32 *size,u32 depth,...){
    *size=12;
    return points[1-loads++];
}
void osWritebackDCache(void *p,s32 n){if(p==out&&n==32)flushes++;}
static int run(void){
    MorphActor1517 *actor=&D_800CC2D0[1];
    if(sizeof(*actor)!=0x32c)return 1;
    actor->state=&state;
    if(func_1517AD00(1,2,1)!=-1||allocations)return 2;
    D_800D19A0[0]=1;
    D_800C4020[0]=&offset;
    D_800C4310[0]=1;
    actor->buffers[0][0]=out;
    if(func_1517AD00(1,2,1)||allocations!=2||loads!=2||flushes!=1)return 3;
    if(state.weight!=0.5f||state.remaining!=3||entries[0].age!=3||entries[1].age!=3)return 4;
    if(out[0].v.ob[0]!=0||out[0].v.ob[1]!=7||out[0].v.ob[2]!=1)return 5;
    D_800BEAC0=1;
    if(func_1517AD00(1,2,1)||state.weight!=0.5f)return 6;
    D_800BEAC0=0;
    for(int i=0;i<3;i++)if(func_1517AD00(1,2,1))return 7;
    if(state.remaining||out[1].v.ob[2]!=8||flushes!=5||loads!=2)return 8;
    if(func_1517AD00(1,2,1)||state.previous!=1||flushes!=5)return 9;
    func_1517ABB0();
    return entries[1].age!=2||frees;
}
void _start(void){int r=run(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
"""


def check(source,conker):
    body=source.read_text()
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        for opt in ('-O0','-O2'):
            subprocess.run(['gcc','-m32','-mstackrealign','-mpreferred-stack-boundary=2','-msse2','-mfpmath=sse',opt,'-fno-strict-aliasing','-DF3DEX_GBI_2',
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
        fn = funcs['func_1517AD00']
        pos = fn['value']
        assert fn['size'] == 2040
        body = bytearray(text[pos:pos+2040])
        orig=(conker/'conker.us.bin').read_bytes()[0x1a81b0:0x1a89b0]
        for off, entries in relocs.items():
            if not pos <= off < pos+2040:
                continue
            ((kind, name),) = entries
            known={'bzero':0x100226f0,'allocate_memory':0x10003c40,'osWritebackDCache':0x10023d20}
            val = known[name] if name in known else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            struct.pack_into('>I', body, off-pos, value+delta)
        words=list(struct.unpack('>510I',body))
        for i in (48,118,128,148,157,198,240):
            words[i]-=1
        words[263]-=2
        for i in (183,208,223):
            words[i]+=1
        for i in (41,177,298,315,346,414):
            words[i]-=8
        for i in (307,340):
            words[i]+=24
        # Keep the allocated pointer in a2 through each null check.
        for i in (222,249):
            words[i]+=2<<16
            words[i+1]+=2<<21
        assert words[253]==0
        words[253]=0x00c02025
        words[267:269],words[270]=words[268:269]+words[270:271],words[267]
        # Move the clamp constant and loop offset into the two delay slots.
        assert words[287]==0 and words[304]==words[282]==0x3c013f80
        words[287],words[304]=words[282:284]
        assert words[303]>>26==22
        words[303]-=(16<<26)+1
        for i in (421,422):
            words[i]^=7<<11
        words[421],words[422]=words[422],words[421]
        for i in (423,424,441,442,455,456,472):
            words[i]^=7<<21
        for i in (436,450,464):
            fields=((words[i]>>16)^(words[i]>>11))&31
            words[i]^=(fields<<16)|(fields<<11)
        del words[282:284]
        words.insert(226,0x00c02025)
        assert struct.pack('>512I',*words,0,0,0)==orig
        dest.write_bytes(body)


if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_1A8060.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native actor morph cases and unguarded IDO owner passed')
