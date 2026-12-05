"""SDK32 five-argument renderer with real typed objects and separate providers."""
from pathlib import Path
import json,re,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_menu_resource_render_151edbdc_match as p
from tools.tests import game_menu_resource_render_151edbdc_models as e
def types():
    text=(p.O/'selected-source.c').read_text();return re.search(r'typedef struct \{\n    u8 \*sourceLists;.*?\} ResourceOwner215960;',text,re.S)[0]
def prefix():return '#include <ultra64.h>\n'+types()+'\n'+p.GLOBAL_DECLS+p.DECLS+'extern f32 D_8008FE1C,D_8008FE20;\nextern u8 D_800BE9C0;\nextern s32 D_80090058;\nGfx *func_151EDBDC(Gfx *,ResourceOwner215960 *,f32,f32,f32);\n'
HARNESS=r'''
#include "native_runtime.h"
extern Gfx *call_target(Gfx *,ResourceOwner215960 *,f32,f32,f32);
u32 N242_route;f32 D_8008FE1C,D_8008FE20;u8 D_800BE9C0;s32 D_80090058;s16 D_800E0C30;Mtx D_80089470,D_800E0C38;Gfx D_80090110[1],D_80090128[1];
typedef struct{u8 prefix[1000];u8 *outputs[2];u8 tail[16];} Node;
static ResourceOwner215960 *owners[2];static Node *nodes[2];static Gfx *buffers[2];static u8 *sources[2];
static u32 row[12],words[4][6],ordinal;static u8 initial[3935],wanted[3935],got[3935],snapshots[4][3935];
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(Gfx)==8&&sizeof(Mtx)==64,"SDK32 graphics ABI");
_Static_assert(sizeof(ResourceOwner215960)==168&&__builtin_offsetof(ResourceOwner215960,count)==20&&__builtin_offsetof(ResourceOwner215960,textureCountdown)==21,"owner layout");
_Static_assert(__builtin_offsetof(ResourceOwner215960,source)==28&&__builtin_offsetof(ResourceOwner215960,resource)==36&&__builtin_offsetof(ResourceOwner215960,matrices)==40,"owner fields");
_Static_assert(sizeof(Node)==1024&&__builtin_offsetof(Node,outputs)==1000,"node output table");
static u32 load(const void*p){u32 n;memcpy(&n,p,4);return n;}
static void store(void*p,u32 n){memcpy(p,&n,4);}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void setbe(u8*p,u32 n){p[0]=n>>24;p[1]=n>>16;p[2]=n>>8;p[3]=n;}
static u32 csr_get(void){u32 n;__asm__ volatile("stmxcsr %0":"=m"(n));return n;}
static void csr_set(u32 n){__asm__ volatile("ldmxcsr %0"::"m"(n));}
static const u32 rounding[4]={0,3,2,1};
static u32 flags(u32 f){return((f&64)?1:0)|((f&32)?4:0)|((f&16)?8:0)|((f&8)?16:0)|((f&4)?32:0);}
static int observed(u32 f){u32 n=csr_get();return((n>>13)&3)==rounding[f&3]&&(n&61)==flags(f);}
static u32 canonical(u32 n){if(n==(u32)&D_80089470)return 0x80089470;if(n==(u32)&D_800E0C38)return 0x800e0c38;if(n==(u32)D_80090110)return 0x80090110;if(n==(u32)D_80090128)return 0x80090128;return n;}
static void map_region(u32 where,u32 size){u32 args[6]={where,size,3,0x32,0xffffffff,0},result;__asm__ volatile("int $0x80":"=a"(result):"0"(90),"b"(args):"memory","cc");if(result!=where)exit(41);}
static void setup(void){u32 j;for(j=0;j<2;j++){map_region(0x30000+j*0x2000,0x1000);map_region(0x70000+j*0x2000,0x1000);map_region(0x50000+j*0x2000,0x1000);}map_region(0x60000,0x2000);for(j=0;j<2;j++){owners[j]=(ResourceOwner215960*)(0x30000+j*0x2000);nodes[j]=(Node*)(0x70000+j*0x2000);buffers[j]=(Gfx*)(0x50000+j*0x2000);sources[j]=(u8*)(0x60000+j*0x1000);}}
static void encode(u8*out){u32 j,k,offset=15;setbe(out,load(&D_8008FE1C));setbe(out+4,load(&D_8008FE20));out[8]=D_800BE9C0;setbe(out+9,(u32)D_80090058);out[13]=(u16)D_800E0C30>>8;out[14]=(u16)D_800E0C30;
 for(j=0;j<2;j++){ResourceOwner215960*o=owners[j];memcpy(out+offset,o,168);setbe(out+offset,(u32)o->sourceLists);for(k=0;k<4;k++)setbe(out+offset+4+4*k,(u32)o->entries[k]);setbe(out+offset+28,(u32)o->source);setbe(out+offset+32,(u32)o->transform);setbe(out+offset+36,(u32)o->resource);for(k=0;k<32;k++)setbe(out+offset+40+4*k,load((u8*)o->matrices+4*k));offset+=168;}
 for(j=0;j<2;j++){memcpy(out+offset,nodes[j],1024);for(k=0;k<2;k++)setbe(out+offset+1000+4*k,(u32)nodes[j]->outputs[k]);offset+=1024;}
 for(j=0;j<2;j++){for(k=0;k<64;k++){setbe(out+offset+8*k,canonical(buffers[j][k].words.w0));setbe(out+offset+8*k+4,canonical(buffers[j][k].words.w1));}offset+=512;}
 for(j=0;j<2;j++){memcpy(out+offset,sources[j],256);offset+=256;}if(offset!=3935)exit(41);
}
static void decode(const u8*in){u32 j,k,offset=15;store(&D_8008FE1C,be(in));store(&D_8008FE20,be(in+4));D_800BE9C0=in[8];D_80090058=(s32)be(in+9);D_800E0C30=(s16)(((u32)in[13]<<8)|in[14]);
 for(j=0;j<2;j++){ResourceOwner215960*o=owners[j];memcpy(o,in+offset,168);o->sourceLists=(u8*)be(in+offset);for(k=0;k<4;k++)o->entries[k]=(u32*)be(in+offset+4+4*k);o->source=(u8*)be(in+offset+28);o->transform=(u8*)be(in+offset+32);o->resource=(u8*)be(in+offset+36);for(k=0;k<32;k++)store((u8*)o->matrices+4*k,be(in+offset+40+4*k));offset+=168;}
 for(j=0;j<2;j++){memcpy(nodes[j],in+offset,1024);for(k=0;k<2;k++)nodes[j]->outputs[k]=(u8*)be(in+offset+1000+4*k);offset+=1024;}
 for(j=0;j<2;j++){for(k=0;k<64;k++){buffers[j][k].words.w0=be(in+offset+8*k);buffers[j][k].words.w1=be(in+offset+8*k+4);}offset+=512;}
 for(j=0;j<2;j++){memcpy(sources[j],in+offset,256);offset+=256;}
}
static void enter(u32 t,const u32*a,u32 n){u32 j;if(ordinal>=row[6]||words[ordinal][0]!=t)exit(42);for(j=0;j<n;j++)if(words[ordinal][j+1]!=a[j]){fprintf(stderr,"call%u arg%u got%x want%x\n",ordinal,j,a[j],words[ordinal][j+1]);exit(42);}encode(got);if(!observed(words[ordinal][5])||memcmp(got,snapshots[ordinal],3935)){for(j=0;j<3935&&got[j]==snapshots[ordinal][j];j++);fprintf(stderr,"call%u observation byte%u csr%x want%x\n",ordinal,j,csr_get(),words[ordinal][5]);exit(42);}ordinal++;}
static void effect(u32 t){ResourceOwner215960*o=owners[0];u32 csr,rm;if(t==0x150a7bc0&&(row[0]&1))D_800BE9C0^=1;if(t==0x1503f4b0){if(row[0]&2){D_800BE9C0^=1;o->resource=(u8*)nodes[1];o->source=sources[1];o->count=(row[1]+1)%5;D_800E0C30=(s16)((u16)D_800E0C30^0x80ff);}if(row[0]&4)D_80090058=D_80090058==(s32)o?(s32)owners[1]:(s32)o;}if(t==0x150ada20&&(row[0]&8)){o->count=4;o->entries[0]=(u32*)(sources[1]+192);}if(t==0x1510d0ec&&(row[0]&16)){o->count=(row[1]+2)%5;o->entries[0]=(u32*)(sources[1]+224);}if((row[0]&32)&&t!=0x150a7bc0){csr=csr_get();rm=rounding[(csr>>13)&3];csr_set((csr&~0x6000u)|(rounding[(rm+1)&3]<<13)|32);}}
void guMtxIdentF(f32 m[4][4]){u32 a=(u32)m,j;enter(0x150a7bc0,&a,1);for(j=0;j<16;j++)store((u8*)m+4*j,j%5?0:0x3f800000);effect(0x150a7bc0);}
void func_1503F4B0(u8*n){u32 a=(u32)n;enter(0x1503f4b0,&a,1);effect(0x1503f4b0);}
s32 func_150ADA20(void){enter(0x150ada20,0,0);effect(0x150ada20);return(s32)row[2];}
u32 func_1510D0EC(s32 id,s32*extent,s32 priority,s32 retain){u32 a[4]={(u32)id,(u32)extent,(u32)priority,(u32)retain};enter(0x1510d0ec,a,4);effect(0x1510d0ec);return row[11]?0x80000000:0x61060;}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 n,k,j;f32 x,y,scale;Gfx*answer;if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&n,4,1,f)!=1)return 41;setup();for(k=0;k<n;k++){if(fread(row,4,12,f)!=12||row[6]>4||fread(initial,1,3935,f)!=3935||fread(wanted,1,3935,f)!=3935)return 41;for(j=0;j<row[6];j++)if(fread(words[j],4,6,f)!=6||fread(snapshots[j],1,3935,f)!=3935)return 41;decode(initial);ordinal=0;N242_route=row[4];store(&x,row[8]);store(&y,row[9]);store(&scale,row[10]);csr_set(0x1f80|(rounding[row[3]&3]<<13)|flags(row[3]));answer=call_target(buffers[0],owners[0],x,y,scale);encode(got);if((u32)answer!=row[5]||ordinal!=row[6]||!observed(row[7])||memcmp(got,wanted,3935)){for(j=0;j<3935&&got[j]==wanted[j];j++);fprintf(stderr,"case%u result%x/%x calls%u/%u byte%u csr%x want%x\n",k,(u32)answer,row[5],ordinal,row[6],j,csr_get(),row[7]);return 42;}}fclose(f);return 0;}
'''
def main():
    assert e.PUBLIC_BYTES==3935
    where=p.O/'native-sdk32';assert not where.exists();where.mkdir();pre=prefix()
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    (where/'harness.c').write_text(pre+HARNESS);(where/'caller.c').write_text(pre+'extern u32 N242_route;\nGfx *call_target(Gfx*c,ResourceOwner215960*o,f32 x,f32 y,f32 z){Gfx*(*volatile fn)(Gfx*,ResourceOwner215960*,f32,f32,f32)=func_151EDBDC;return N242_route?fn(c,o,x,y,z):func_151EDBDC(c,o,x,y,z);}\n');vectors=where/'vectors.bin';cases=[(route,c)for route in range(2)for c in e.corpus(native=True)]
    with vectors.open('wb')as out:
        out.write(struct.pack('<I',len(cases)))
        for route,c in cases:
            initial=e.fixture(c);want=e.reference(c);out.write(struct.pack('<12I',c.effects,c.count,c.random,c.fcsr,route,want['result'],len(want['calls']),want['fcsr'],c.x,c.y,c.scale,c.failure));out.write(e.encode(initial));out.write(e.encode(want['memory']))
            for(t,args),(csr,obs)in zip(want['calls'],want['observations']):out.write(struct.pack('<6I',t,*args,*([0]*(4-len(args))),csr));out.write(obs)
    selected=(p.O/'selected-source.c').read_text();a,b=p.function_span(selected,p.FN);body=selected[a:b];root=Path(tempfile.mkdtemp(prefix='cbfd-n242-native-'));shutil.copyfile(vectors,root/'vectors.bin');flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(where),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-Wl,--defsym,D_507=0x507','-Wl,--defsym,D_508=0x508']
    def run(name,text,opt='-O2',lto=False,expected=0):
        source=where/(name+'-target.c');source.write_text(pre+text+'\n');exe=where/(name+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(source),str(where/'caller.c'),str(where/'harness.c'),str(where/'native_runtime.c'),'-o',str(exe)];q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2400:]);dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(root/'vectors.bin')],capture_output=True,text=True);(where/(name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(name,q.returncode,q.stderr);print(json.dumps(dict(profile=name,exit=q.returncode,cases=len(cases)if not expected else 0)),flush=True);return dict(profile=name,exit=q.returncode)
    profiles=[run(name,body,opt,lto)for name,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    changes=[('scale-factor','scale *= D_8008FE1C','scale *= D_8008FE20'),('matrix-page','matrices[ResourcePage151EDBDC]','matrices[0]'),('countdown','textureCountdown - 1','textureCountdown - 2'),('random-mask','& 0x7F','& 0x3F'),('texture-id','(s32)(u32)&D_507','(s32)(u32)&D_508'),('fallback','return original;','return commands;'),('list-first','index = 0','index = 1'),('alpha','255, 255, 255, D_800E0C30','255, 255, 254, D_800E0C30')]
    for name,old,new in changes:assert old in body;run('wrong-'+name,body.replace(old,new,1),expected=42)
    row=dict(cases_per_profile=len(cases),executions=len(cases)*4,profiles=profiles,SDK32_real_168_byte_owners_64_byte_matrices_Gfx_and_typed_node_outputs=True,separate_target_provider_and_five_argument_caller_translation_units=True,direct_and_volatile_function_routes=True,strict_aliasing_trapping_UBSan_LTO_type_checks=True,rounding_modes=4,native_FP_rounding_and_sticky_flags_at_each_service_and_return=True,all_3935_public_bytes_and_call_snapshots_compared=True,fixed_numeric_texture_aliases={'D_507':1287,'D_508':1288},fixed_ID_aliases_not_movable_data=True,all_four_services_typed_opaque=True,hardware_NaN_payload_trap_or_gameplay_acceptance_claimed=False,effective_controls=len(changes),vectors_sha256=p.sha(vectors),owned_temp_root=str(root),source_installed=False,matching_credit=0);(p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
