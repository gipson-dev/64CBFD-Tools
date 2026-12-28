"""SDK32 menu owners and KSEG0-compatible mapped resources, with separate callees."""
from pathlib import Path
import json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_menu_resource_init_151edf4c_match as p
from tools.tests import game_menu_resource_init_151edf4c_models as e
PREFIX='#include <ultra64.h>\n'+p.DECLS+'void *allocate_memory(s32,s32,s32,s32);\nvoid func_151EDF4C(void);\n'
PUBLIC_BYTES=sum(n for _,n in e.REGIONS);assert PUBLIC_BYTES==62301
HARNESS=r'''
#include "native_runtime.h"
extern void call_target(void);
u32 N241_route;MenuResource151EDF4C *D_80090138;u8 *D_800E0C7C;u8 D_800E0C80,D_800E0C81,D_800E0C82,D_800E0C83,D_800E0C84;
typedef struct {u8 headers[64];MenuResource151EDF4C records[30];} MenuOwner;
typedef struct {u32 first;u8 pad0[252];u32 primary[16];u8 pad1[192];u32 alternate[16];u8 pad2[448];u8 vertices[64];u8 tail[960];} Resource;
static MenuOwner *owners[2];static Resource *resources[30];static u8 *flags[5]={&D_800E0C80,&D_800E0C81,&D_800E0C82,&D_800E0C83,&D_800E0C84};
static u32 row[8],words[64][8],ordinal,index;static u8 snapshots[64][861],wanted[62301],initial[62301],got[62301];
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(MenuResource151EDF4C)==12,"SDK32 menu record");
_Static_assert(__builtin_offsetof(MenuResource151EDF4C,allocation)==4&&__builtin_offsetof(MenuResource151EDF4C,textures)==8,"record offsets");
_Static_assert(sizeof(MenuOwner)==424&&__builtin_offsetof(MenuOwner,records)==64,"owner headers and thirty records");
_Static_assert(sizeof(Resource)==2048&&__builtin_offsetof(Resource,primary)==256&&__builtin_offsetof(Resource,alternate)==512&&__builtin_offsetof(Resource,vertices)==1024,"native resource fields");
static u32 load(const void*p){u32 n;memcpy(&n,p,4);return n;}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void setbe(u8*p,u32 n){p[0]=n>>24;p[1]=n>>16;p[2]=n>>8;p[3]=n;}
static int heap(u32 a,u32 delta){u32 j;for(j=0;j<2;j++)if(a>=0x80030000+delta+0x2000*j&&a-(0x80030000+delta+0x2000*j)<424)return 1;for(j=0;j<30;j++)if(a>=0x80050000+delta+0x1000*j&&a-(0x80050000+delta+0x1000*j)<2048)return 1;return 0;}
static u32 to_native(u32 n){return heap(n,0)?n+0x10000000:n;}
static u32 to_guest(u32 n){return heap(n,0x10000000)?n-0x10000000:n;}
static u32 pointer(const void*p){u32 n=(u32)p;if(!n)return 0;if(!heap(n,0x10000000))exit(42);return to_guest(n);}
static void map_region(u32 where,u32 size){u32 args[6]={where,size,3,0x32,0xffffffff,0},result;__asm__ volatile("int $0x80":"=a"(result):"0"(90),"b"(args):"memory","cc");if(result!=where)exit(41);}
static void setup(void){u32 j;map_region(0x90030000,0x1000);map_region(0x90032000,0x1000);map_region(0x90050000,30*0x1000);for(j=0;j<2;j++)owners[j]=(MenuOwner*)(0x90030000+j*0x2000);for(j=0;j<30;j++)resources[j]=(Resource*)(0x90050000+j*0x1000);}
static void encode_owner(u8*out,MenuOwner*p){u32 j;memcpy(out,p,424);for(j=0;j<30;j++){setbe(out+64+12*j,pointer(p->records[j].commands));setbe(out+68+12*j,pointer(p->records[j].allocation));setbe(out+72+12*j,(u32)p->records[j].textures);}}
static void observation(u8*out){u32 j;setbe(out,pointer(D_80090138));setbe(out+4,pointer(D_800E0C7C));for(j=0;j<5;j++)out[8+j]=*flags[j];encode_owner(out+13,owners[0]);encode_owner(out+437,owners[1]);}
static void encode(u8*out){u32 j,k,offset=861;observation(out);for(j=0;j<30;j++){Resource*r=resources[j];memcpy(out+offset,r,2048);setbe(out+offset,pointer((void*)r->first));for(k=0;k<16;k++){setbe(out+offset+256+4*k,to_guest(r->primary[k]));setbe(out+offset+512+4*k,to_guest(r->alternate[k]));}offset+=2048;}}
static void decode(const u8*in){u32 j,k,offset=13;D_80090138=(MenuResource151EDF4C*)to_native(be(in));D_800E0C7C=(u8*)to_native(be(in+4));for(j=0;j<5;j++)*flags[j]=in[8+j];for(j=0;j<2;j++){MenuOwner*o=owners[j];memcpy(o,in+offset,424);for(k=0;k<30;k++){o->records[k].commands=(u32*)to_native(be(in+offset+64+12*k));o->records[k].allocation=(u32*)to_native(be(in+offset+68+12*k));o->records[k].textures=(s32)be(in+offset+72+12*k);}offset+=424;}for(j=0;j<30;j++){Resource*r=resources[j];memcpy(r,in+offset,2048);r->first=to_native(be(in+offset));for(k=0;k<16;k++){r->primary[k]=to_native(be(in+offset+256+4*k));r->alternate[k]=to_native(be(in+offset+512+4*k));}offset+=2048;}}
static void enter(u32 t,const u32*a,u32 n){u32 j;u8 obs[861];if(ordinal>=row[6]||words[ordinal][0]!=t)exit(42);for(j=0;j<n;j++)if(words[ordinal][j+1]!=a[j]){fprintf(stderr,"call%u arg%u got%x want%x\n",ordinal,j,a[j],words[ordinal][j+1]);exit(42);}observation(obs);if(memcmp(obs,snapshots[ordinal],861)){fprintf(stderr,"call%u owner observation\n",ordinal);exit(42);}ordinal++;}
static void effect(u32 t,const u32*a){u32 j;if(t==0x1502b6bc){if(row[2]&1)D_80090138=owners[(index+row[4])&1]->records;if(row[2]&8)resources[index]->first=(u32)((u8*)resources[index]+256+256*((index+row[4])&1));}if(t==0x1510ce60){*(s32*)to_native(a[4])=(s32)(0xa5100000+index);if(row[2]&2)D_80090138=owners[(index+row[4]+1)&1]->records;if(row[2]&4){D_800E0C7C=(u8*)owners[1];for(j=0;j<5;j++)*flags[j]^=0x63;*(u32*)to_native(a[0]+8)^=0x8000;}}}
void *allocate_memory(s32 bytes,s32 a,s32 b,s32 c){u32 args[4]={(u32)bytes,(u32)a,(u32)b,(u32)c};enter(0x10003c40,args,4);return row[0]?0:owners[0];}
void *func_1502B6BC(s32*size,s32 count,s32*relocated,s32 depth,...){__builtin_va_list ap;u32 args[6];args[0]=pointer(size);args[1]=(u32)count;args[2]=pointer(relocated);args[3]=(u32)depth;__builtin_va_start(ap,depth);args[4]=(u32)__builtin_va_arg(ap,s32);args[5]=(u32)__builtin_va_arg(ap,s32);__builtin_va_end(ap);enter(0x1502b6bc,args,6);index=args[5]-453;effect(0x1502b6bc,args);return resources[index];}
s32 func_1510CE60(void*p,s32 unresolved,s32 retain,s32 priority,s32*out){u32 args[5]={pointer(p),(u32)unresolved,(u32)retain,(u32)priority,pointer(out)};enter(0x1510ce60,args,5);effect(0x1510ce60,args);return row[4]&1;}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 n,k,j;if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&n,4,1,f)!=1)return 41;setup();for(k=0;k<n;k++){if(fread(row,4,8,f)!=8||row[6]>64||fread(initial,1,62301,f)!=62301||fread(wanted,1,62301,f)!=62301)return 41;for(j=0;j<row[6];j++)if(fread(words[j],4,8,f)!=8||fread(snapshots[j],1,861,f)!=861)return 41;decode(initial);ordinal=index=0;N241_route=row[5];call_target();encode(got);if(ordinal!=row[6]||memcmp(got,wanted,62301)){for(j=0;j<62301;j++)if(got[j]!=wanted[j])break;fprintf(stderr,"case%u calls%u/%u byte%u got%x want%x\n",k,ordinal,row[6],j,j<62301?got[j]:0,j<62301?wanted[j]:0);return 42;}}fclose(f);return 0;}
'''
def main():
    where=p.O/'native-sdk32';assert not where.exists();where.mkdir()
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    (where/'harness.c').write_text(PREFIX+HARNESS);(where/'caller.c').write_text(PREFIX+'extern u32 N241_route;\nvoid call_target(void){void(*volatile fn)(void)=func_151EDF4C;if(N241_route)fn();else func_151EDF4C();}\n');vectors=where/'vectors.bin';cases=[(route,c)for route in range(2)for c in e.corpus(native=True)]
    with vectors.open('wb')as out:
        out.write(struct.pack('<I',len(cases)))
        for route,c in cases:
            initial=e.fixture(c);want=e.reference(c);out.write(struct.pack('<8I',c.failure,c.pattern,c.effects,c.alias,c.seed,route,len(want['calls']),0))
            for memory in(initial,want['memory']):out.write(bytes(memory[a+j]for a,n in e.REGIONS for j in range(n)))
            for(t,args),obs in zip(want['calls'],want['observations']):assert len(obs)==861;out.write(struct.pack('<8I',t,*args,*([0]*(7-len(args)))));out.write(obs)
    selected=(p.O/'selected-source.c').read_text();a,b=p.function_span(selected,p.FN);body=selected[a:b];root=Path(tempfile.mkdtemp(prefix='cbfd-n241-native-'));shutil.copyfile(vectors,root/'vectors.bin');flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(where),'-fstrict-aliasing','-fno-builtin','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    def run(name,text,opt='-O2',lto=False,expected=0):
        source=where/(name+'-target.c');source.write_text(PREFIX+text+'\n');exe=where/(name+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(source),str(where/'caller.c'),str(where/'harness.c'),str(where/'native_runtime.c'),'-o',str(exe)];q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2200:]);dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(root/'vectors.bin')],capture_output=True,text=True);(where/(name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(name,q.returncode,q.stderr);print(json.dumps(dict(profile=name,exit=q.returncode,executions=len(cases)if not expected else 0)),flush=True);return dict(profile=name,exit=q.returncode)
    profiles=[run(name,body,opt,lto)for name,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    changes=[('size','0x1A8, 1, 0, 0','0x1A4, 1, 0, 0'),('path','2, 9, resourceId','2, 8, resourceId'),('load-count','NULL, 1, NULL','NULL, 0, NULL'),('first-resource','resourceId = 0x1C5','resourceId = 0x1C4'),('record-count','resourceId < 0x1E3','resourceId < 0x1E2'),('vertex-alpha','vertices[15] = 0xFF','vertices[15] = 0xFE'),('combine','0xFC127E05','0xFC127E04'),('render','0x0F0A4000','0x0F0A4001'),('vertex-flag','0x00100000','0x00200000'),('header-clear','D_800E0C7C[0x20]','D_800E0C7C[0x21]')]
    for name,old,new in changes:assert old in body;run('wrong-'+name,body.replace(old,new,1),expected=42)
    reloads = [f'command = D_80090138[{index}].commands;' for index in ('index', 'resourceId - 0x1C5')]
    old, = [line for line in reloads if line in body]
    run('cached-post-texture-list',body.replace(old,'command = (u32 *)resource[0];',1),expected=42)
    row=dict(cases_per_profile=len(cases),executions=len(cases)*4,profiles=profiles,SDK32_real_424_byte_owners_thirty_12_byte_records_and_resource_objects=True,separate_target_provider_variadic_loader_and_void_caller_translation_units=True,direct_and_volatile_function_routes=True,strict_aliasing_trapping_UBSan_LTO_type_checks=True,mapped_32_bit_heap_addresses_already_in_KSEG0_OR_domain=True,all_62301_public_bytes_and_861_byte_call_snapshots_compared=True,normal_vertex_and_u8_header_alias_routes=True,guest_command_word_color_alias_not_native_endian_independence_claimed=True,effective_controls=len(changes)+1,vectors_sha256=p.sha(vectors),owned_temp_root=str(root),source_installed=False,matching_credit=0);(p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
