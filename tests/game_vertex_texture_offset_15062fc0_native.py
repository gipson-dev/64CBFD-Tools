"""Actual source, native32 typed aliases, byte reference and effective controls."""
from pathlib import Path
from tools.experiments import game_vertex_texture_offset_15062fc0_packet as target_packet
import hashlib,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_remaining_donor_candidates import function_span
HEADER=r'''
typedef unsigned char u8; typedef signed char s8;
typedef unsigned short u16; typedef signed short s16;
typedef unsigned int u32; typedef signed int s32;
typedef unsigned long long u64;
#define NULL ((void*)0)
typedef union __attribute__((aligned(8))) { struct {s16 ob[3];u16 flag;s16 tc[2];u8 cn[4];} v;u64 force_alignment;} Vtx;
typedef struct {u8 prefix[4];u8 id;u8 gap5[0x1C8-5];u8 pad1C8;u8 gap1C9[0x28C-0x1C9];Vtx *banks[40];} struct127;
typedef char abi_pointer_32[sizeof(void*)==4?1:-1];
typedef char abi_vertex_16[sizeof(Vtx)==16?1:-1];
typedef char abi_actor_32c[sizeof(struct127)==0x32C?1:-1];
typedef char abi_mesh_1c8[__builtin_offsetof(struct127,pad1C8)==0x1C8?1:-1];
typedef char abi_banks_28c[__builtin_offsetof(struct127,banks)==0x28C?1:-1];
extern u8 D_800BE9C0;extern u32 D_800C4020[];
void func_15062FC0(struct127*,s32,s32,s32,s32,s32,u32,u32);
typedef struct {u32 id,mesh,bank,alias,present,previous_null;u16 s,t;s32 part,sp,tp,count,unused;u32 ds,dt;} Case;
void initialize_tables(void);s32 table_delta(u32,s32);u32 tables_unchanged(void);
void reference(u8*,u32,u32,s32,s32,s32,u32,u32);
'''
PROVIDER=r'''
#include "native-vertices.h"
u8 D_800BE9C0;u32 D_800C4020[256];static s32 parts[256][4];
static const s32 choices[4]={-4,-1,0,7};
__attribute__((noipa))void initialize_tables(void){u32 i,j;for(i=0;i<256;i++){D_800C4020[i]=(u32)parts[i];for(j=0;j<4;j++)parts[i][j]=choices[(i+j)&3];}}
__attribute__((noipa))s32 table_delta(u32 id,s32 part){return part==-1?0:choices[(id+(u32)part)&3];}
__attribute__((noipa))u32 tables_unchanged(void){u32 i,j;for(i=0;i<256;i++){if(D_800C4020[i]!=(u32)parts[i])return 0;for(j=0;j<4;j++)if(parts[i][j]!=choices[(i+j)&3])return 0;}return 1;}
'''
REFERENCE=r'''
#include "native-vertices.h"
static u32 word16(const u8*p){return p[0]|((u32)p[1]<<8);}
static s32 signed16(const u8*p){u32 x=word16(p);return (s32)(x^32768u)-32768;}
static void store16(u8*p,u32 x){p[0]=(u8)x;p[1]=(u8)(x>>8);}
__attribute__((noipa))void reference(u8*bytes,u32 destination,u32 source,s32 count,s32 sp,s32 tp,u32 ds,u32 dt){s32 x,y,i;
 if(ds){x=signed16(bytes+destination+8);if(x>sp)ds-=((u32)sp);else if(x<0)ds+=((u32)sp);}
 if(dt){y=signed16(bytes+destination+10);if(y>tp)dt-=((u32)tp);else if(y<0)dt+=((u32)tp);}
 for(i=0;i<count;i++){x=signed16(bytes+source+(u32)i*16+8);store16(bytes+destination+(u32)i*16+8,(u32)x+ds);y=signed16(bytes+source+(u32)i*16+10);store16(bytes+destination+(u32)i*16+10,(u32)y+dt);}
}
'''
HARNESS=r'''
#include "native-vertices.h"
typedef struct {u8 before[32];struct127 actor;Vtx pool[320];u8 after[32];} World;
static World world;static u8 expected[sizeof(World)],actor_before[sizeof(struct127)];
static const s32 periods[9]={(s32)0x80000000u,-65536,-32769,-1,0,1,32767,65536,0x7fffffff};
static const u32 offsets[9]={0,1,32767,32768,65535,65536,0x7fffffffu,0x80000000u,0xffffffffu};
static const s32 counts[13]={-1,0,1,2,3,4,5,7,8,9,12,28,124};
static const s32 starts[8]={80,16,15,17,12,20,8,24};
static void copy(u8*d,const u8*s,u32 n){u32 i;for(i=0;i<n;i++)d[i]=s[i];}
static void report(u32 a,u32 b,u32 c,u32 d){u32 x[4]={a,b,c,d};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(x),"d"(16):"memory");}
static u32 check(const Case*c,u32 ordinal){u32 i,j,here,other,source_at,dest_at; s32 delta,previous;u8 *bytes=(u8*)&world;
 for(i=0;i<sizeof(World);i++)bytes[i]=(u8)(i*29+c->id*13+c->s*3+c->t*7);
 for(i=0;i<sizeof(struct127);i++)((u8*)&world.actor)[i]=0;
 for(i=0;i<320;i++){world.pool[i].v.tc[0]=(s16)((u32)c->s+i*257u);world.pool[i].v.tc[1]=(s16)((u32)c->t+i*131u);}
 for(i=0;i<40;i++)world.actor.banks[i]=world.pool+32;
 world.actor.id=(u8)c->id;world.actor.pad1C8=(u8)c->mesh;here=c->mesh*2+c->bank;other=c->mesh*2+(c->bank==0);
 if(here>=40||other>=40){report(ordinal,99,here,other);return 99;}
 previous=starts[c->alias&7];world.actor.banks[here]=c->present?world.pool+16:NULL;world.actor.banks[other]=c->previous_null?NULL:world.pool+previous;D_800BE9C0=(u8)c->bank;
 copy(expected,bytes,sizeof(World));copy(actor_before,(const u8*)&world.actor,sizeof(struct127));
 if(c->present){delta=table_delta(c->id,c->part);dest_at=__builtin_offsetof(World,pool)+(u32)(16+delta)*16;source_at=__builtin_offsetof(World,pool)+(u32)(previous+delta)*16;reference(expected,dest_at,source_at,c->count,c->sp,c->tp,c->ds,c->dt);}
 func_15062FC0(&world.actor,c->part,c->unused,c->sp,c->tp,c->count,c->ds,c->dt);
 if(D_800BE9C0!=(u8)c->bank){report(ordinal,3,D_800BE9C0,c->bank);return 42;}
 for(j=0;j<sizeof(struct127);j++)if(((u8*)&world.actor)[j]!=actor_before[j]){report(ordinal,4,j,((u8*)&world.actor)[j]);return 42;}
 for(j=0;j<sizeof(World);j++)if(bytes[j]!=expected[j]){report(ordinal,2,j,bytes[j]);return 42;}
 return 0;}
static s32 run(void){Case c;u32 i,j,b,k,a,p,n,s,d,present,ordinal=0,code;for(i=0;i<sizeof(c);i++)((u8*)&c)[i]=0;initialize_tables();
 c.present=1;c.part=-1;
 for(b=0;b<2;b++)for(i=0;i<65536;i++){c.bank=b;c.id=i>>8;c.mesh=(i>>4)%20;c.alias=i&7;c.s=(u16)(i-16u*257u);c.t=(u16)((i^0xa55au)-16u*131u);c.sp=periods[i%9];c.tp=periods[(i/9)%9];c.count=counts[i%13];c.ds=offsets[1+i%8];c.dt=offsets[1+(i/8)%8];c.unused=(s32)(0x9e3779b9u*i);code=check(&c,ordinal++);if(code)return(s32)code;}
 for(b=0;b<2;b++)for(a=0;a<8;a++)for(p=0;p<5;p++)for(n=0;n<13;n++)for(s=0;s<9;s++)for(d=0;d<9;d++)for(present=0;present<2;present++){
  c.bank=b;c.mesh=(s+d)%20;c.id=(a*37+p*11+s*13+d*19)&255;c.alias=a;c.part=(s32)p-1;c.count=counts[n];c.sp=periods[s];c.tp=periods[(s+4)%9];c.ds=offsets[d];c.dt=offsets[(d+5)%9];c.s=(u16)(s*8191u+n*257u);c.t=(u16)(d*8191u+a*131u);c.present=present;c.unused=(s32)(0x80000000u+ordinal);code=check(&c,ordinal++);if(code)return(s32)code;}
 c.present=1;c.previous_null=0;
 for(b=0;b<40;b++)for(k=0;k<20;k++)if(2*k+b<40)for(i=0;i<256;i++){
  c.bank=b;c.mesh=k;c.id=i;c.part=(s32)(i%5)-1;c.alias=i&7;c.count=7;c.sp=(s32)(i*257)-32768;c.tp=0;c.s=(u16)i;c.t=(u16)~i;c.ds=0x80000000u+i;c.dt=0xffffffffu-i;c.unused=(s32)(0x12345678u+i);code=check(&c,ordinal++);if(code)return(s32)code;}
 for(i=0;i<256;i++)for(j=0;j<4;j++)for(b=0;b<2;b++){
  c.bank=b;c.mesh=i%20;c.id=i;c.part=-1;c.present=j&1;c.previous_null=1;c.count=(j&2)?-1:0;c.sp=periods[i%9];c.tp=periods[(i+1)%9];c.ds=offsets[i%9];c.dt=offsets[(i+1)%9];c.s=(u16)(i*257);c.t=(u16)(~i*131);code=check(&c,ordinal++);if(code)return(s32)code;}
 if(!tables_unchanged()){report(ordinal,5,0,0);return 42;}report(ordinal,0,0,0);return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
def main():
 target_packet.prepare()
 source=(O/'selected-source.c').read_text();a,z=function_span(source,'func_15062FC0');body=source[a:z];assert hashlib.sha256(source.encode()).hexdigest()=='f926ecb639c9c7e9ac1fe7724954be4953eab3a30d2a6b98802f24a6c692f1e4'
 (O/'native-vertices.h').write_text(HEADER)
 for n,s in [('provider',PROVIDER),('reference',REFERENCE),('fixture',HARNESS)]:(O/('native-vertices-'+n+'.c')).write_text(s)
 flags=['cc','-m32','-std=gnu11','-ffreestanding','-fno-builtin','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-fstrict-aliasing','-fsanitize=undefined','-fno-sanitize-recover=all','-fsanitize-undefined-trap-on-error','-flto','-Werror=lto-type-mismatch','-Wall','-Wextra','-Werror','-Wno-unused-parameter','-Wno-misleading-indentation']
 def run(name,text,opt,want):
  path=O/(name+'.c');path.write_text('#include "native-vertices.h"\n__attribute__((noipa))\n'+text+'\n');exe=path.with_suffix('.exe');q=subprocess.run([*flags,opt,str(path),*[str(O/('native-vertices-'+n+'.c'))for n in('provider','reference','fixture')],'-o',str(exe)],capture_output=True,text=True);(O/(name+'-compile.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2000:])
  q=subprocess.run([str(exe)],capture_output=True,timeout=60);values=list(struct.unpack('<4I',q.stdout))if len(q.stdout)==16 else q.stdout.hex();row=dict(name=name,opt=opt,exit=q.returncode,diagnostic=values,source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),binary_sha256=hashlib.sha256(exe.read_bytes()).hexdigest());assert q.returncode==want and len(q.stdout)==16,(row,q.stderr)
  if want==0:assert values==[409120,0,0,0],values
  print(json.dumps(row),flush=True);return row
 profiles=[run('native'+opt,body,opt,0)for opt in('-O0','-O2','-O3')]
 controls={'wrong-bank-stride':body.replace('pad1C8 * 8','pad1C8 * 4',1),'wrong-other-bank':body.replace('(bank == 0)','(bank != 0)',1),'wrong-part':body.replace('[part];','[(part + 1) & 3];',1),'skip-S-wrap':body.replace('if (sOffset != 0)','if (0)',1),'skip-T-wrap':body.replace('if (tOffset != 0)','if (0)',1),'unsigned-current-S':body.replace('current->v.tc[0] > (s32)sSpan','(u16)current->v.tc[0] > (s32)sSpan',1),'unsigned-period-compare':body.replace('current->v.tc[0] > (s32)sSpan','(u32)(s32)current->v.tc[0] > sSpan',1),'write-S-to-T':body.replace('current[index].v.tc[0] =','current[index].v.tc[1] =',1),'ignore-part':body.replace('if (part != -1)','if (0)',1),'skip-last-vertex':body.replace('index < count','index + 1 < count',1)}
 negatives=[]
 for name,text in controls.items():assert text!=body;negatives.append(run('control-'+name,text,'-O2',42))
 q=dict(cases_per_profile=409120,profiles=profiles,effective_controls=negatives,all65536_signed_S_and_T_coordinate_bits=True,all256_identity_bytes=True,all_valid_within_actor_mesh_bank_pairs=True,valid_Vtx_array_aliases=8,NULL_current_and_unused_NULL_previous=True,negative_zero_and_unroll_boundary_counts=True,integer_offsets_wrap_modulo32=True,byte_offset_reference=True,separate_translation_units=True,strict_aliasing_UBSan_traps_and_LTO_types=True,guest_only_object_home_and_misaligned_vertex_aliases=True,actual_source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','effective_controls')}),flush=True);return q
if __name__=='__main__':main()
