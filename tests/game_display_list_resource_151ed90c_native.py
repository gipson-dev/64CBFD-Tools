"""SDK32 typed owner, pointer tables, overlapping u32 arrays and separate providers."""
from pathlib import Path
import json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_display_list_resource_151ed90c_match as p
from tools.tests import game_display_list_resource_151ed90c_models as e
PREFIX='#include <ultra64.h>\n'+p.NEW_TYPE+'\n'+p.DECLS+'ResourceOwner215960 *func_151ED90C(s32,s32,s32,f32);\n'
REGIONS=((e.OWNER,168),(e.NODE,0x3f8),*((t,16)for t in e.TABLES),*((h,32)for h in e.HEADERS),*((s-16,272)for s in e.SOURCES),*((s,256)for s in e.OUTPUTS))
assert sum(n for _,n in REGIONS)==4480
HARNESS=r'''
#include "native_runtime.h"
extern ResourceOwner215960 *call_target(s32,s32,s32,f32);
u32 N240_route;
typedef struct {u8 pad[0x3e0];void *matrix0,*matrix1;u8 tail[16];} Node;
static ResourceOwner215960 owner;static Node node;static u32 *tables[2][4];static u8 headers[2][32];static u32 sources[8][68],outputs[4][64];
static const u32 addresses[18]={0x50000,0x52000,0x54000,0x54100,0x55000,0x56000,0x5fff0,0x60ff0,0x61ff0,0x62ff0,0x63ff0,0x64ff0,0x65ff0,0x66ff0,0x70000,0x71000,0x72000,0x73000};
static const u32 sizes[18]={168,0x3f8,16,16,32,32,272,272,272,272,272,272,272,272,256,256,256,256};
static void *regions[18];static u32 row[16],callwords[16][8],ordinal,allocations;static u8 wanted[4480],snapshots[16][168];
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(ResourceOwner215960)==0xa8,"SDK32 owner size");
_Static_assert(__builtin_offsetof(ResourceOwner215960,count)==0x14&&__builtin_offsetof(ResourceOwner215960,active)==0x15,"bytes");
_Static_assert(__builtin_offsetof(ResourceOwner215960,source)==0x1c&&__builtin_offsetof(ResourceOwner215960,transform)==0x20&&__builtin_offsetof(ResourceOwner215960,resource)==0x24,"outputs");
_Static_assert(__builtin_offsetof(ResourceOwner215960,matrices)==0x28&&sizeof(owner.matrices[0])==0x40&&sizeof(owner.entries[0])==4,"matrix and entry stride");
_Static_assert(sizeof(Node)==0x3f8&&__builtin_offsetof(Node,matrix1)==0x3e4,"node matrix pointers");
static u32 load(const void*p){u32 n;memcpy(&n,p,4);return n;}
static void store(void*p,u32 n){memcpy(p,&n,4);}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void setbe(u8*p,u32 n){p[0]=n>>24;p[1]=n>>16;p[2]=n>>8;p[3]=n;}
static void setup_regions(void){u32 j;regions[0]=&owner;regions[1]=&node;regions[2]=tables[0];regions[3]=tables[1];regions[4]=headers[0];regions[5]=headers[1];for(j=0;j<8;j++)regions[j+6]=sources[j];for(j=0;j<4;j++)regions[j+14]=outputs[j];}
static void *native(u32 a){u32 j;if(!a)return 0;for(j=0;j<18;j++)if(a>=addresses[j]&&a-addresses[j]<sizes[j])return(u8*)regions[j]+a-addresses[j];exit(42);}
static u32 guest(const void*p){u32 j,a=(u32)p;if(!a)return 0;for(j=0;j<18;j++)if(a>=(u32)regions[j]&&a-(u32)regions[j]<sizes[j])return addresses[j]+a-(u32)regions[j];exit(42);}
static int owner_pointer(u32 j){return j==0||(j>=4&&j<=16)||(j>=28&&j<=36);}
static void encode_owner(u8*out){u32 j;memcpy(out,&owner,168);for(j=0;j<168;j+=4)if(owner_pointer(j))setbe(out+j,guest((void*)load((u8*)&owner+j)));else if(j>=40)setbe(out+j,load((u8*)&owner+j));}
static void encode(u8*out){u32 j,k,offset=0;for(j=0;j<18;j++){memcpy(out+offset,regions[j],sizes[j]);if(!j)encode_owner(out);else if(j==1){setbe(out+offset+0x3e0,guest(node.matrix0));setbe(out+offset+0x3e4,guest(node.matrix1));}else if(j==2||j==3)for(k=0;k<16;k+=4)setbe(out+offset+k,guest((void*)load((u8*)regions[j]+k)));else if(j>=6)for(k=0;k<sizes[j];k+=4)setbe(out+offset+k,load((u8*)regions[j]+k));offset+=sizes[j];}}
static void decode(const u8*in){u32 j,k,offset=0;for(j=0;j<18;j++){memcpy(regions[j],in+offset,sizes[j]);if(!j){for(k=0;k<168;k+=4)if(owner_pointer(k))store((u8*)&owner+k,(u32)native(be(in+offset+k)));else if(k>=40)store((u8*)&owner+k,be(in+offset+k));}else if(j==1){node.matrix0=native(be(in+offset+0x3e0));node.matrix1=native(be(in+offset+0x3e4));}else if(j==2||j==3)for(k=0;k<16;k+=4)store((u8*)regions[j]+k,(u32)native(be(in+offset+k)));else if(j>=6)for(k=0;k<sizes[j];k+=4)store((u8*)regions[j]+k,be(in+offset+k));offset+=sizes[j];}}
static void enter(u32 t,const u32*a,u32 n){u32 j;u8 image[168];if(ordinal>=row[13]||callwords[ordinal][0]!=t)exit(42);for(j=0;j<n;j++)if(callwords[ordinal][j+1]!=a[j]){fprintf(stderr,"call%u arg%u got%x want%x\n",ordinal,j,a[j],callwords[ordinal][j+1]);exit(42);}encode_owner(image);if(memcmp(image,snapshots[ordinal],168)){fprintf(stderr,"call%u owner snapshot\n",ordinal);exit(42);}ordinal++;}
static void effect(u32 t,u32 n){if(t==0x10003c40&&n){if(row[3]&1)owner.count=row[0]>=2?1:4;if(row[3]&2)owner.sourceLists=(u8*)tables[1];}if(t==0x1503f5b8&&(row[3]&4)){owner.count=row[5]%5;owner.sourceLists=(u8*)tables[row[5]&1];}if(t==0x10004074&&(row[3]&8)){owner.count=255;owner.entries[1]=outputs[3];}}
void *allocate_memory(s32 bytes,s32 a,s32 b,s32 d){u32 n=allocations++,args[4]={(u32)bytes,(u32)a,(u32)b,(u32)d};void*result;enter(0x10003c40,args,4);if(n==row[1])result=0;else if(!n)result=&owner;else if(row[4]){u32*source=((u32**)owner.sourceLists)[n-1];result=row[4]==1?source:row[4]==2?source-1:source+1;}else result=outputs[n-1];effect(0x10003c40,n);return result;}
s32 func_1503F62C(s32 kind,s32 selector,u8**lists,u8*count,u8**source,u8**transform,u8**resource){u32 args[7]={(u32)kind,(u32)selector,guest(lists),guest(count),guest(source),guest(transform),guest(resource)};enter(0x1503f62c,args,7);*lists=(u8*)tables[0];*count=row[0];*source=headers[0];*transform=headers[1];*resource=(u8*)&node;return(s32)row[2];}
void func_10004074(void*p){u32 a=guest(p);enter(0x10004074,&a,1);effect(0x10004074,allocations);}
void guMtxIdentF(f32 m[4][4]){u32 j,a=guest(m);enter(0x150a7bc0,&a,1);for(j=0;j<16;j++)m[j/4][j%4]=(j==0||j==5||j==10||j==15)?1.0f:0.0f;}
s32 func_1503F5B8(u8*p,s32 a,s32 mode,f32 scale,f32 zero,s32 end){u32 args[6]={guest(p),(u32)a,(u32)mode,load(&scale),load(&zero),(u32)end};enter(0x1503f5b8,args,6);effect(0x1503f5b8,allocations);return 0;}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 n,k,j;u8 initial[4480],got[4480];f32 scale;ResourceOwner215960*result;if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&n,4,1,f)!=1)return 41;setup_regions();for(k=0;k<n;k++){if(fread(row,4,16,f)!=16||row[13]>16||fread(initial,1,4480,f)!=4480||fread(wanted,1,4480,f)!=4480)return 41;for(j=0;j<row[13];j++)if(fread(callwords[j],4,8,f)!=8||fread(snapshots[j],1,168,f)!=168)return 41;decode(initial);ordinal=allocations=0;N240_route=row[11];store(&scale,row[9]);result=call_target((s32)row[6],(s32)row[7],(s32)row[8],scale);encode(got);if(guest(result)!=row[12]||ordinal!=row[13]||memcmp(got,wanted,4480)){for(j=0;j<4480;j++)if(got[j]!=wanted[j])break;fprintf(stderr,"case%u result%x want%x calls%u/%u byte%u got%x want%x\n",k,guest(result),row[12],ordinal,row[13],j,j<4480?got[j]:0,j<4480?wanted[j]:0);return 42;}}fclose(f);return 0;}
'''

def main():
    where=p.O/'native-sdk32';assert not where.exists();where.mkdir()
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    (where/'harness.c').write_text(PREFIX+HARNESS);(where/'caller.c').write_text(PREFIX+'extern u32 N240_route;\nResourceOwner215960 *call_target(s32 a,s32 b,s32 c,f32 d){ResourceOwner215960*(*volatile fn)(s32,s32,s32,f32)=func_151ED90C;if(N240_route)return fn(a,b,c,d);return func_151ED90C(a,b,c,d);}\n')
    vectors=where/'vectors.bin';cases=[(route,c)for route in range(2)for c in e.corpus(native=True)]
    with vectors.open('wb')as out:
        out.write(struct.pack('<I',len(cases)))
        for route,c in cases:
            initial=e.fixture(c);want=e.reference(c);row=[c.count,e.U(c.failure),e.U(c.parse_status),c.effects,c.alias,c.seed,e.U(c.kind),e.U(c.selector),e.U(c.mode),c.scale,c.fcsr,route,want['result'],len(want['calls']),0,0];out.write(struct.pack('<16I',*row))
            for memory in(initial,want['memory']):out.write(bytes(memory[base+j]for base,n in REGIONS for j in range(n)))
            for(t,args),obs in zip(want['calls'],want['observations']):out.write(struct.pack('<8I',t,*args,*([0]*(7-len(args)))));out.write(obs)
    selected=(p.O/'selected-source.c').read_text();a,b=p.function_span(selected,p.FN);body=selected[a:b];root=Path(tempfile.mkdtemp(prefix='cbfd-n240-native-'));shutil.copyfile(vectors,root/'vectors.bin');flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(where),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    def run(name,text,opt='-O2',lto=False,expected=0):
        source=where/(name+'-target.c');source.write_text(PREFIX+text+'\n');exe=where/(name+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(source),str(where/'caller.c'),str(where/'harness.c'),str(where/'native_runtime.c'),'-o',str(exe)];q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2200:]);dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(root/'vectors.bin')],capture_output=True,text=True);(where/(name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(name,q.returncode,q.stderr);print(json.dumps(dict(profile=name,exit=q.returncode,executions=len(cases)if not expected else 0)),flush=True);return dict(profile=name,exit=q.returncode)
    profiles=[run(name,body,opt,lto)for name,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    changes=[('size','0xA8, 1, 0, 1','0xA0, 1, 0, 1'),('flags','bytes, 1, 1, 1','bytes, 1, 0, 1'),('active','owner->active = 1','owner->active = 2'),('terminator','opcode != 0xDF','opcode != 0xDF && opcode != 0xEF'),('mask','0xFFFEFFFF','0xFFFDFFFF'),('render-mode','0x005041C8','0x005041C9'),('combine-clear','destination[0] = 0;','destination[0] = 1;'),('scale','1, mode, scale,','1, mode, 0.0f,'),('matrix-slot','+ 0x3E4','+ 0x3E0')]
    for name,old,new in changes:assert old in body;run('wrong-'+name,body.replace(old,new,1),expected=42)
    row=dict(cases_per_profile=len(cases),executions=len(cases)*4,profiles=profiles,SDK32_real_168_byte_owner_node_matrix_pointer_fields_and_u32_arrays=True,separate_target_provider_and_four_argument_caller_translation_units=True,direct_and_volatile_function_routes=True,strict_aliasing_trapping_UBSan_LTO_type_checks=True,all_public_4480_bytes_and_call_owner_snapshots_compared=True,float_scale_payloads_transported_without_arithmetic=True,valid_resource_counts=[0,1,2,3,4],source_destination_u32_overlap_cases=True,effective_controls=len(changes),vectors_sha256=p.sha(vectors),owned_temp_root=str(root),source_installed=False,matching_credit=0);(p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
