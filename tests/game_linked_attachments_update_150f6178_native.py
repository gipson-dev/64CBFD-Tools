"""Separate SDK32 C units, original-guest vectors and complete canonical bytes."""
from pathlib import Path
from tools.experiments import game_linked_attachments_update_150f6178_packet as target_packet
from dataclasses import replace
import hashlib,json,math,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.tests import game_linked_attachments_update_150f6178_reference as g
from tools.tests import game_linked_attachments_update_150f6178_guest as guest_full
from tools.experiments import game_linked_attachments_update_150f6178_objects as objects
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
REGIONS=((g.RECORD-16,104,48),(g.OWNER,1024,0),(g.OWNER2,1024,0),(g.FIRST,1024,0),(g.OTHER,1024,0),(g.SECOND,1024,0),(g.SECOND2,1024,0),(g.RENDER,128,0),(g.RENDER2,128,0),(g.G[0],12,None),(g.G[1],12,None),(0xa0000,128,0))
def baseline(c):return bytes(0 if offset is None else((j+offset)*29+c.seed*11+90)&255 for _,n,offset in REGIONS for j in range(n))
def flat(m):return bytes(m[p+j]for p,n,_ in REGIONS for j in range(n))
def vectors():
 rows=[c for c in guest_full.rows()if c.alias<2 and not c.mode&32 and all(math.isfinite(g.floating(v))and -2147483648<=math.trunc(g.floating(v))<2147483648 for v in c.values)]
 for v,mode,alias in __import__('itertools').product((-32768.75,-32768.,-1.99,-0.,0.,.999,32767.75,32768.,65535.,1e7,2147483520.,-2147483648.),(0,31),(0,1)):rows.append(g.Case(values=(g.bits(v),g.bits(-3.25),g.bits(123.75)),mode=mode,alias=alias,seed=len(rows)))
 edits=[];out=[];retail=objects.original()
 for c in rows:
  initial=g.fixture(c);expected,calls,fcsr=g.reference(initial,c);machine=g.Oracle(retail,c).run();assert g.public(machine.memory)==expected and machine.canonical==calls and machine.fcsr==fcsr
  before,after=flat(initial),flat(expected);s=len(edits);edits.extend((i,v)for i,(a,v)in enumerate(zip(baseline(c),before))if a!=v);n=len(edits)-s;t=len(edits);edits.extend((i,v)for i,(a,v)in enumerate(zip(before,after))if a!=v);out.append((c,s,n,t,len(edits)-t,len(calls)))
 def arr(values):return'{'+','.join(f'0x{g.U(v):X}u'for v in values)+'}'
 text='typedef struct {u32 offset,value;} Edit;\ntypedef struct {u32 active,match,matrix,flags,children,mode,alias,seed,values[3],direction[3],initialStart,initialCount,finalStart,finalCount,calls;} Row;\n'
 text+='static const u32 lengths[]='+arr(n for _,n,_ in REGIONS)+';\nstatic const Edit edits[]={'+','.join('{%du,%du}'%(i,v)for i,v in edits)+'};\n'
 text+='static const Row rows[]={'+','.join('{'+','.join([*(f'{v}u'for v in(c.active,c.match,c.matrix,c.flags,c.children,c.mode,c.alias,c.seed)),arr(c.values),arr(g.output(c)[1]),*(f'{v}u'for v in(s,n,t,z,calls))])+'}'for c,s,n,t,z,calls in out)+'};\n'
 (O/'native-vectors.h').write_text(text);return len(rows),len(edits)
HARNESS=r'''
typedef struct {u8 before[16];LinkedRecord1228D0 record;u8 after[32];} RootStorage;
typedef struct {u32 active;u8 retained04[0x37];u8 identity;u8 retained3C[0x58];u32 flags;u8 retained98[0x13C];u8 *matrix;u8 tail[1024-472];} OwnerStorage;
typedef struct {u8 retained00[20];struct226 *renderer;u8 retained18[0x1C];struct17 position,direction;u8 retained4C[0xC4];AttachmentState1228D0 state;u8 tail[1024-0x16C];} ChildStorage;
typedef struct {struct226 value;u8 tail[128-sizeof(struct226)];} RendererStorage;
typedef char layouts[sizeof(void*)==4&&sizeof(struct260)==36&&sizeof(struct17)==12&&sizeof(LinkedAttachments1228D0)==16&&sizeof(LinkedRecord1228D0)==56&&sizeof(RootStorage)==104&&sizeof(OwnerStorage)==1024&&sizeof(ChildStorage)==1024&&sizeof(RendererStorage)==128&&__builtin_offsetof(LinkedRecord1228D0,attachments)==40&&__builtin_offsetof(OwnerStorage,matrix)==468&&__builtin_offsetof(ChildStorage,position)==52&&__builtin_offsetof(ChildStorage,state)==272&&__builtin_offsetof(AttachmentState1228D0,flags)==88&&__builtin_offsetof(struct226,unkE)==14?1:-1];
struct17 D_800A1B18,D_800A1B24;
static RootStorage root;static OwnerStorage owners[2];static ChildStorage children[4];static RendererStorage renderers[2];static u8 matrixBytes[128],expected[6656];static u32 rowIndex,bad,callIndex;
static void check(u32 yes){if(!yes)bad=1;}
static void setFloat(f32 *p,u32 v){__builtin_memcpy(p,&v,4);}
static u32 floatWord(const f32 *p){u32 v;__builtin_memcpy(&v,p,4);return v;}
static void setVector(struct17 *v,u32 a,u32 b,u32 c){setFloat(&v->unk0,a);setFloat(&v->unk4,b);setFloat(&v->unk8,c);}
static u32 vectorWord(const struct17 *v,u32 i){return floatWord(i==0?&v->unk0:i==1?&v->unk4:&v->unk8);}
static u32 bigByte(u32 v,u32 at,u32 n){return(v>>(8*(n-1-at)))&255u;}
static u32 address(const void *p){
 u32 i;if(!p)return 0;for(i=0;i<2;i++){if(p==&owners[i])return i?0x52000:0x50000;if(p==&renderers[i].value)return i?0x92000:0x90000;}
 for(i=0;i<4;i++)if(p==&children[i])return 0x70000u+(i<2?i*0x2000u:0x10000u+(i-2)*0x2000u);
 if(p==matrixBytes)return 0xA0000;check(0);return 0;
}
static u8 *region(u32 i){if(i==0)return(u8*)&root;if(i<3)return(u8*)&owners[i-1];if(i<7)return(u8*)&children[i-3];if(i<9)return(u8*)&renderers[i-7];if(i<11)return(u8*)(i==9?&D_800A1B18:&D_800A1B24);return matrixBytes;}
static u32 seedByte(u32 i,u32 offset){return((i+offset)*29+rows[rowIndex].seed*11+90)&255u;}
static u32 seedWord(u32 i){return(seedByte(i,0)<<24)|(seedByte(i+1,0)<<16)|(seedByte(i+2,0)<<8)|seedByte(i+3,0);}
static u32 canonical(u32 reg,u32 i){
 u8 *p=region(reg);
 if(reg==0){
  if(i>=16){u32 k=i-16;if(k>=14&&k<16)return bigByte((u16)root.record.header.unkE,k-14,2);
   if(k>=40&&k<44)return bigByte(address(root.record.attachments.owner),k-40,4);
   if(k>=48&&k<52)return bigByte(address(root.record.attachments.first),k-48,4);
   if(k>=52&&k<56)return bigByte(address(root.record.attachments.second),k-52,4);}
 }else if(reg<3){OwnerStorage *o=&owners[reg-1];if(i<4)return bigByte(o->active,i,4);if(i>=148&&i<152)return bigByte(o->flags,i-148,4);if(i>=468&&i<472)return bigByte(address(o->matrix),i-468,4);
 }else if(reg<7){ChildStorage *o=&children[reg-3];if(i>=20&&i<24)return bigByte(address(o->renderer),i-20,4);
  if(i>=52&&i<76){u32 k=i-52;return bigByte(vectorWord(k<12?&o->position:&o->direction,(k%12)/4),k%4,4);}
  if(i>=344&&i<348)return bigByte(floatWord(&o->state.value48),i-344,4);if(i>=348&&i<352)return bigByte(floatWord(&o->state.value4C),i-348,4);
 }else if(reg<9){struct226 *o=&renderers[reg-7].value;if(i>=14&&i<20){u32 j=(i-14)/2,v=j==0?(u16)o->unkE:j==1?(u16)o->unk10:(u16)o->unk12;return bigByte(v,(i-14)%2,2);}
 }else if(reg<11)return bigByte(vectorWord(reg==9?&D_800A1B18:&D_800A1B24,i/4),i%4,4);
 return p[i];
}
static void compare(void){u32 i,j,n=0;for(i=0;i<12;i++)for(j=0;j<lengths[i];j++)check(canonical(i,j)==expected[n++]);check(n==sizeof(expected));}
static void apply(u32 start,u32 count){u32 i;for(i=start;i<start+count;i++){check(edits[i].offset<sizeof(expected));if(edits[i].offset<sizeof(expected))expected[edits[i].offset]=(u8)edits[i].value;}}
void func_15145EA4(struct17 **inputs,struct17 **outputs,u8 *matrix,s32 count){
 const Row *r=&rows[rowIndex];LinkedAttachments1228D0 *data=&root.record.attachments;
 check(callIndex++<r->calls);compare();check(inputs[0]==&D_800A1B18&&inputs[1]==&D_800A1B24&&matrix==matrixBytes&&count==2);
 check(outputs[0]&&outputs[1]&&outputs[0]!=outputs[1]&&!((u32)outputs[0]&3)&&!((u32)outputs[1]&3));
 if(!outputs[0]||!outputs[1])return;setVector(outputs[0],r->values[0],r->values[1],r->values[2]);setVector(outputs[1],r->direction[0],r->direction[1],r->direction[2]);
 if(r->mode&1)data->first=(u8*)&children[1];if(r->mode&2)data->second=(u8*)&children[3];
 if(r->mode&4){owners[0].active=0;owners[0].identity^=0x55;owners[0].flags=2;owners[0].matrix=0;}
 if(r->mode&8){data->first=0;data->second=0;}
 if(r->mode&16){data->owner=(u8*)&owners[1];setFloat(&D_800A1B18.unk0,0x7FC12345);}
}
static int run(void){
 u32 i,j,n;
 for(rowIndex=0;rowIndex<sizeof(rows)/sizeof(rows[0]);rowIndex++){
  const Row *r=&rows[rowIndex];bad=callIndex=0;n=0;
  for(i=0;i<12;i++)for(j=0;j<lengths[i];j++){u32 v=i==9||i==10?0:seedByte(j,i==0?48:0);region(i)[j]=(u8)v;expected[n++]=(u8)v;}
  root.record.header.unkE=0x1234;root.record.attachments.owner=(u8*)&owners[0];root.record.attachments.ownerId=0x87;
  root.record.attachments.first=(r->children&1)?(u8*)&children[0]:0;root.record.attachments.second=(r->children&2)?(u8*)&children[r->alias?0:2]:0;
  for(i=0;i<2;i++){owners[i].active=r->active;owners[i].identity=(u8)(r->match?0x87:0x86);owners[i].flags=r->flags;owners[i].matrix=r->matrix?matrixBytes:0;
   renderers[i].value.unkE=(s16)((seedByte(14,0)<<8)|seedByte(15,0));renderers[i].value.unk10=(s16)((seedByte(16,0)<<8)|seedByte(17,0));renderers[i].value.unk12=(s16)((seedByte(18,0)<<8)|seedByte(19,0));}
  for(i=0;i<4;i++){children[i].renderer=&renderers[i%2].value;setVector(&children[i].position,seedWord(52),seedWord(56),seedWord(60));setVector(&children[i].direction,seedWord(64),seedWord(68),seedWord(72));setFloat(&children[i].state.value48,seedWord(344));setFloat(&children[i].state.value4C,seedWord(348));}
  setVector(&D_800A1B18,0,0x3F800000,0x40000000);setVector(&D_800A1B24,0x40400000,0x40800000,0x40A00000);
  apply(r->initialStart,r->initialCount);compare();if(bad)return 42;
  func_150F6178(&root.record.header);apply(r->finalStart,r->finalCount);compare();check(callIndex==r->calls);if(bad)return 42;
 }return 0;
}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){int code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
def main():
 target_packet.prepare()
 count,edits=vectors();source=(O/'selected-source.c').read_text();a,z=function_span(source,'func_150F6178');body=source[a:z];start=source.index('typedef struct {\n    u8 retained00[0x48];');types=source[start:a];header='#include <ultra64.h>\n#include "functions.h"\n'+types+'\nvoid func_150F6178(struct260 *);\n';(O/'native-types.h').write_text(header);(O/'native-harness.c').write_text('#include "native-types.h"\n#include "native-vectors.h"\n'+HARNESS)
 controls={'wrong-active-gate':body.replace('*(s32 *)owner == 0','*(s32 *)owner == 1'),'wrong-epoch-gate':body.replace('data->ownerId != owner[0x3B]','data->ownerId == owner[0x3B]'),'wrong-matrix-flag':body.replace(' & 2)',' & 1)'),'wrong-helper-count':body.replace('*(u8 **)(owner + 0x1D4), 2);','*(u8 **)(owner + 0x1D4), 1);'),'wrong-second-input':body.replace('inputs[1] = &D_800A1B24','inputs[1] = &D_800A1B18'),'wrong-enabled-flags':body.replace('first[0x168] |= 1','first[0x168] = 0'),'wrong-disabled-flags':body.replace('state->flags &= ~1','state->flags |= 1'),'wrong-width':body.replace('parameters->value48 = 4.0f','parameters->value48 = 8.0f'),'wrong-y-component':body.replace('renderer->unk10 = (s32)position.unk4','renderer->unk10 = (s32)position.unk0'),'wrong-renderer-hide':body.replace('renderer->unk9 = 1','renderer->unk9 = 0')}
 profiles=[];negative=[]
 for label,text,opt in [('O0',body,'-O0'),('O2',body,'-O2'),('O3',body,'-O3')]+[(k,v,'-O2')for k,v in controls.items()]:
  if label in controls:assert text!=body,label
  path=O/('native-'+label+'.c');path.write_text('#include "native-types.h"\n'+text+'\n');exe=O/('native-'+label);q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-fno-inline','-flto','-Werror=lto-type-mismatch',str(path),str(O/'native-harness.c'),'-o',str(exe)],capture_output=True,text=True,cwd=R);(O/('native-'+label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr)
  q=subprocess.run([str(exe)],capture_output=True,timeout=30);assert q.returncode==(42 if label in controls else 0),(label,q.returncode)
  (negative if label in controls else profiles).append(dict(label=label,exit=q.returncode));print(json.dumps(dict(profile=label,exit=q.returncode)),flush=True)
 report=dict(cases_per_profile=count,profiles=profiles,effective_controls=negative,SDK32_layout=True,separate_translation_units=True,strict_aliasing_trapping_UBSan_LTO_types=True,original_guest_checked_vectors=True,complete_canonical_public_bytes_per_case=sum(n for _,n,_ in REGIONS),sparse_vector_edits=edits,all_four_helper_argument_words_and_vector_lists_checked=True,all_public_bytes_compared_without_hashing=True,valid_shared_child_aliases=True,nonfinite_and_incoming_home_mutations_guest_only=True,provider_opaque_not_actual_definition=True,source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
