"""Separate SDK32 target/caller/providers, complete packet and live-memory oracle."""
from pathlib import Path
from dataclasses import replace
import hashlib,json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_directional_particle_150e03f8_match as p
from tools.tests import game_directional_particle_150e03f8_models as g
BODY=p.BODY

HEADER=r'''#include <ultra64.h>
#include "structs.h"
#include "native_runtime.h"
typedef struct {
 u32 args[6],globals[6],rng[4],samples[4],vector[3],seed,mutation,rm;
 u32 csr[10],vectorArgs[3],submit[14],vectors[9];
 u8 epochOwner[10][96],epochAlt[10][96];
 u32 epochGlobals[10][6],epochMark[10];
 u8 finalOwner[96],finalAlt[96];
 u32 finalGlobals[6],finalMark,finalCSR;
} Wire;
_Static_assert(sizeof(void*)==4 && sizeof(long)==4 && sizeof(vertex)==12,"SDK32 ABI");
void func_150E03F8(f32,f32,f32,f32,f32,f32,u8*);
void invoke_direct(f32,f32,f32,f32,f32,f32,u8*);
void invoke_volatile(f32,f32,f32,f32,f32,f32,u8*);
'''

PROVIDER=r'''
static u32 native_csr(void){u32 n;__asm__ volatile("stmxcsr %0":"=m"(n));return n;}
static void native_setcsr(u32 n){__asm__ volatile("ldmxcsr %0"::"m"(n):"memory");}
f32 D_800A0FBC,D_800BE9A8,D_800A0FC0,D_800A0FC4,D_800A0FC8,D_800A0FCC;
static f32 *globals[6]={&D_800A0FBC,&D_800BE9A8,&D_800A0FC0,&D_800A0FC4,&D_800A0FC8,&D_800A0FCC};
static Wire w; static u8 ownerArena[96],altArena[96];static u8 *owner=ownerArena+16,*alternate=altArena+16;
static u32 mark,stage,ri,fi,caseNumber;static vertex *provided;
static u32 bits(f32 x){u32 n;memcpy(&n,&x,4);return n;}
static f32 number(u32 n){f32 x;memcpy(&x,&n,4);return x;}
static void fail(int line){fprintf(stderr,"case %u stage %u line %d\n",caseNumber,stage,line);exit(42);}
#define CHECK(c) do {if(!(c))fail(__LINE__);}while(0)
static u32 mx(u32 csr){
 static const u32 rounding[4]={0,0x6000,0x4000,0x2000};
 return 0x1f80|rounding[csr&3]|((csr&4)?32:0)|((csr&8)?16:0)|((csr&16)?8:0)|((csr&32)?4:0)|((csr&64)?1:0);
}
static void enter(u32 kind){
 static const u32 kinds[10]={0,0,1,2,1,1,1,0,0,3};u32 j;
 CHECK(stage<10 && kinds[stage]==kind);
 CHECK(native_csr()==mx(w.csr[stage]));
 CHECK(!memcmp(ownerArena,w.epochOwner[stage],96)&&!memcmp(altArena,w.epochAlt[stage],96));
 CHECK(mark==w.epochMark[stage]);
 for(j=0;j<6;j++)CHECK(bits(*globals[j])==w.epochGlobals[stage][j]);
 stage++;mark++;
 if(w.mutation&1)for(j=0;j<6;j++)*globals[j]=(f32)(stage+j+1)*0.125f;
 if(w.mutation&2){owner[1]=alternate[1]=(u8)(stage*17+w.seed);owner[12]=alternate[12]=(u8)(stage*23+w.seed);}
}
static void leave(void){native_setcsr(mx(((w.rm+stage)&3)|((stage&31)<<2)));}
s32 func_150ADA20(void){u32 n; s32 answer;enter(0);CHECK(ri<4);n=w.rng[ri++];memcpy(&answer,&n,4);leave();return answer;}
f32 func_150ADA68(void){f32 answer;enter(1);CHECK(fi<4);answer=number(w.samples[fi++]);leave();return answer;}
void func_15143794(s16 a,s16 b,f32 radius,vertex *out){
 enter(2);CHECK((u32)(s32)a==w.vectorArgs[0]&&(u32)(s32)b==w.vectorArgs[1]&&bits(radius)==w.vectorArgs[2]);
 CHECK(out!=NULL);provided=out;memcpy(&out->x,&w.vector[0],4);memcpy(&out->y,&w.vector[1],4);memcpy(&out->z,&w.vector[2],4);leave();
}
void func_151A26EC(vertex *position,vertex *zero,vertex *velocity,f32 coefficient,f32 scalar0,f32 scalar1,
 s32 n0,s32 n1,s32 n2,s32 n3,s32 n4,s32 n5,s32 n6,s32 n7,s32 n8,u8 channel,s32 tag){
 u32 got[14]={bits(coefficient),bits(scalar0),bits(scalar1),(u32)n0,(u32)n1,(u32)n2,(u32)n3,(u32)n4,(u32)n5,(u32)n6,(u32)n7,(u32)n8,channel,(u32)tag};
 u32 words[9],i,j;vertex *pointers[3]={position,zero,velocity};
 enter(3);CHECK(position!=zero&&position!=velocity&&zero!=velocity&&velocity==provided);
 CHECK(!memcmp(got,w.submit,sizeof(got)));
 for(i=0;i<3;i++)memcpy(words+3*i,pointers[i],12);
 CHECK(!memcmp(words,w.vectors,sizeof(words)));
 if(w.mutation&4)for(i=0;i<3;i++)for(j=0;j<12;j++)((u8*)pointers[i])[j]=(u8)(i*41+j*7+w.seed);
 leave();
}
__attribute__((used,externally_visible)) int main(int argc,char **argv){FILE *f;u32 j,route,saved=native_csr();
 CHECK(argc==2);f=fopen(argv[1],"rb");CHECK(f!=NULL);
 while(fread(&w,1,sizeof(w),f)==sizeof(w)){
  for(route=0;route<2;route++){
   for(j=0;j<96;j++){ownerArena[j]=(u8)(j*29+w.seed*11+90);altArena[j]=ownerArena[j];}
   owner[1]=alternate[1]=(u8)w.seed;owner[12]=alternate[12]=(u8)(255-w.seed);
   for(j=0;j<6;j++)*globals[j]=number(w.globals[j]);mark=stage=ri=fi=0;provided=NULL;native_setcsr(mx(w.rm));
   if(route==0)invoke_direct(number(w.args[0]),number(w.args[1]),number(w.args[2]),number(w.args[3]),number(w.args[4]),number(w.args[5]),owner);
   else invoke_volatile(number(w.args[0]),number(w.args[1]),number(w.args[2]),number(w.args[3]),number(w.args[4]),number(w.args[5]),owner);
   CHECK(stage==10&&ri==4&&fi==4&&mark==w.finalMark);
   CHECK(!memcmp(ownerArena,w.finalOwner,96)&&!memcmp(altArena,w.finalAlt,96));
   for(j=0;j<6;j++)CHECK(bits(*globals[j])==w.finalGlobals[j]);
   CHECK(native_csr()==mx(w.finalCSR));
  }caseNumber++;
 }
 CHECK(fgetc(f)==EOF&&caseNumber==1024);fclose(f);native_setcsr(saved);return 0;
}
'''

CALLER=r'''
void invoke_direct(f32 x,f32 y,f32 z,f32 dx,f32 dy,f32 dz,u8 *owner){func_150E03F8(x,y,z,dx,dy,dz,owner);}
void invoke_volatile(f32 x,f32 y,f32 z,f32 dx,f32 dy,f32 dz,u8 *owner){
 void (*volatile callback)(f32,f32,f32,f32,f32,f32,u8*)=func_150E03F8;callback(x,y,z,dx,dy,dz,owner);
}
'''

def cases():
    values=(0,1,25,26,64,65,200,201,0x7fffffff,0x80000000,0xffffffff)
    for seed in range(256):
        for rm in range(4):
            yield g.Case(rng=(seed|0x80000000,values[seed%11],values[seed//3%11],values[seed//7%11]),
                         samples=(g.bits((seed%8)/8),g.bits((seed%13)/8),g.bits((seed%17)/8),g.bits((seed%11)/8)),
                         coords=tuple(g.bits((seed%19-9+j)/4)for j in range(3)),
                         direction=tuple(g.bits((seed%13-6+j)/8)for j in range(3)),seed=seed,mutation=seed%8,fcsr=rm)

def wire():
    output=bytearray();count=0
    for c in cases():
        initial=g.fixture(c)
        for j,value in enumerate(g.arguments(c)):g.put(initial,g.home(c)+4*j,value)
        final,calls,observations,csr=g.reference(initial,c)
        pack=lambda seq:struct.pack('<%dI'%len(seq),*seq)
        output+=pack((*c.coords,*c.direction,*c.globals,*c.rng,*c.samples,*c.vector,c.seed,c.mutation,c.fcsr))
        output+=pack(tuple(obs[2]for obs in observations))
        output+=pack(calls[3][1][:3]);output+=pack(calls[-1][1][3:])
        output+=pack(tuple(value for blob in observations[-1][1]for value in struct.unpack('>3I',blob)))
        for base in(g.OWNER-16,g.ALT-16):
            for public,_,_ in observations:output+=g.data(public,base,96)
        for public,_,_ in observations:output+=pack(tuple(g.read(public,a)for a in g.GLOBALS))
        output+=pack(tuple(g.read(public,g.MARK)for public,_,_ in observations))
        output+=g.data(final,g.OWNER-16,96)+g.data(final,g.ALT-16,96)
        output+=pack((*[g.read(final,a)for a in g.GLOBALS],g.read(final,g.MARK),csr));count+=1
    assert count==1024 and len(output)%count==0
    return bytes(output),len(output)//count

def main():
    where=p.O/'native-sdk32';assert not where.exists();where.mkdir();root=Path(tempfile.mkdtemp(prefix='cbfd-n249-native-'))
    binary,size=wire();(where/'cases.bin').write_bytes(binary)
    header=HEADER+f'\n_Static_assert(sizeof(Wire)=={size},"wire size");\n';(where/'contract.h').write_text(header)
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    (where/'target.c').write_text('#include <ultra64.h>\n'+BODY)
    (where/'providers.c').write_text('#include "contract.h"\n'+PROVIDER)
    (where/'caller.c').write_text('#include "contract.h"\n'+CALLER)
    flags=['-m32','-msse2','-mfpmath=sse','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-fstrict-aliasing','-fno-builtin','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-I'+str(p.R/'conker/include'),'-I'+str(p.R/'conker/include/2.0L'),'-I'+str(where)]
    results=[]
    def build(profile,extra):
        target=where/profile
        cmd=['gcc',*flags,*extra,str(where/'target.c'),str(where/'caller.c'),str(where/'providers.c'),str(where/'native_runtime.c'),'-o',str(target)]
        q=subprocess.run(cmd,capture_output=True,text=True);(where/(profile+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-2500:]
        exe=root/target.name;shutil.copyfile(target,exe);exe.chmod(0o700)
        q=subprocess.run([str(exe),str(where/'cases.bin')],capture_output=True,text=True);(where/(profile+'-run.log')).write_text(q.stdout+q.stderr);return q
    for profile,extra in(('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O2','-flto'])):
        q=build(profile,extra);assert q.returncode==0,(profile,q.returncode,q.stderr)
        results.append(dict(profile=profile,exit=q.returncode))
    controls=[]
    for name,old,new in(('angle-mask','integer0 & 0xFF','integer0 & 0x7F'),('angle-modulus','integer1 % 65','integer1 % 66'),
                         ('velocity-sign','velocity.x += -dx','velocity.x += dx'),('scalar-offset','first * D_800A0FC8 + D_800A0FCC','first * D_800A0FC8 - D_800A0FCC'),
                         ('coefficient','0.986890971660614f','0.5f'),('duration-modulo','integer0 % 26','integer0 % 25'),
                         ('owner-channel','owner[0xC]','owner[0xB]'),('submission-kind','0x34, 0x35, 0x34','0x34, 0x36, 0x34')):
        assert BODY.count(old)==1
        (where/'target.c').write_text('#include <ultra64.h>\n'+BODY.replace(old,new))
        q=build('negative-'+name,['-O2']);assert q.returncode==42,(name,q.returncode,q.stderr)
        controls.append(name)
    (where/'target.c').write_text('#include <ultra64.h>\n'+BODY)
    row=dict(cases_per_route=1024,executions=8192,profiles=results,separate_SDK32_target_provider_and_seven_word_caller=True,
             direct_and_volatile_routes=True,all_17_outgoing_words_and_36_vector_bytes=True,
             entire_owner_and_alternate_arenas_and_live_globals_checked_at_all_ten_calls=True,
             all_four_rounding_modes_and_native_MXCSR_flags_and_control_checked=True,
             strict_aliasing_trapping_UBSan_and_LTO_type_checks=True,finite_normal_terminating_domain=True,
             input_direction_home_redirection_not_native_C_contract=True,effective_controls=controls,
             corpus_sha256=hashlib.sha256(binary).hexdigest(),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
