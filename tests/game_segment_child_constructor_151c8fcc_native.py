from tools.experiments import game_segment_child_constructor_151c8fcc_packet as target_packet
"""Actual SDK32 body: declared objects, initialized fields and owner-copy ABI.

The native factory observes initialized source fields only. Unwritten bytes,
the guest's 100-byte over-copy, private addresses and hardware state are checked
separately by the guest proof and are not asserted by this native fixture.
"""
import hashlib, json, subprocess
from tools.tests import game_segment_child_constructor_151c8fcc_boundary as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

def body():
    text=(target_packet.ROOT/target_packet.MANIFEST["source"]).read_text() if target_packet.installed() else (g.O/"selected-snapshot-source.c").read_text()
    a=text.index("/* Construct a segment child");b=text.index("\n}",a)+2
    return text[a:b]

def fixture(declarations=None):
    """Use the archived declarations only when replaying the original packet."""
    if declarations is None:
        from tools.experiments import game_segment_child_constructor_151c8fcc_compile as r
        declarations = r.DECLARATIONS
    rows=[]
    for c in g.cases():
        a=g.args(c);m=g.fixture(c)
        coords=[g.get(m,p+4*i)for p in(a[1],a[2])for i in range(3)]
        rows.append("{ {%s}, {%s}, %d,%d,%d }"%(
            ",".join("0x%Xu"%v for v in c.values),
            ",".join("0x%Xu"%v for v in coords),c.success,c.alias,c.mutation))
    return '#include <ultra64.h>\n#include "structs.h"\n'+declarations+r'''
typedef char ABI[(sizeof(void*)==4&&sizeof(f32)==4&&sizeof(s32)==4&&sizeof(struct17)==12&&
 sizeof(SegmentDescriptor151C8FCC)==88&&sizeof(SegmentSource151C8FCC)==92)?1:-1];
typedef struct {u8 prefix[32];struct17 first;u8 gap[8];struct17 second;u8 tail[480];} NativeObject;
typedef char ObjectSize[sizeof(NativeObject)==544?1:-1];
struct NativeCase {u32 values[8], points[6], success,alias,mutation;};
static const struct NativeCase cases[]={ROWS};
static const struct NativeCase *current;
static NativeObject object;
static struct17 first,second;
static struct17 *point0,*point1;
static u8 expected[sizeof(object)];
static u32 calls,error;
f32 D_800AAC70=30.1f,D_800AAC74=0.3f,D_800AAC78=0.000001f;
static void rawcopy(void *dst,const void *src,u32 n){u8*d=dst;const u8*s=src;u32 i;for(i=0;i<n;i++)d[i]=s[i];}
static u32 word(const void *p){u32 v;rawcopy(&v,p,4);return v;}
static void wordstore(void *p,u32 v){rawcopy(p,&v,4);}
static int equal(const void*a,const void*b,u32 n){const u8*x=a,*y=b;u32 i;for(i=0;i<n;i++)if(x[i]!=y[i])return 0;return 1;}
u8 *func_151407D0(void *input,s32 size,u8 *d,u8 kind,u8 mode,u8 firstArg,u8 variant,s8 selector,u8 channel,s32 context){
 SegmentDescriptor151C8FCC *desc=(SegmentDescriptor151C8FCC*)d;
 SegmentSource151C8FCC *src=(SegmentSource151C8FCC*)input;
 u32 i,flags=0x424D2006u|((u8)current->values[5]?0x01000000u:0);
 if(calls++||size!=100||kind||mode||firstArg||variant||selector!=1||
  channel!=(u8)current->values[6]||(u32)context!=current->values[7])error=1;
 if(desc->model!=21||desc->mode!=3||desc->parameter!=0x3403||desc->lifetime!=300||
  desc->zero08||desc->zero0C||word(&desc->zero14)||word(&desc->zero18)||
  desc->flags!=flags||desc->channel0!=255||desc->channel1!=255||desc->zero46||
  desc->kind!=6||(u32)desc->leaf!=current->values[4])error=2;
 if(desc->color[0]!=(u8)current->values[1]||desc->color[1]!=(u8)current->values[2]||
  desc->color[2]!=(u8)current->values[3]||desc->color[3]!=255)error=3;
 for(i=0;i<3;i++){
  if(word((u8*)&desc->position+4*i)!=current->points[i]||
     word((u8*)&desc->endpoint+4*i)!=current->points[i+3]||
     word(&desc->scale[i])!=0x3F800000u)error=4;
 }
 if(word(&src->width0)!=0x41F0CCCDu||word(&src->width1)!=0x41F0CCCDu||
  word(&src->height0)!=0x42200000u||word(&src->height1)!=0x42200000u||
  word(&src->parameter0)||word(&src->parameter1)||word(&src->weight0)!=0x3F800000u||
  word(&src->weight1)!=0x3E99999Au||word(&src->parameter2)!=0x358637BDu||
  word(&src->unit)!=0x3F800000u||src->zero54||src->zero55||src->zero56||src->zero57||src->behavior)error=5;
 if(current->mutation)wordstore(point0,0xDEADBEEFu);
 return current->success?(u8*)&object:NULL;
}
void *memcpy(void *dst,const void *src,size_t n){
 if(calls++!=1||dst!=(u8*)&object+0x170||n!=4||word(src)!=current->values[0])error=6;
 rawcopy(dst,src,n);return(void*)0xBAD00BADu;
}
''' .replace("ROWS",",\n".join(rows))

RUN=r'''
int run(void){
 u32 index,i;u8 *result;u8 *bytes=(u8*)&object;
 for(index=0;index<sizeof(cases)/sizeof(cases[0]);index++){
  current=&cases[index];calls=error=0;
  for(i=0;i<sizeof(object);i++)bytes[i]=(u8)(i*19+41);
  point0=current->alias==2?&object.first:&first;
  point1=current->alias==1?point0:current->alias==3?&object.second:&second;
  rawcopy(point0,current->points,12);rawcopy(point1,current->points+3,12);
  rawcopy(expected,&object,sizeof(object));
  if(current->mutation&&current->alias==2)wordstore(expected+32,0xDEADBEEFu);
  if(current->success)wordstore(expected+0x170,current->values[0]);
  result=func_151C8FCC((u8*)current->values[0],point0,point1,(u8)current->values[1],
   (u8)current->values[2],(u8)current->values[3],(s32)current->values[4],
   (u8)current->values[5],(u8)current->values[6],(s32)current->values[7]);
  if(error)return error;
  if(result!=(current->success?(u8*)&object:NULL)||calls!=(current->success?2u:1u))return 7;
  if(!equal(&object,expected,sizeof(object)))return 8;
  if(current->mutation&&word(point0)!=0xDEADBEEFu)return 9;
 }
 return 0;
}
'''

def main():
    target_packet.prepare()
    selected=body();header=fixture();results=[]
    variants=[
        ("selected-O0",selected,"-O0",True),
        ("selected-O2",selected,"-O2",True),
        ("selected-O3",selected,"-O3",True),
        ("wrong-width",selected.replace("source.width0 = D_800AAC70;","source.width0 = 0.0f;"),"-O2",False),
        ("wrong-flag",selected.replace("0x01000000","0x02000000"),"-O2",False),
        ("wrong-leaf",selected.replace("descriptor.leaf = leaf;","descriptor.leaf = 0;"),"-O2",False),
        ("missing-owner-copy",selected.replace("memcpy(result + 0x170, &ownerValue, 4);",";"),"-O2",False),
        ("wrong-context",selected.replace("1, channel, context);","1, channel, 0);"),"-O2",False),
    ]
    for name,text,opt,valid in variants:
        if not valid:assert text!=selected,name
        src=g.O/("replay-native-snapshot-"+name+".c");exe=src.with_suffix("")
        src.write_text(header+"\n"+text+"\n"+RUN+"\n"+START)
        command=native_command(opt)+["-fstrict-aliasing","-fno-inline","-fno-builtin",
            "-Wno-unused-variable","-o",str(exe),str(src)]
        p=subprocess.run(command,cwd=g.R,capture_output=True,text=True)
        (g.O/("replay-native-snapshot-"+name+".compile.log")).write_text(p.stdout+p.stderr)
        assert p.returncode==0 and not(p.stdout or p.stderr),(name,p.stderr)
        q=subprocess.run([str(exe)],cwd=g.R,capture_output=True)
        assert (q.returncode==0)==valid,(name,q.returncode,q.stderr)
        results.append(dict(name=name,optimization=opt,exit=q.returncode,valid=valid))
    q=dict(cases_per_profile=sum(1 for _ in g.cases()),profiles=3,
        executions=3*sum(1 for _ in g.cases()),SDK32_declared_objects=True,
        strict_aliasing_no_inline_and_UBSan_traps=True,
        actual_selected_body_sha256=hashlib.sha256(selected.encode()).hexdigest(),
        initialized_descriptor_and_source_fields_and_ten_arguments_qualified=True,
        full100_guest_byte_copy_not_claimed_by_native_fixture=True,
        unwritten_bytes_private_addresses_and_hardware_state_not_claimed=True,
        native_valid_alias_cases=True,effective_source_controls=5,results=results,
        source_installed=target_packet.installed(),matching_credit=0)
    (g.O/"replay-native-snapshot-screen.json").write_text(json.dumps(q,indent=2)+"\n")
    print(json.dumps(q),flush=True)
    return q
