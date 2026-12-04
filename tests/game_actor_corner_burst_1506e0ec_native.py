"""Actual SDK32 objects, separate caller TU and independent complete byte vectors."""
from pathlib import Path
import hashlib,json,shutil,struct,subprocess,tempfile
from tools.experiments import game_actor_corner_burst_1506e0ec_match as p
from tools.tests import game_actor_corner_burst_1506e0ec_execution as e
from tools.tests.game_actor_corner_burst_1506e0ec_programs import LABEL
REGIONS=tuple((a,812)for a in e.ACTORS)+tuple((a,64)for a in e.MATRICES)+((e.MARK,16),(e.SLOT,4),(e.PAGE,1))+tuple((a,4)for a in e.COEFFICIENTS)
canonical=lambda memory:bytes(memory[a+i]for a,n in REGIONS for i in range(n))
PREFIX='''#include <ultra64.h>
#include "structs.h"
extern struct127 *D_800D154C;
extern f32 D_80099D98,D_80099D9C;
void func_150A7960(f32 *,f32,f32,f32,f32 *,f32 *,f32 *);
s32 func_151875E0(f32,f32,f32,s32,s32,s32,f32,f32);
void func_151700D8(f32 *,f32,f32,s32,f32,s32,s32,s32,u8,s32);
void func_1506E0EC(void);
'''
def harness():
    text=(p.TOOLROOT/'tests/fixtures/game_actor_corner_quad_1506e2cc_harness.c').read_text()
    text=text.replace('extern void call_bridge(s32);','u32 N226_indirect;\nf32 D_80099D98,D_80099D9C;\nstatic f32 *lastOutputs[3];')
    text=text.replace('row[6],ordinal,observed[5][27]','row[7],ordinal,observed[9][27]')
    text=text.replace('0x800c3e78};','0x800c3e78,0x80099d98,0x80099d9c};').replace('812,812,64,64,16,4,1};','812,812,64,64,16,4,1,4,4};').replace('&D_800C3E78};','&D_800C3E78,(u8*)&D_80099D98,(u8*)&D_80099D9C};').replace('NBYTES=1773','NBYTES=1781').replace('i<7;','i<9;')
    text=text.replace('set(&D_800D154C,locate(be((u8 *)&D_800D154C),0));','set(&D_800D154C,locate(be((u8 *)&D_800D154C),0));set(&D_80099D98,be((u8*)&D_80099D98));set(&D_80099D9C,be((u8*)&D_80099D9C));')
    text=text.replace('else if(i==5)big(p,locate((u32)D_800D154C,1));at+=lengths[i];','else if(i==5)big(p,locate((u32)D_800D154C,1));else if(i>=7)big(p,get(regions[i]));at+=lengths[i];')
    start=text.index('static void effects(unsigned n)');end=text.index('\nvoid func_150A7960',start)
    text=text[:start]+'''static void effects(unsigned n) {
    unsigned j;static const u32 values[]={0,0x80000000u,1,0x80000001u,0x3e5b6db7u,0xbf000000u,0x7f800000u,0xff800000u,0x7fc12345u,0x7fa12345u};
    if(row[1]&1)D_800D154C=&actors[(n/2+row[5])&1];
    if(row[1]&2){for(j=0;j<2;j++){actors[j].unk1D4=(struct255*)matrices[((n+1)/2+j)&1];actors[j].unk180=70.f+n;actors[j].x_position=n*3.f+j;actors[j].z_position=-((f32)n)*5.f-j;actors[j].xz_scale=n*.25f+j;}D_800C3E78=n;set(&D_80099D98,values[(row[2]+n)%10]);set(&D_80099D9C,values[(row[2]+n+5)%10]);}
    if(row[1]&4)matrices[n&1][12]=n*.125f;
}'''+text[end:]
    text=text.replace('if(n>4 || !ox','if(n>7 || !(n&1) || !ox').replace('    effects(n);\n    for(i=0;','    lastOutputs[0]=ox;lastOutputs[1]=oy;lastOutputs[2]=oz;effects(n);\n    for(i=0;')
    pos=text.index('\nvoid func_151700D8')
    text=text[:pos]+'''
s32 func_151875E0(f32 x,f32 y,f32 z,s32 a,s32 b,s32 c,f32 d,f32 f) {
    u32 *o=observed[ordinal++];unsigned n=ordinal,i;
    if(n>8 || (n&1))exit(43);memset(o,0,27*4);o[0]=0x151875e0;o[1]=bits(x);o[2]=bits(y);o[3]=bits(z);o[4]=a;o[5]=b;o[6]=c;o[7]=bits(d);o[8]=bits(f);o[9]=D_800C3E78;o[10]=locate((u32)D_800D154C,1);o[11]=(csr()>>13)&3;
    effects(n);for(i=0;i<3;i++)*lastOutputs[i]=floating(0x3f000000u+n*16+i);environment(n);return (s32)0xa5abcdefu;
}
'''+text[pos:]
    text=text.replace('s32 c,s32 d,s32 e)','s32 c,u8 d,s32 e)').replace('if(ordinal!=5)','if(ordinal!=9)').replace('environment(5);','environment(9);')
    start=text.index('static unsigned bridge_calls;');end=text.index('__attribute__((used,externally_visible)) int main',start);text=text[:start]+text[end:]
    start=text.index('    for(i=0;i<256;++i)');end=text.index('    printf(',start);text=text[:start]+text[end:]
    text=text.replace('fread(row,4,6,f)!=6','fread(row,4,7,f)!=7').replace('decode();ordinal=0;','decode();ordinal=0;N226_indirect=row[6];').replace(' and 256 typed bridge calls','')
    return text
def main():
    e.prepare();native=p.O/'native';assert not native.exists();native.mkdir()
    for suffix in('runtime.c','runtime.h'):
        src=p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix);dst=native/('native_'+suffix);dst.write_bytes(src.read_bytes())
    (native/'harness.c').write_text(harness())
    corpus=[c for c in e.cases()if not c.connected and not c.neg_clear and c.pattern<8];vectors=native/'vectors.bin';rm=lambda n:(0,3,2,1)[n&3]
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',2*len(corpus)))
        for indirect in(0,1):
            for c in corpus:
                m=e.fixture(c);want=e.reference(m,c);f.write(struct.pack('<7I',c.gate,c.effects,c.pattern,c.fcsr,c.phase,c.seed,indirect));f.write(canonical(m));f.write(canonical({**m,**want['public']}));f.write(struct.pack('<I',len(want['calls'])))
                for(target,args),obs in zip(want['calls'],want['observations']):
                    if target==e.MATRIX:page,actor,csr=obs;values=(target,*args[:4],page,actor,rm(csr))
                    elif target==e.BURST:page,actor,csr=obs;values=(target,*args,page,actor,rm(csr))
                    else:quad,page,actor,csr=obs;values=(target,*args[1:],*quad,page,actor,rm(csr))
                    f.write(struct.pack('<27I',*(values+(0,)*(27-len(values)))))
                f.write(struct.pack('<I',rm(want['fcsr'])))
    source=(p.O/(LABEL+'-source.c')).read_text();a,b=p.function_span(source,p.FN);body=source[a:b]
    target=native/'target.c';target.write_text(PREFIX+body+'\n');caller=native/'caller.c';caller.write_text('#include <ultra64.h>\nextern u32 N226_indirect;\nvoid func_1506E0EC(void);\nvoid call_target(void){void(*volatile callback)(void)=func_1506E0EC;if(N226_indirect)callback();else func_1506E0EC();}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n226-native-'));shutil.copyfile(vectors,runroot/'vectors.bin');assert p.sha(vectors)==p.sha(runroot/'vectors.bin')
    def run(label,content,opt='-O2',lto=False,expected=0):
        src=native/(label+'-target.c');src.write_text(PREFIX+content+'\n');exe=native/(label+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(caller),str(native/'harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(native/(label+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr[-2000:])
        dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe)
        q=subprocess.run([str(dst),str(runroot/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        row=dict(label=label,exit=q.returncode,command=cmd,executions=2*len(corpus)if not expected else 0);print(json.dumps({k:v for k,v in row.items()if k!='command'}),flush=True);return row
    rows=[run(label,body,opt,lto)for label,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    controls=[('extent','extent = 270.0f','extent = 269.0f',42),('cached-height','point[1] = values.transform.height','point[1] = D_800D154C->unk180',42),('quad-order','point[0] = x','point[0] = z',42),('full-scale','4, D_800D154C->xz_scale,','4, D_800D154C->xz_scale * 0.5f,',42),('burst-mode','x, y, z, 30, 20, 7','x, y, z, 30, 21, 7',42),('coefficient-reload','values.transform.effectSecond, values.transform.effectFirst);','D_80099D9C, D_80099D98);',42),('loop-bound','end = &quad[12]','end = &quad[9]',43)]
    negatives=[]
    for label,old,new,code in controls:assert old in body;negatives.append(run(label,body.replace(old,new),expected=code))
    bad=native/'bad-result.c';bad.write_text(PREFIX+'s32 func_1506E0EC(void){return 0;}\n');q=subprocess.run(flags+['-fsyntax-only',str(bad)],cwd=p.R,capture_output=True,text=True);(native/'bad-result.log').write_text(q.stdout+q.stderr);assert q.returncode and 'conflicting types'in q.stderr
    report=dict(cases_per_profile=2*len(corpus),executions=8*len(corpus),profiles=rows,SDK32_struct127_and_aligned_float_matrix_backing=True,public_bytes_compared=1781,all9_calls_with_eight_burst_and_ten_emitter_lanes=True,direct_and_volatile_void_callback_in_separate_TU=True,strict_aliasing_trapping_UBSan=True,LTO_profile=True,rounding_modes=4,effective_semantic_controls=len(negatives),void_result_type_conflict_rejected=True,matrix_stub_matches_independent_ordered_formula=True,retained_output_and_public_mutations=True,hardware_FP_and_provider_implementations_not_claimed=True,vectors_sha256=p.sha(vectors),owned_temp_root=str(runroot),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
