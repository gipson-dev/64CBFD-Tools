"""SDK32 typed matrices/providers in separate TUs with strict-aliasing UBSan."""
from pathlib import Path
import json,shutil,struct,subprocess,tempfile
from tools.experiments import game_actor_matrix_effect_150afe64_match as p
from tools.tests import game_actor_matrix_effect_150afe64_execution as e
REGIONS=tuple((a,812)for a in e.ACTORS)+tuple((a,256)for a in e.MATRICES)+((e.MARK,16),(e.SLOT,4),(e.PAGE,1))
canonical=lambda memory:bytes(memory[a+i]for a,n in REGIONS for i in range(n))
PREFIX='#include <ultra64.h>\n#include "structs.h"\n'+p.DECLS+'\nvoid func_150AFE64(s32);\n'
def harness():
    text=(p.TOOLROOT/'tests/fixtures/game_actor_corner_quad_1506e2cc_harness.c').read_text();text=text[:text.index('void func_150A7960')]
    text=text.replace('extern void call_target(void);','extern void call_target(s32);\nu32 N227_indirect;\nstatic f32 *outputs[6];\nstatic unsigned output_count;').replace('extern void call_bridge(s32);','')
    text=text.replace('matrices[2][16]','matrices[2][64]').replace('row[6],ordinal,observed[5][27]','row[8],ordinal,observed[4][32]').replace('812,812,64,64,16,4,1','812,812,256,256,16,4,1').replace('NBYTES=1773','NBYTES=2157')
    start=text.index('static void effects(unsigned n)');text=text[:start]+'''
static void effects(unsigned n) {
    unsigned j,k;
    if(row[1]&1)D_800D154C=&actors[n&1];
    if(row[1]&2){for(j=0;j<2;j++){actors[j].unk1D4=(struct255*)matrices[(n+j)&1];actors[j].unique_id=(n*37+j*71)&255;}D_800C3E78=n;}
    if(row[1]&4)for(j=0;j<2;j++)for(k=0;k<4;k++)matrices[j][16*k+12]=n*.125f+k;
    if(row[1]&8)for(j=0;j<output_count;j++)*outputs[j]=floating(0x3f000000u+n*16+j);
}
void func_150A7960(f32 *m,f32 x,f32 y,f32 z,f32 *ox,f32 *oy,f32 *oz) {
    u32 *o=observed[ordinal++];unsigned i,n=ordinal;f32 out[3];
    if(n>2||!ox||!oy||!oz||ox==oy||oy==oz||ox==oz||output_count+3>6)exit(43);
    outputs[output_count++]=ox;outputs[output_count++]=oy;outputs[output_count++]=oz;
    memset(o,0,32*4);o[0]=0x150a7960;o[1]=locate((u32)m,1);o[2]=bits(x);o[3]=bits(y);o[4]=bits(z);o[5]=D_800C3E78;o[6]=locate((u32)D_800D154C,1);o[7]=(csr()>>13)&3;
    effects(n);
    if(row[4]){static const u32 values[]={0,0x80000000u,1,0x80000001u,0x3e5b6db7u,0xbf000000u,0x7f800000u,0xff800000u,0x7fc12345u,0x7fc56789u};set(ox,values[(row[2]+n)%10]);set(oy,values[(row[2]+n+1)%10]);set(oz,values[(row[2]+n+2)%10]);}
    else {for(i=0;i<3;i++){volatile f32 a=m[i]*x,b=m[i+4]*y,c=m[i+8]*z;volatile f32 ab=a+b,ct=c+m[i+12];out[i]=ab+ct;}*ox=out[0];*oy=out[1];*oz=out[2];}
    environment(n);
}
void func_150E1AB0(s32 a0,f32 a1,f32 a2,f32 a3,f32 a4,f32 a5,f32 a6,f32 a7,f32 a8,f32 a9,f32 a10,s16 a11,u16 a12,s8 a13,s16 a14,s16 a15,void *a16,u8 a17,u8 a18,s32 a19,u8 a20,u8 a21,f32 a22,f32 a23,f32 a24,f32 a25,f32 a26,f32 a27) {
    u32 *o=observed[ordinal++],sum=0;unsigned i;
    if(ordinal!=3)exit(43);memset(o,0,32*4);o[0]=0x150e1ab0;
    o[1]=a0;o[2]=bits(a1);o[3]=bits(a2);o[4]=bits(a3);o[5]=bits(a4);o[6]=bits(a5);o[7]=bits(a6);o[8]=bits(a7);o[9]=bits(a8);o[10]=bits(a9);o[11]=bits(a10);o[12]=a11;o[13]=a12;o[14]=a13;o[15]=a14;o[16]=a15;o[17]=locate((u32)a16,1);o[18]=a17;o[19]=a18;o[20]=a19;o[21]=a20;o[22]=a21;o[23]=bits(a22);o[24]=bits(a23);o[25]=bits(a24);o[26]=bits(a25);o[27]=bits(a26);o[28]=bits(a27);o[29]=D_800C3E78;o[30]=locate((u32)D_800D154C,1);o[31]=(csr()>>13)&3;
    for(i=1;i<=28;i++)sum+=o[i];effects(3);marker[0]^=sum;environment(3);
}
void func_150E2DB4(void *a0,u8 a1,s16 a2,s32 a3,f32 a4,f32 a5,f32 a6,f32 a7,f32 a8,f32 a9,s16 a10,s16 a11,u16 a12,u8 a13) {
    u32 *o=observed[ordinal++],sum=0;unsigned i;
    if(ordinal!=4)exit(43);memset(o,0,32*4);o[0]=0x150e2db4;o[1]=locate((u32)a0,1);o[2]=a1;o[3]=a2;o[4]=a3;o[5]=bits(a4);o[6]=bits(a5);o[7]=bits(a6);o[8]=bits(a7);o[9]=bits(a8);o[10]=bits(a9);o[11]=a10;o[12]=a11;o[13]=a12;o[14]=a13;o[15]=D_800C3E78;o[16]=locate((u32)D_800D154C,1);o[17]=(csr()>>13)&3;
    for(i=1;i<=14;i++)sum+=o[i];effects(4);marker[1]^=sum;environment(4);
}
__attribute__((used,externally_visible)) int main(int argc,char **argv) {
    FILE *f;u32 count,n,i,j,index,wanted[32],last;
    if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&count,4,1,f)!=1)return 41;
    for(index=0;index<count;index++) {
        if(fread(row,4,8,f)!=8||fread(initial,1,NBYTES,f)!=NBYTES||fread(expected,1,NBYTES,f)!=NBYTES||fread(&n,4,1,f)!=1)return 41;
        decode();ordinal=0;output_count=0;N227_indirect=row[7];setcsr(0x1f80|(rm(row[3])<<13));call_target((s32)row[6]);encode();
        if(ordinal!=n||memcmp(expected,actual,NBYTES)){for(i=0;i<NBYTES;i++)if(expected[i]!=actual[i])break;fprintf(stderr,"case %u public %u calls %u expected %u\\n",index,i,ordinal,n);return 42;}
        for(i=0;i<n;i++){if(fread(wanted,4,32,f)!=32)return 41;if(memcmp(wanted,observed[i],sizeof(wanted))){for(j=0;j<32;j++)if(wanted[j]!=observed[i][j])break;fprintf(stderr,"case %u callback %u field %u got %x expected %x\\n",index,i,j,observed[i][j],wanted[j]);return 42;}}
        if(fread(&last,4,1,f)!=1)return 41;if(((csr()>>13)&3)!=last)return 42;
    }
    if(fgetc(f)!=EOF)return 41;fclose(f);printf("native cases %u\\n",count);return 0;
}
''';return text
def main():
    e.prepare();native=p.O/'native';assert not native.exists();native.mkdir()
    for suffix in('runtime.c','runtime.h'):(native/('native_'+suffix)).write_bytes((p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_bytes())
    (native/'harness.c').write_text(harness());corpus=[c for c in e.cases()if not c.connected and c.pattern<4]+[e.replace(c,opaque_native=True)for c in e.cases()if not c.connected and c.pattern in(4,5,8,9)];vectors=native/'vectors.bin';rm=lambda n:(0,3,2,1)[n&3]
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',2*len(corpus)))
        for indirect in(0,1):
            for c in corpus:
                m=e.fixture(c);want=e.reference(m,c);f.write(struct.pack('<8I',c.gate,c.effects,c.pattern,c.fcsr,int(c.opaque_native),c.seed,c.selector,indirect));f.write(canonical(m));f.write(canonical({**m,**want['public']}));f.write(struct.pack('<I',len(want['calls'])))
                for(target,args),obs in zip(want['calls'],want['observations']):
                    page,actor,csr=obs;values=(target,*args[:4],page,actor,rm(csr))if target==e.MATRIX else(target,*args,page,actor,rm(csr));assert len(values)<=32;f.write(struct.pack('<32I',*(values+(0,)*(32-len(values)))))
                f.write(struct.pack('<I',rm(want['fcsr'])))
    source=(p.O/'selected-source.c').read_text();a,b=p.function_span(source,p.FN);body=source[a:b];caller=native/'caller.c';caller.write_text('#include <ultra64.h>\nextern u32 N227_indirect;\nvoid func_150AFE64(s32);\nvoid call_target(s32 selector){void(*volatile callback)(s32)=func_150AFE64;if(N227_indirect)callback(selector);else func_150AFE64(selector);}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error'];runroot=Path(tempfile.mkdtemp(prefix='cbfd-n227-native-'));shutil.copyfile(vectors,runroot/'vectors.bin');assert p.sha(vectors)==p.sha(runroot/'vectors.bin')
    def run(label,content,opt='-O2',lto=False,expected=0):
        src=native/(label+'-target.c');src.write_text(PREFIX+content+'\n');exe=native/(label+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(caller),str(native/'harness.c'),str(native/'native_runtime.c'),'-o',str(exe)];q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(native/(label+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr[-2000:]);dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(runroot/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr);row=dict(label=label,exit=q.returncode,command=cmd,executions=2*len(corpus)if not expected else 0);print(json.dumps({k:v for k,v in row.items()if k!='command'}),flush=True);return row
    rows=[run(label,body,opt,lto)for label,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))];controls=[('matrix-slot','matrixIndex = 3','matrixIndex = 1'),('second-point','secondZ = -150.0f','secondZ = -149.0f'),('cached-matrix','func_150A7960(matrix, secondX','func_150A7960((f32 *)((u8 *)D_800D154C->unk1D4 + matrixIndex * 64), secondX'),('factory-mode','40.0f, zero, 2.0f','40.0f, zero, 3.0f'),('live-id','D_800D154C->unique_id','0'),('attached-distance','zero, zero, -39.0f','zero, zero, -38.0f'),('selector-truncation','(s16)matrixIndex, -1','(s16)(matrixIndex + 1), -1')];negatives=[]
    for label,old,new in controls:assert old in body;negatives.append(run(label,body.replace(old,new),expected=42))
    bad=native/'bad-result.c';bad.write_text(PREFIX+'s32 func_150AFE64(s32 selector){return selector;}\n');q=subprocess.run(flags+['-fsyntax-only',str(bad)],cwd=p.R,capture_output=True,text=True);(native/'bad-result.log').write_text(q.stdout+q.stderr);assert q.returncode and 'conflicting types'in q.stderr
    report=dict(cases_per_profile=2*len(corpus),executions=8*len(corpus),profiles=rows,SDK32_struct127_and_four_aligned_float_matrices=True,public_bytes_compared=2157,all28_factory_and14_attached_lanes=True,direct_and_volatile_void_s32_callback_separate_TU=True,strict_aliasing_trapping_UBSan=True,LTO_profile=True,rounding_modes=4,effective_semantic_controls=len(negatives),wrong_result_type_rejected=True,cached_matrix_and_live_actor_id_retained_output_mutations=True,finite_matrix_stub_independent_ordered_formula=True,opaque_quiet_NaN_infinity_subnormal_signed_zero_forwarding=True,native_arithmetic_NaN_payload_or_signaling_NaN_policy_not_claimed=True,hardware_FP_and_provider_implementations_not_claimed=True,vectors_sha256=p.sha(vectors),owned_temp_root=str(runroot),source_installed=False,matching_credit=0);(p.O/'native-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
