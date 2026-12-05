"""SDK32 complete source, real typed objects, strict aliasing and native FP modes."""
from pathlib import Path
import json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_record_hud_151ec3e8_match as p
from tools.tests import game_record_hud_151ec3e8_models as e
PREFIX='''#include <ultra64.h>
#include "structs.h"
extern s32 D_800BE9E4;
extern u8 D_800C35EA;
extern s8 *D_8008FDD4;
extern Gfx D_80090028;
extern struct162 D_800BE3F8;
'''+p.DECLS+'''Gfx *func_151ED430(Gfx *,u8 *,s32,s32,s32,s32,f32,s32);
Gfx *func_151EC3E8(Gfx *);
'''
HARNESS=r'''
#include "native_runtime.h"
extern Gfx *call_target(Gfx *);
static u32 csr_get(void){u32 n;__asm__ volatile("stmxcsr %0":"=m"(n));return n;}
static void csr_set(u32 n){__asm__ volatile("ldmxcsr %0"::"m"(n));}
static const u32 rounding[4]={0,3,2,1};
static u32 flags(u32 f){return((f&64)?1:0)|((f&32)?4:0)|((f&16)?8:0)|((f&8)?16:0)|((f&4)?32:0);}
static u32 observed(u32 mipscsr){u32 n=csr_get();return((n>>13)&3)==rounding[mipscsr&3]&&(n&61)==flags(mipscsr);}
s32 D_800BE9E4;u8 D_800C35EA,D_800900D4,D_800E0A95;s8 D_8008FEF8,*D_8008FDD4;Gfx D_80090028;struct162 D_800BE3F8;
u32 D_800900BC[6];HudPanelImage151EC3E8 D_80090060;u32 N239_route;
typedef struct{HudPanelState151EC3E8 value;u8 trailing[64];} OwnedRecord;
static OwnedRecord records[2];static Gfx base[128],layer[128],last[128];static Gfx *buffers[3]={base,layer,last};
static u32 row[20],initial[768],wanted[768],calls[2][12],ordinal;static u8 initRecords[256],wantRecords[256],initMenu[48],wantMenu[48],initImage[12],wantImage[12];static u32 resources[6],wantResources[6];
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(Gfx)==8,"SDK32 ABI");
_Static_assert(sizeof(HudPanelState151EC3E8)==64&&sizeof(OwnedRecord)==128,"record layout");
_Static_assert(__builtin_offsetof(HudPanelState151EC3E8,style)==44&&__builtin_offsetof(HudPanelState151EC3E8,state)==62,"record fields");
_Static_assert(sizeof(struct162)==48&&__builtin_offsetof(struct162,unk8)==8&&__builtin_offsetof(struct162,unk28)==40,"menu layout");
_Static_assert(sizeof(HudPanelImage151EC3E8)==12,"descriptor layout");
static u32 load(const void*p){u32 n;memcpy(&n,p,4);return n;}
static void store(void*p,u32 n){memcpy(p,&n,4);}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static u32 pointer(Gfx*p){u32 j,a=(u32)p;for(j=0;j<3;j++)if(a>=(u32)buffers[j]&&a-(u32)buffers[j]<sizeof(base))return 0x30000+j*0x1000+a-(u32)buffers[j];exit(42);}
static u32 selected(void){if(D_8008FDD4==(s8*)&records[0].value)return 0x50000;if(D_8008FDD4==(s8*)&records[1].value)return 0x51000;exit(42);}
static u32 word(Gfx*p,u32 j){return(j&1)?p[j/2].words.w1:p[j/2].words.w0;}
static void setword(Gfx*p,u32 j,u32 n){if(j&1)p[j/2].words.w1=n;else p[j/2].words.w0=n;}
static void enter(u32 t,const u32*a,u32 n){u32 j;if(ordinal>=row[11]||calls[ordinal][0]!=t)exit(42);for(j=0;j<n;j++)if(calls[ordinal][j+1]!=a[j]){fprintf(stderr,"argument %u/%u got%x want%x\n",ordinal,j,a[j],calls[ordinal][j+1]);exit(42);}if(!observed(calls[ordinal][9])||selected()!=calls[ordinal][10]||D_80090060.resource!=calls[ordinal][11]){fprintf(stderr,"call observation %u\n",ordinal);exit(42);}ordinal++;}
static void effect(void){HudPanelState151EC3E8*r;if(row[5]&1){D_8008FDD4=(s8*)&records[1].value;records[0].value.style=2;store(&records[0].value.progress,0xbf800000);D_800900D4^=0xa5;D_800E0A95^=0x55;}if(row[5]&2){r=(HudPanelState151EC3E8*)D_8008FDD4;r->style=3+row[8]%3;store(&r->progress,(row[8]&1)?0x3f000000:0x3eff7cee);D_800BE3F8.unk8=0;((u8*)&D_800BE3F8)[12]^=0x63;}if(row[5]&4){u32 csr=csr_get(),rm=rounding[(csr>>13)&3];csr_set((csr&~0x6000u)|(rounding[(rm+1)&3]<<13)|32);}}
static Gfx*answer(u32 t,Gfx*p){if(row[6]==1)return p;if(row[6]==2)return p-1;return(Gfx*)((u8*)(t==0x151eebe8?last:layer)+(t==0x151eebe8?128:64));}
Gfx *func_151EC648(Gfx*p){u32 a=pointer(p);enter(0x151ec648,&a,1);effect();return answer(0x151ec648,p);}
Gfx *func_151EE184(Gfx*p){u32 a=pointer(p);enter(0x151ee184,&a,1);effect();return answer(0x151ee184,p);}
Gfx *func_151EEBE8(Gfx*p,s32 icon){u32 a[2]={pointer(p),(u32)icon};enter(0x151eebe8,a,2);effect();return answer(0x151eebe8,p);}
Gfx *func_151ED430(Gfx*p,u8*image,s32 x,s32 y,s32 width,s32 height,f32 scale,s32 mode){u32 a[8]={pointer(p),0x80090060,(u32)x,(u32)y,(u32)width,(u32)height,load(&scale),(u32)mode};if(image!=(u8*)&D_80090060)exit(42);enter(0x151ed430,a,8);effect();return answer(0x151ed430,p);}
static void initialize_records(void){u32 j,k;for(k=0;k<2;k++){u8*p=(u8*)&records[k];memcpy(p,initRecords+128*k,128);for(j=0;j<2;j++)store(p+8*j,be(initRecords+128*k+8*j));}memcpy(&D_800BE3F8,initMenu,48);for(j=0;j<3;j++)store((u8*)&D_800BE3F8+8+16*j,be(initMenu+8+16*j));memcpy(&D_80090060,initImage,12);D_80090060.resource=be(initImage);}
static int compare_bytes(void){u32 j,k,at;for(k=0;k<2;k++)for(j=0;j<128;j++){at=(j<4||(j>=8&&j<12))?(j^3):j;if(((u8*)&records[k])[at]!=wantRecords[k*128+j])return 0;}for(j=0;j<48;j++){at=(j%16>=8&&j%16<12)?(j^3):j;if(((u8*)&D_800BE3F8)[at]!=wantMenu[j])return 0;}if(D_80090060.resource!=be(wantImage))return 0;for(j=4;j<12;j++)if(((u8*)&D_80090060)[j]!=wantImage[j])return 0;return 1;}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 n,k,j,b,w;Gfx*result;if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&n,4,1,f)!=1)return 41;for(k=0;k<n;k++){
 if(fread(row,4,20,f)!=20||row[11]>2||fread(initial,4,768,f)!=768||fread(wanted,4,768,f)!=768||fread(initRecords,1,256,f)!=256||fread(wantRecords,1,256,f)!=256||fread(initMenu,1,48,f)!=48||fread(wantMenu,1,48,f)!=48||fread(initImage,1,12,f)!=12||fread(wantImage,1,12,f)!=12||fread(resources,4,6,f)!=6||fread(wantResources,4,6,f)!=6||fread(calls,48,row[11],f)!=row[11])return 41;
 for(b=0;b<3;b++)for(j=0;j<256;j++)setword(buffers[b],j,initial[256*b+j]);initialize_records();for(j=0;j<6;j++)D_800900BC[j]=resources[j];
 D_800C35EA=row[0];D_800900D4=row[1];D_800BE9E4=(s32)row[2];D_800E0A95=row[3];D_8008FEF8=(s8)row[4];D_8008FDD4=(s8*)&records[0].value;N239_route=row[9];ordinal=0;csr_set(0x1f80|(rounding[row[7]&3]<<13)|flags(row[7]));
 result=call_target(base);if(pointer(result)!=row[10]||ordinal!=row[11]||D_800900D4!=row[12]||D_800E0A95!=row[13]||selected()!=row[14]||!observed(row[15])||(u32)D_800BE9E4!=row[16]||D_800C35EA!=row[17]||!compare_bytes()){fprintf(stderr,"result/global case%u\n",k);return 42;}
 for(b=0;b<3;b++)for(j=0;j<256;j++){w=wanted[256*b+j];if(w==0x80090028)w=(u32)&D_80090028;if(word(buffers[b],j)!=w){fprintf(stderr,"buffer case%u/%u/%u got%x want%x\n",k,b,j,word(buffers[b],j),w);return 42;}}for(j=0;j<6;j++)if(D_800900BC[j]!=wantResources[j])return 42;
 }fclose(f);return 0;}
'''
def main():
    where=p.O/'native-sdk32';assert not where.exists();where.mkdir()
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    (where/'harness.c').write_text(PREFIX+HARNESS);(where/'caller.c').write_text(PREFIX+'extern u32 N239_route;\nGfx *call_target(Gfx*p){Gfx*(*volatile fn)(Gfx*)=func_151EC3E8;if(N239_route)return fn(p);return func_151EC3E8(p);}\n');vectors=where/'vectors.bin';cases=[(route,c)for route in range(2)for c in e.corpus(native=True)]
    with vectors.open('wb')as out:
        out.write(struct.pack('<I',len(cases)))
        for route,c in cases:
            initial=e.fixture(c);want=e.reference(c);memory={**initial,**want['memory']};row=[c.mode,c.ramp,c.step,c.fade,c.special,c.effects,c.alias,c.fcsr,c.seed,route,want['result'],len(want['calls']),memory[e.RAMP],memory[e.FADE],e.read(memory,e.SLOT),want['fcsr'],e.read(memory,e.STEP),memory[e.MODE],0,0];out.write(struct.pack('<20I',*row))
            for m in(initial,memory):out.write(struct.pack('<768I',*(e.read(m,base+4*j)for base in e.BUFFERS for j in range(256))))
            for m in(initial,memory):out.write(bytes(m[record+j]for record in e.RECORDS for j in range(128)))
            for m in(initial,memory):out.write(bytes(m[e.MENU+j]for j in range(48)))
            for m in(initial,memory):out.write(bytes(m[e.DESCRIPTOR+j]for j in range(12)))
            for m in(initial,memory):out.write(struct.pack('<6I',*(e.read(m,e.RESOURCES+4*j)for j in range(6))))
            for(t,args),obs in zip(want['calls'],want['observations']):out.write(struct.pack('<12I',t,*args,*([0]*(8-len(args))),*obs))
    selected=(p.O/'selected-source.c').read_text();a,b=p.function_span(selected,p.FN);body=selected[a:b];root=Path(tempfile.mkdtemp(prefix='cbfd-n239-native-'));shutil.copyfile(vectors,root/'vectors.bin');flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(where),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    def run(name,text,opt='-O2',lto=False,expected=0):
        source=where/(name+'-target.c');source.write_text(PREFIX+text+'\n');exe=where/(name+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(source),str(where/'caller.c'),str(where/'harness.c'),str(where/'native_runtime.c'),'-o',str(exe)];q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2200:]);dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(root/'vectors.bin')],capture_output=True,text=True);(where/(name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(name,q.returncode,q.stderr);print(json.dumps(dict(profile=name,exit=q.returncode,executions=len(cases)if not expected else 0)),flush=True);return dict(profile=name,exit=q.returncode)
    profiles=[run(name,body,opt,lto)for name,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))];changes=[('mode','D_800C35EA == 1','D_800C35EA == 2'),('step','D_800BE9E4 << 2','D_800BE9E4 << 1'),('state','record->state == 1','record->state == 2'),('half','record->phase - 0.5f','record->phase - 0.25f'),('scale','* 512.0f','* 256.0f'),('saturation','alpha >= 254','alpha >= 255'),('menu-icon','selection[12]','selection[13]')]
    for name,old,new in changes:assert old in body;run('wrong-'+name,body.replace(old,new,1),expected=42)
    old='        record = (HudPanelState151EC3E8 *)D_8008FDD4;';assert body.count(old)==1;run('cached-post-render-record',body.replace(old,''),expected=42)
    row=dict(cases_per_profile=len(cases),executions=len(cases)*4,profiles=profiles,SDK32_real_owned_Gfx_record_descriptor_and_existing_struct162_objects=True,separate_target_provider_and_callback_translation_units=True,direct_and_volatile_callback_routes=True,strict_aliasing_trapping_UBSan_LTO_type_checks=True,rounding_modes=4,native_FP_sticky_flags_and_rounding_observations_compared=True,complete_native_array_menu_descriptor_and_resource_bytes_compared=True,all_four_render_services_typed_opaque=True,invalid_float_to_integer_native_cases=False,effective_controls=len(changes)+1,vectors_sha256=p.sha(vectors),owned_temp_root=str(root),source_installed=False,matching_credit=0);(p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
