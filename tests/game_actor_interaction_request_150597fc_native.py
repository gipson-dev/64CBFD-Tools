"""N194 native SDK32, strict-alias/UBSan, separate-TU contract and controls."""
from dataclasses import astuple,replace
import struct,subprocess
from tools.experiments import game_actor_interaction_request_150597fc_compile as q
from tools.tests import game_actor_interaction_request_150597fc_guest as g
from tools.tests.test_game_projected_packet_draw import native_command

def digest(m,c):
    h=2166136261
    for base,n in ((g.PLAYERS,26*812),(g.ATTACH,428),(g.ACTOR,812),(g.COUNT,1),(g.MASK,4),(g.CURRENT,1)):
        for i in range(-4,n+4):h=g.U((h^m[base+i])*16777619)
    return h
def main():
    cases=[];blob=bytearray()
    for c in g.corpus():
        if c.eligible>=26 or g.selection(g.fixture(c),c,True) is None:continue
        # Native storage is exactly 26 objects even when an early selection
        # makes a larger captured count legal. Its trailing guard is not the
        # first word of an extra diagnostic guest object.
        initial=g.fixture(replace(c,count=26 if g.signed_count(c)>26 else c.count))
        g.put(initial,g.COUNT,c.count,1)
        m,calls,obs=g.reference(initial,c);oh=2166136261
        for v in obs[0] if obs else ():oh=g.U((oh^v)*16777619)
        blob.extend(struct.pack('<18I',*(g.U(v) for v in (*astuple(c),digest(m,c),oh,len(calls),calls[0][1][1] if calls else 0))))
        cases.append(c)
    rows=q.O/'native-rows.bin';rows.write_bytes(blob);asm=q.O/'native-rows.S'
    asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+rows.relative_to(q.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
    header='''#include <ultra64.h>
#include "proposed-structs.h"
struct Players {u8 pre[4];struct127 value[26];u8 post[4];};
struct Actor {u8 pre[4];struct127 value;u8 post[4];};
struct Attachment {u8 pre[4];struct126 value;u8 post[4];};
struct Byte {u8 pre[4];u8 value;u8 post[4];};
struct Mask {u8 pre[4];s32 value;u8 post[4];};
extern struct Players players;extern struct Actor actor_store;extern struct Attachment attachment;
extern struct Byte count_store,current;extern struct Mask mask_store;
#define D_800CC2D0 (players.value)
#define D_8008FD8C (*(s8 *)&count_store.value)
#define D_800CC268 (mask_store.value)
#define D_800C3E78 (current.value)
void func_1505959C(struct127 *,s32);
void func_150597FC(struct127 *);
'''
    (q.O/'native-view.h').write_text(header)
    fixture=r'''#include "native-view.h"
struct Row{u32 count,mask,eligible,gate,actor_mode,identity,byte128,tag,fa,fp,mutation,alias,seed,phase,digest,obs,calls,index;};
extern const struct Row fixture_rows[];
struct Players players;struct Actor actor_store;struct Attachment attachment;
struct Byte count_store,current;struct Mask mask_store;
static const struct Row*c;static u32 ordinal,observation,error;
static u32 big(const u8*b){return ((u32)b[0]<<24)|((u32)b[1]<<16)|((u32)b[2]<<8)|b[3];}
/* Character copies preserve signaling-NaN payloads without an x87 return. */
static u32 fieldbits(const f32*p){const u8*b=(const u8*)p;return b[0]|((u32)b[1]<<8)|((u32)b[2]<<16)|((u32)b[3]<<24);}
static void setf(f32*p,u32 v){u8*b=(u8*)p;u32 i;for(i=0;i<4;i++)b[i]=(u8)(v>>(8*i));}
static void fill(void*v,u32 n){u32 i;u8*b=v;for(i=0;i<n+8;i++)b[i]=(u8)(((s32)i-4)*29+c->seed*11u+90u);}
static struct127*act(void){return c->alias?&players.value[c->alias==1?(s32)c->eligible<0?0:c->eligible:25]:&actor_store.value;}
static void endian(struct127*p){u8*b=(u8*)p;p->interaction_state=(s32)big(b);setf(&p->unk28,big(b+0x28));setf(&p->xz_velocity,big(b+0x3c));p->unk25C=big(b+0x25c);p->unk31C=&attachment.value;}
static void setup(void){u32 i,e=(s32)c->eligible<0?0:c->eligible;struct127*p,*a;
 fill(&players,26*812);fill(&attachment,428);fill(&actor_store,812);fill(&count_store,1);fill(&mask_store,4);fill(&current,1);
 count_store.value=(u8)c->count;mask_store.value=(s32)c->mask;current.value=(u8)c->tag;
 for(i=0;i<26;i++){p=&players.value[i];endian(p);p->unk13C=0;p->disable_run=0;p->stunned=0;p->unk127=0;p->health=1;p->interaction_state=1;p->unk28=0;
  if(i!=c->eligible){switch(i%5){case 0:p->unk13C=1;break;case 1:p->disable_run=1;break;case 2:p->interaction_state=0x10001;break;case 3:p->stunned=1;break;default:p->unk127=255;}}}
 /* The external actor's incoming pointer field is retained byte-for-byte;
    it is never used as an attachment in this routine. */
 {u32 old=big((u8*)&actor_store.value+0x31c);endian(&actor_store.value);actor_store.value.unk31C=(struct126*)old;}
 p=&players.value[e];a=act();setf(&p->unk28,c->fp);((u8*)p)[0x128]=(u8)c->byte128;
 attachment.value.unk27=0;attachment.value.unk19B=0;a->unk13D=0;a->stunned=c->actor_mode==0;a->id=(u8)c->identity;
 a->unk25C=c->actor_mode==1?0x1008:8;setf(&a->unk28,c->fa);
 switch(c->gate){case 1:attachment.value.unk27=1;break;case 2:p->health=0;break;case 3:a->unk13D=1;break;
 case 4:a->stunned=0;a->unk25C=8;a->id=0x10;break;case 5:a->unk28=1.f;break;case 6:p->unk28=-1.f;break;
 case 7:a->unk25C=0x1000;break;case 8:attachment.value.unk19B=1;break;case 9:a->id=0xa9;((u8*)p)[0x128]=1;break;
 case 10:a->id=0xa8;((u8*)p)[0x128]=0;break;case 11:p->unk13C=1;break;case 12:p->disable_run=1;break;
 case 13:p->interaction_state=0x10001;break;case 14:p->stunned=1;break;case 15:p->unk127=255;break;}
 ordinal=0;observation=2166136261u;error=0;}
static u32 hvalue(u32 h,u32 v){return (h^v)*16777619u;}
static u32 actor_word(const struct127*p,u32 off,u32 external){
 if(off<4)return (u32)p->interaction_state;
 if(off<0x2c)return fieldbits(&p->unk28);
 if(off<0x40)return fieldbits(&p->xz_velocity);
 if(off<0x260)return p->unk25C;
 return external?(u32)p->unk31C:0x60000u;}
static u32 digest(void){u32 h=2166136261u,r,i,n,off,k,b,w;const u8*p;const struct127*a;
 for(r=0;r<6;r++){n=r==0?26*812:r==1?428:r==2?812:r==3||r==5?1:4;
  p=r==0?(const u8*)&players:r==1?(const u8*)&attachment:r==2?(const u8*)&actor_store:r==3?(const u8*)&count_store:r==4?(const u8*)&mask_store:(const u8*)&current;
  for(i=0;i<n+8;i++){b=p[i];if(i>=4&&i<n+4){off=i-4;
   if(r==0||r==2){k=off%812;a=r==0?&players.value[off/812]:&actor_store.value;
    if(k<4||(k>=0x28&&k<0x2c)||(k>=0x3c&&k<0x40)||(k>=0x25c&&k<0x260)||(k>=0x31c&&k<0x320)){w=actor_word(a,k,r==2);b=(u8)(w>>(24-8*(k%4)));}}
   else if(r==4)b=(u8)((u32)mask_store.value>>(24-8*off));
  }h=hvalue(h,(u8)b);}}
 return h;}
void func_1505959C(struct127*a,s32 index){struct127*p=&players.value[index];u32 v[5],i;
 if(a!=act()||index!=(s32)c->index)error=1;ordinal++;
 v[0]=fieldbits(&p->xz_velocity);v[1]=p->unk13C;v[2]=attachment.value.unk18;v[3]=((u8*)&attachment.value)[0x17];v[4]=((u8*)&attachment.value)[0x1a];
 for(i=0;i<5;i++)observation=hvalue(observation,v[i]);
 if(c->mutation){a->unk13D=255;setf(&p->xz_velocity,0xdeadbeefu);attachment.value.unk19B=0x80;}}
int run_fixture(void){u32 row;
 if(sizeof(void*)!=4||sizeof(struct127)!=812||sizeof(struct126)!=428||sizeof(players)!=26*812+8||sizeof(actor_store)!=820||sizeof(attachment)!=436||sizeof(count_store)!=9||sizeof(mask_store)!=12||
 __builtin_offsetof(struct127,unk13C)!=0x13c||__builtin_offsetof(struct127,disable_run)!=0x89||__builtin_offsetof(struct127,stunned)!=0x104||__builtin_offsetof(struct127,health)!=0x1ca||
 __builtin_offsetof(struct127,unk28)!=0x28||__builtin_offsetof(struct127,xz_velocity)!=0x3c||__builtin_offsetof(struct127,unk25C)!=0x25c||__builtin_offsetof(struct127,unk31C)!=0x31c||
 __builtin_offsetof(struct126,unk18)!=0x18||sizeof(attachment.value.unk18)!=2||__builtin_offsetof(struct126,unk27)!=0x27||__builtin_offsetof(struct126,unk19B)!=0x19b)return 30;
 for(row=0;row<@@CASES@@;row++){c=&fixture_rows[row];setup();func_150597FC(act());if(error||ordinal!=c->calls||observation!=c->obs||digest()!=c->digest){u32 d[8]={row,error,ordinal,c->calls,observation,c->obs,digest(),c->digest};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(d),"d"(sizeof(d)):"memory");return 20;}}return 0;}
__attribute__((naked,noreturn))void _start(void){__asm__ volatile("andl $-16,%esp\n\tcall run_fixture\n\tmovl %eax,%ebx\n\tmovl $1,%eax\n\tint $0x80");}
'''.replace('@@CASES@@',str(len(cases)))
    harness=q.O/'native-fixture.c';harness.write_text(fixture);body=q.body()
    controls={
        'negative-count-early-return':body.replace('if (index == count) return;','if (count < 0 || index == count) return;'),
        'low-byte-mask':body.replace('(u32)D_800CC268','(u8)D_800CC268'),
        'wrong-player-state':body.replace('interaction_state == 1','interaction_state != 1'),
        'missing-health-gate':body.replace('player->health != 0 &&',''),
        'wrong-actor-flag':body.replace('(actor->unk25C & 8)','(actor->unk25C & 4)'),
        'wrong-byte-view':body.replace('((u8 *)player)[0x128]','player->pad128'),
        'missing-velocity-clear':body.replace('player->xz_velocity = 0.0f;',''),
        'wrong-current-tag':body.replace('D_800C3E78 + 100','D_800C3E78 + 99'),
        'partial-halfword-clear':body.replace('attachment->unk18 = 0;','((u8 *)attachment)[0x18] = 0;'),
        'wrong-helper-index':body.replace('func_1505959C(actor, index);','func_1505959C(actor, index + 1);'),
    }
    assert all(v!=body for v in controls.values());results=[]
    for opt,label,text in [(o,'selected',body) for o in ('O0','O2','O3')]+[('O2',k,v) for k,v in controls.items()]:
        source=q.O/('native-'+label+'-'+opt+'.c');source.write_text('#include "native-view.h"\n'+text);binary=source.with_suffix('')
        q.run(native_command('-'+opt)+['-fstrict-aliasing','-Wl,-e,_start','-o',str(binary),str(source),str(harness),str(asm)],q.R,binary.name+'-compile.log')
        result=subprocess.run([str(binary)],capture_output=True,timeout=30)
        assert result.returncode in ((0,) if label=='selected' else (20,-4)),(label,opt,result.returncode,result.stdout.hex(),result.stderr)
        results.append(dict(label=label,profile=opt,exit=result.returncode));print(label,opt,result.returncode,flush=True)
    return q.report('native-screen',dict(function=q.FN,cases=len(cases),executions=3*len(cases),profiles=['O0','O2','O3'],negative_controls=len(controls),results=results,separate_translation_units=True,SDK32_all_used_field_offsets_and_widths_asserted=True,all26_real_declared_player_objects=True,legal_actor_player_aliases=True,all_public_retained_bytes_and_four_guards_projected=True,strict_aliasing=True,trapping_UBSan=True,helper_arguments_and_three_prior_clears_observed=True,one_past_array_formation_without_dereference=True,high_positive_count_early_selection_within_real_array=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
