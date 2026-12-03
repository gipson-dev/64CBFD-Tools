"""SDK32 native source against independently generated guest expectations."""
import json,struct,subprocess
from tools.experiments import game_actor_link_flag_150619a8_compile as q
from tools.tests import game_actor_link_flag_150619a8_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
def digest(m):
 h=2166136261
 for base in [g.BASE-4,g.EXTRA-4]:
  end=g.BASE+26*812+4 if base==g.BASE-4 else g.EXTRA+816
  for p in range(base,end):h=((h^m[p])*16777619)&0xffffffff
 return h
def calls_hash(calls):
 h=2166136261
 for t,(a,) in calls:
  kind={g.H1:1,g.H2:2,g.LOOKUP:3}[t];v=(a-g.BASE)//812 if kind!=3 else a
  for x in (kind,v):h=((h^x)*16777619)&0xffffffff
 return h
def main():
 cases=list(g.corpus())+[g.Case(n,3,n*5) for n in range(26)];blob=bytearray()
 for c in cases:
  initial=g.fixture(c);after,calls,_=g.reference(initial,c)
  blob.extend(struct.pack('<9I',c.count,c.mode,c.seed,c.identity,c.slot,c.phase,digest(after),calls_hash(calls),len(calls)))
 rows=q.O/'native-rows.bin';rows.write_bytes(blob);asm=q.O/'native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+rows.relative_to(q.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 view='''#include <ultra64.h>
#include "structs.h"
struct ActorTableView {u8 before[4];struct127 actors[26];u8 after[4];};
extern struct ActorTableView actor_table_storage;
#define D_800CC2D0 (actor_table_storage.actors)
void func_150617BC(struct127 *);
s32 func_150623F4();
struct127 *func_15083E90(s32);
'''
 (q.O/'native-view.h').write_text(view)
 fixture=r'''#include "native-view.h"
struct Row {u32 count,mode,seed,identity,slot,phase,digest,calls_hash,calls;};
extern const struct Row fixture_rows[];
struct ActorTableView actor_table_storage;
static struct {u8 before[4];struct127 actor;u8 after[4];} external_storage;
static const struct Row *c;static u32 ordinal,callhash,error;
static u8 *at(u32 i){return i<26?(u8*)&D_800CC2D0[i]:(u8*)&external_storage.actor;}
static void put_active(u8*p,u32 v){((struct127*)p)->interaction_state=(s32)v;}
static void note(u32 kind,u32 value){callhash=(callhash^kind)*16777619u;callhash=(callhash^value)*16777619u;ordinal++;}
void func_150617BC(struct127*p){u32 i=(u32)(p-D_800CC2D0);u8*b=(u8*)p;note(1,i);if(i>=25)error=31;
 if(c->mode&1)put_active(b,0);if(c->mode&2)b[0x2FA]^=128;if(c->mode&4)b[0x20B+(i&3)]=(u8)((i+c->seed)%255+1);}
s32 func_150623F4(struct127*p){static const u32 values[]={0,1,0x80000000u,0xFFFFFFFFu,0x100};u32 i=(u32)(p-D_800CC2D0);note(2,i);if(i>=25)error=32;
 if(c->mode&2)((u8*)p)[0x2FA]^=64;return c->mode==0||c->mode==3||c->mode==7?0:(s32)values[(i+c->seed)%5];}
struct127 *func_15083E90(s32 value){u32 v=(u32)value,kind;note(3,v);if(!v||v>255)error=33;
 if(c->mode==7)at((c->seed+ordinal)%25)[0x2FA]^=0x81;if(c->mode==0)return 0;
 kind=(v+c->mode+c->seed)%5;return kind==0?0:kind==1?&D_800CC2D0[(v+c->seed)%25]:kind==2?&D_800CC2D0[(v+c->seed+24)%25]:kind==3?&D_800CC2D0[25]:&external_storage.actor;}
void func_150619A8(void);
static void setup(void){u32 i,j,v;static const u32 active[]={0,1,0x80000000u,0xFFFFFFFFu,0x100};static const u32 nonzero[]={1,0x80000000u,0xFFFFFFFFu,0x100};static const u8 timers[]={0,1,255,2};static const u8 ids[]={1,128,255,0};
 for(i=0;i<27;i++){u8*whole=i<26?(u8*)&actor_table_storage:(u8*)&external_storage;u32 start=i<26?i*812:0;u8*p=whole+start+4;
  for(j=0;j<820;j++)whole[start+j]=(u8)(((s32)j-4)*29+i*7+c->seed*11+90);
  v=c->mode==3?nonzero[(i+c->seed)%4]:active[(i+c->seed)%5];put_active(p,i<c->count?v:0);
  p[0x2FD]=timers[(i+c->seed)%4];p[0x2FA]=(u8)(i*19+c->seed*13);
  for(j=0;j<4;j++)p[0x20B+j]=c->mode==0?0:c->mode<4?(u8)((i+j+c->seed)%26+1):ids[(i+j+c->seed)%4];if(c->identity)p[0x20B+c->slot]=(u8)c->identity;}
 ordinal=error=0;callhash=2166136261u;}
static u32 digest(void){u32 h=2166136261u,i,j,v;u8*p;
 for(i=0;i<2;i++){u32 count=i?1:26;p=i?(u8*)&external_storage:(u8*)&actor_table_storage;
  for(j=0;j<count*812+8;j++){u32 off=j-4,within=off%812;u8 b=p[j];
   if(j>=4&&j<count*812+4&&within<4){v=(u32)((struct127*)(p+4+(off/812)*812))->interaction_state;b=(u8)(v>>(24-within*8));}
   h=(h^b)*16777619u;}}
 return h;}
int run_fixture(void){u32 row;if(sizeof(void*)!=4||sizeof(s32)!=4||sizeof(struct127)!=812||__builtin_offsetof(struct127,interaction_state)!=0||__builtin_offsetof(struct127,unk2FA)!=0x2FA)return 30;
 for(row=0;row<@@CASES@@;row++){c=&fixture_rows[row];setup();func_150619A8();if(error||ordinal!=c->calls||callhash!=c->calls_hash||digest()!=c->digest)return 20;}return 0;}
__attribute__((naked,noreturn)) void _start(void){__asm__ volatile("andl $-16,%esp\n\tcall run_fixture\n\tmovl %eax,%ebx\n\tmovl $1,%eax\n\tint $0x80");}
'''.replace('@@CASES@@',str(len(cases)))
 (q.O/'native_fixture.c.in').write_text(fixture);harness=q.O/'native-fixture.c';harness.write_text(fixture)
 body=q.body();controls={
  'miss-last-actor':body.replace('i < 25','i < 24'),
  'timer-underflow':body.replace('if (((u8 *)actor)[0x2FD] != 0)','if (1)'),
  'truncate-helper-result':body.replace('func_150623F4(actor) != 0','(u8)func_150623F4(actor) != 0'),
  'missing-fourth-link':body.replace('j < 4','j < 3'),
  'wrong-linked-flag':body.replace('(linked->unk2FA & 1) != 0','(linked->unk2FA & 2) != 0'),
  'recheck-activity':body.replace('if (func_150623F4(actor) != 0)','if (actor->interaction_state != 0 && func_150623F4(actor) != 0)'),
  'wrong-index':body.replace('index = pending[i];','index = pending[i] ^ 1;'),
  'reverse-queue':body.replace('for (i = 0; i < count; i++)','for (i = count - 1; i >= 0; i--)')}
 assert all(b!=body for b in controls.values());results=[]
 for opt,label,b in [(o,'selected',body) for o in ('O0','O2','O3')]+[('O2',k,b) for k,b in controls.items()]:
  source=q.O/('native-'+label+'-'+opt+'.c');source.write_text('#include "native-view.h"\n'+b);binary=source.with_suffix('')
  command=native_command('-'+opt)+['-fstrict-aliasing','-Wl,-e,_start','-o',str(binary),str(source),str(harness),str(asm)]
  q.run(command,log=binary.name+'-compile.log');p=subprocess.run([str(binary)],capture_output=True,timeout=30)
  assert p.returncode in ((0,) if label=='selected' else (20,-4)),(label,opt,p.returncode,p.stderr)
  results.append(dict(label=label,profile=opt,exit=p.returncode));print(label,opt,p.returncode,flush=True)
 return q.report('native-screen',dict(function=q.FN,cases=len(cases),executions=3*len(cases),profiles=['O0','O2','O3'],negative_controls=len(controls),results=results,SDK32_layout_assertions=True,separate_translation_units=True,strict_aliasing=True,trapping_UBSan=True,actual_enclosing_C_subobject_view=True,all_public_bytes_and_ordered_provider_calls_checked=True,guest_numeric_state_words_projected_to_native_endian=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
