"""Real SDK32 source, separate providers/callers, strict aliasing and UBSan."""
from pathlib import Path
import json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_timed_hud_151ec1f0_match as p
from tools.tests import game_timed_hud_151ec1f0_models as e
PREFIX='''#include <ultra64.h>
extern s32 D_800BE9F0,D_800E0A90,D_800E0A74;
extern u8 D_800E0B96,D_800E0B97;
extern Gfx D_80090028;
extern u8 D_800917F8[],D_80091804[],D_80091810[];
Gfx *func_151ED430(Gfx *,u8 *,s32,s32,s32,s32,f32,s32);
u8 *func_15096934(u8 *);
Gfx *func_151EC1F0(Gfx *);
'''
HARNESS=r'''
#include "native_runtime.h"
extern Gfx *call_target(Gfx *);
s32 D_800BE9F0,D_800E0A90,D_800E0A74;u8 D_800E0B96,D_800E0B97;Gfx D_80090028;
u8 D_800917F8[12],D_80091804[12],D_80091810[12];u32 N238_route;
static Gfx base[128],layer[128],last[128];static Gfx *buffers[3]={base,layer,last};
static u32 row[16],initial[768],wanted[768],calls[4][9],ordinal,draws;static u8 state;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(Gfx)==8,"SDK32 ABI");
static u32 get(const void*p){u32 n;memcpy(&n,p,4);return n;}
static u32 word(Gfx*p,u32 j){return (j&1)?p[j/2].words.w1:p[j/2].words.w0;}
static void setword(Gfx*p,u32 j,u32 n){if(j&1)p[j/2].words.w1=n;else p[j/2].words.w0=n;}
static u32 pointer(Gfx*p){u32 j,a=(u32)p;for(j=0;j<3;j++)if(a>=(u32)buffers[j]&&a-(u32)buffers[j]<sizeof(base))return 0x30000+j*0x1000+a-(u32)buffers[j];exit(42);}
static Gfx*address(u32 p){u32 j;for(j=0;j<3;j++)if(p>=0x30000+j*0x1000&&p-(0x30000+j*0x1000)<=sizeof(base))return(Gfx*)((u8*)buffers[j]+p-(0x30000+j*0x1000));exit(42);}
static u32 image(u8*p){if(p==D_800917F8)return 0x800917f8;if(p==D_80091804)return 0x80091804;if(p==D_80091810)return 0x80091810;exit(42);}
static void enter(u32 t,const u32*a,u32 n){u32 j;if(ordinal>=row[9]||calls[ordinal][0]!=t){fprintf(stderr,"call order %u/%x\n",ordinal,t);exit(42);}for(j=0;j<n;j++)if(calls[ordinal][j+1]!=a[j]){fprintf(stderr,"arg %u/%u got%x want%x\n",ordinal,j,a[j],calls[ordinal][j+1]);exit(42);}ordinal++;}
static void effect(u32 t,u32 n){if(t==0x151ed430&&(row[5]&1)){D_800E0B97=(D_800E0B97+73*n)&255;D_800E0A90=(s32)((u32)D_800E0A90^0x80000131u);D_800E0A74=(s32)((u32)D_800E0A74+19*n);}if(t==0x15096934&&(row[5]&2)){D_800E0A74=(s32)(((u32)D_800E0A74^0x800001ebu)+1);D_800E0B97^=0x5a;}}
Gfx *func_151ED430(Gfx*p,u8*img,s32 x,s32 y,s32 width,s32 height,f32 scale,s32 flags){u32 a[8]={pointer(p),image(img),(u32)x,(u32)y,(u32)width,(u32)height,get(&scale),(u32)flags};enter(0x151ed430,a,8);draws++;effect(0x151ed430,draws);if(row[6]==0)return draws==1?layer:draws==2?last:(Gfx*)((u8*)base+256);if(row[6]==1)return base;if(row[6]==2)return p-1;return(Gfx*)((u8*)last+32*draws);}
u8 *func_15096934(u8*p){u32 a=pointer((Gfx*)p);Gfx*g=(Gfx*)p;enter(0x15096934,&a,1);effect(0x15096934,0);g->words.w0=0xde000000;g->words.w1=0x80087408;state=0;return p+8;}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 n,k,j,b,w;Gfx*result;if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&n,4,1,f)!=1)return 41;for(k=0;k<n;k++){
 if(fread(row,4,16,f)!=16||row[9]>4||fread(initial,4,768,f)!=768||fread(wanted,4,768,f)!=768||fread(calls,36,row[9],f)!=row[9])return 41;
 for(b=0;b<3;b++)for(j=0;j<256;j++)setword(buffers[b],j,initial[256*b+j]);
 D_800BE9F0=(s32)row[0];D_800E0A90=(s32)row[1];D_800E0A74=(s32)row[2];D_800E0B97=row[3];D_800E0B96=row[4];state=0x5a;N238_route=row[7];ordinal=draws=0;
 result=call_target(base);if(pointer(result)!=row[8]||ordinal!=row[9]||(u32)D_800E0A74!=row[10]||D_800E0B97!=row[11]||D_800E0B96!=row[12]||state!=row[13]||(u32)D_800E0A90!=row[14]){fprintf(stderr,"result/global case%u\n",k);return 42;}
 for(b=0;b<3;b++)for(j=0;j<256;j++){w=wanted[256*b+j];if(w==0x80090028)w=(u32)&D_80090028;if(word(buffers[b],j)!=w){fprintf(stderr,"buffer case%u/%u/%u got%x want%x\n",k,b,j,word(buffers[b],j),w);return 42;}}
 }fclose(f);return 0;}
'''
def main():
    where=p.O/'native-sdk32-v3';assert not where.exists();where.mkdir()
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    (where/'harness.c').write_text(PREFIX+HARNESS);(where/'caller.c').write_text(PREFIX+'extern u32 N238_route;\nGfx *call_target(Gfx*p){Gfx*(*volatile fn)(Gfx*)=func_151EC1F0;if(N238_route)return fn(p);return func_151EC1F0(p);}\n')
    vectors=where/'vectors.bin';cases=[(route,c)for route in range(2)for c in e.corpus(native=True)]
    with vectors.open('wb')as out:
        out.write(struct.pack('<I',len(cases)))
        for route,c in cases:
            initial=e.fixture(c);want=e.reference(c);memory={**initial,**want['memory']};assert len(want['calls'])<=4
            out.write(struct.pack('<16I',c.scene,c.timer,c.counter,c.level,c.fade,c.effects,c.alias,route,want['result'],len(want['calls']),e.read(memory,e.COUNTER),memory[e.LEVEL],memory[e.FADE],memory[e.STATE],e.read(memory,e.TIMER),0))
            for m in(initial,memory):out.write(struct.pack('<768I',*(e.read(m,base+4*j)for base in e.BUFFERS for j in range(256))))
            for t,args in want['calls']:out.write(struct.pack('<9I',t,*args,*([0]*(8-len(args)))))
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(where),'-fstrict-aliasing','-fno-builtin','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    selected=(p.O/'selected-source.c').read_text();a,b=p.function_span(selected,p.FN);body=selected[a:b];root=Path(tempfile.mkdtemp(prefix='cbfd-n238-native-'));shutil.copyfile(vectors,root/'vectors.bin')
    def run(name,text,opt='-O2',lto=False,expected=0):
        source=where/(name+'-target.c');source.write_text(PREFIX+text+'\n');exe=where/(name+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(source),str(where/'caller.c'),str(where/'harness.c'),str(where/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2400:]);dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe)
        q=subprocess.run([str(dst),str(root/'vectors.bin')],capture_output=True,text=True);(where/(name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(name,q.returncode,q.stderr);row=dict(profile=name,exit=q.returncode,executions=len(cases)if not expected else 0);print(json.dumps(row),flush=True);return row
    profiles=[run(name,body,opt,lto)for name,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    changes=[('scene','== 0x21','== 0x22'),('first-boundary','timer >= 301','timer >= 300'),('first-shift','(u32)timer << 3','(u32)timer << 2'),('reverse-origin','428u -','429u -'),('post-origin','490u -','491u -'),('green','32, 255, 32','33, 255, 32'),('image-width','146, 99, 5, 6','146, 99, 4, 6')]
    for name,old,new in changes:assert old in body;run('wrong-'+name,body.replace(old,new,1),expected=42)
    bad=body.replace('    s32 timer;','    s32 timer;\n    u32 cachedCounter;').replace('    commands = (Gfx *)func_15096934','    cachedCounter = (u32)D_800E0A74;\n    commands = (Gfx *)func_15096934').replace('(u32)D_800E0A74);','cachedCounter);');assert bad!=body;run('early-post-counter',bad,expected=42)
    row=dict(cases_per_profile=len(cases),executions=len(cases)*4,profiles=profiles,SDK32_real_owned_Gfx_buffers=True,separate_provider_and_callback_translation_units=True,direct_and_volatile_callback_routes=True,strict_aliasing_and_trapping_UBSan=True,word32_timer_boundaries_wrap_callback_mutations_and_buffer_overlaps=True,effective_controls=len(changes)+1,public_buffer_bytes_compared=3072,source_installed=False,matching_credit=0,vectors_sha256=p.sha(vectors),owned_temp_root=str(root))
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
