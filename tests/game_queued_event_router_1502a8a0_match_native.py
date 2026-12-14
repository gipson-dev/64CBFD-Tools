"""SDK32 cross-TU router/caller, real lookup C and sparse full-memory vectors."""
from tools.tests.game_queued_event_router_1502a8a0_match_model import *
from tools.tests import game_queued_event_router_1502a8a0_match_connected as actual
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START

HEADER=r'''#include <ultra64.h>
typedef struct{u16 kind;u8 reference;u8 retained03[5];} SequenceDispatchDescriptor50D80;
typedef struct{s32 unk0,unk4;u8 unk8,pad9;u16 unkA;} Struct15024130;
typedef char layout[(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(u32)==4&&sizeof(SequenceDispatchDescriptor50D80)==8&&__builtin_offsetof(SequenceDispatchDescriptor50D80,reference)==2&&sizeof(Struct15024130)==12&&__builtin_offsetof(Struct15024130,unkA)==10)?1:-1];
extern u8 D_800C35E8[],D_800C3C88,D_800CC2D0[];
extern u8*D_800C35F0[];extern u8*D_800C3958[];
extern s32 D_800DBEF0;extern u8*D_800DBEF4;extern Struct15024130*D_800C3D50;
u8*func_15083E90(u8);u8*func_151149AC(u8);u8*actual_primary(u8);u8*actual_secondary(u8);
s32 func_1502460C(s32,s32,s32,s32,s32,u8*,u8*,u8*,s32);
s32 func_150265CC(s32,s32,s32,s32,s32,u8*,u8*,u8*,s32);
s32 func_15029BB8(s32,s32,s32,s32,s32,u8*,u8*,u8*,s32,s32);
void qualified_router_1502A8A0(s32,s32,s32,s32,s32);
void func_1502A8A0(s32,s32,s32,s32,s32);
void native_caller_15024130(s32,s32);
extern const u8 native_vectors[],native_vectors_end[];
extern const u8*currentRow;extern const u8*expectedCalls;
extern u32 stepIndex,activeGroup,activeChannel;
static inline u32 word(const u8*p){return(u32)p[0]|(u32)p[1]<<8|(u32)p[2]<<16|(u32)p[3]<<24;}
__attribute__((noreturn)) void fail(void);
'''
PROVIDERS=r'''#include "native-v13c.h"
static const u8*record(u32 target,u32 n,const u32*a){u32 i;const u8*s;
 if(stepIndex>=word(currentRow+40))fail();s=expectedCalls+72*stepIndex++;
 if(word(s)!=target||word(s+4)!=n)fail();for(i=0;i<n;i++)if(word(s+8+4*i)!=a[i])fail();
 if(target!=0x1502A8A0){SequenceDispatchDescriptor50D80*d=&((SequenceDispatchDescriptor50D80*)D_800C35F0[activeGroup])[activeChannel];
 u32 values[5]={D_800C35E8[activeGroup],D_800C3C88,(u32)D_800C3958[activeGroup],d->kind,d->reference};
 for(i=0;i<5;i++)if(values[i]!=word(s+48+4*i))fail();}return s;}
static void effect(u32 target,const u32*a){u32 mutation=word(currentRow+12);SequenceDispatchDescriptor50D80*d;
 *(u32*)0x80080000^=target+stepIndex;
 if(((target==0x15083E90||target==0x151149AC)&&(mutation&1))||(target==0x1502460C&&(mutation&2))){
 D_800C35E8[activeGroup]^=0x5A;D_800C3C88=D_800C3C88==2?0:2;D_800C3958[activeGroup]=(u8*)(0x80050000+0x10000*activeGroup);
 d=&((SequenceDispatchDescriptor50D80*)D_800C35F0[activeGroup])[activeChannel];d->kind=0;d->reference=255;}
 if((target==0x1502460C||target==0x150265CC||target==0x15029BB8)&&(mutation&4))*(u32*)a[7]^=target+stepIndex;
 if(target==0x1502460C&&(mutation&8))D_800C3D50=(Struct15024130*)((u32)D_800C3D50==0x80090000?0x80091000:0x80090000);
}
u8*func_15083E90(u8 v){u32 a[1]={v};const u8*s=record(0x15083E90,1,a);u8*answer;
 if(word(currentRow+4)){answer=actual_primary(v);if((u32)answer!=word(s+68))fail();return answer;}effect(0x15083E90,a);return(u8*)word(s+68);}
u8*func_151149AC(u8 v){u32 a[1]={v};const u8*s=record(0x151149AC,1,a);u8*answer;
 if(word(currentRow+4)){answer=actual_secondary(v);if((u32)answer!=word(s+68))fail();return answer;}effect(0x151149AC,a);return(u8*)word(s+68);}
#define PARAMS s32 v,s32 ch,s32 p,s32 priority,s32 g,u8*primary,u8*secondary,u8*packet,s32 flags
#define ARGS (u32)v,(u32)ch,(u32)p,(u32)priority,(u32)g,(u32)primary,(u32)secondary,(u32)packet,(u32)flags
s32 func_1502460C(PARAMS){u32 a[9]={ARGS};const u8*s=record(0x1502460C,9,a);effect(0x1502460C,a);return(s32)word(s+68);}
s32 func_150265CC(PARAMS){u32 a[9]={ARGS};const u8*s=record(0x150265CC,9,a);effect(0x150265CC,a);return(s32)word(s+68);}
s32 func_15029BB8(PARAMS,s32 mode){u32 a[10]={ARGS,(u32)mode};const u8*s=record(0x15029BB8,10,a);effect(0x15029BB8,a);return(s32)word(s+68);}
void func_1502A8A0(s32 v,s32 ch,s32 p,s32 priority,s32 g){u32 a[5]={(u32)v,(u32)ch,(u32)p,(u32)priority,(u32)g};
 activeGroup=(u32)g;activeChannel=(u32)ch;(void)record(0x1502A8A0,5,a);qualified_router_1502A8A0(v,ch,p,priority,g);}
'''
DRIVER=r'''#include "native-v13c.h"
const u8*currentRow;const u8*expectedCalls;u32 stepIndex,activeGroup,activeChannel;
__attribute__((noreturn)) void fail(void){__asm__ volatile("int $0x80"::"a"(1),"b"(1));__builtin_unreachable();}
extern u32 map_guest(void);
__asm__(".text\n.globl map_guest\nmap_guest:\npush %ebx\npush %esi\npush %edi\npush %ebp\n"
 "mov $192,%eax\nmov $0x80000000,%ebx\nmov $0x2000000,%ecx\nmov $3,%edx\nmov $0x32,%esi\nmov $-1,%edi\nxor %ebp,%ebp\nint $0x80\npop %ebp\npop %edi\npop %esi\npop %ebx\nret\n");
typedef void(*Root)(s32,s32,s32,s32,s32);typedef void(*Parent)(s32,s32);
static Root volatile rootCall=qualified_router_1502A8A0;static Parent volatile parentCall=native_caller_15024130;
static const u8*prepare(const u8*b){u32 i,j,n=word(currentRow+44);for(i=0;i<n;i++){
 u32 address=word(b),size=word(b+4),init=word(b+8),delta=word(b+12);u8*p=(u8*)address,*q=(u8*)(address+0x1000000);b+=16;
 for(j=0;j<size;j++)p[j]=q[j]=0xA5;
 for(j=0;j<init;j++,b+=8){u32 off=word(b);if(off>=size)fail();p[off]=q[off]=(u8)word(b+4);}
 for(j=0;j<delta;j++,b+=8){u32 off=word(b);if(off>=size)fail();q[off]=(u8)word(b+4);}}return b;}
static void compare(const u8*b){u32 i,j,n=word(currentRow+44);for(i=0;i<n;i++){
 u32 address=word(b),size=word(b+4),init=word(b+8),delta=word(b+12);u8*p=(u8*)address,*q=(u8*)(address+0x1000000);
 for(j=0;j<size;j++)if(p[j]!=q[j])fail();b+=16+8*(init+delta);}}
static int run(void){u32 index,route,n=word(native_vectors+4),a[5],j;const u8*row=native_vectors+8;
 if(word(native_vectors)!=0x3937334E||map_guest()!=0x80000000)return 90;
 for(index=0;index<n;index++){
 currentRow=row;for(j=0;j<5;j++)a[j]=word(row+20+4*j);
 for(route=0;route<2;route++){
 const u8*blocks;stepIndex=0;activeChannel=a[1];activeGroup=a[4];expectedCalls=row+48;blocks=expectedCalls+72*word(row+40);
 if(prepare(blocks)!=row+word(row))return 91;
 if(word(row+8)){if(route)parentCall((s32)word(row+16),(s32)a[4]);else native_caller_15024130((s32)word(row+16),(s32)a[4]);}
 else{if(route)rootCall((s32)a[0],(s32)a[1],(s32)a[2],(s32)a[3],(s32)a[4]);else qualified_router_1502A8A0((s32)a[0],(s32)a[1],(s32)a[2],(s32)a[3],(s32)a[4]);}
 if(stepIndex!=word(row+40))return 92;compare(blocks);
 }row+=word(row);
 }return row!=native_vectors_end;}
'''

def rows():
    choices=((0,0,0),(1,0,0),(0,1,0),(0,0,1),(-1,0,0),(0,-1,0))
    for kind,mode,flags,found,answers,mutation in itertools.product((0,2,3,0x102,0x103,65535),(0,2),(0,255),(0,1),choices,(0,1,2,7)):
        yield Case(kind=kind,mode=mode,flags=flags,found=found,outcomes=answers,mutation=mutation,group=flags&1),None,None,None
    for byte in range(256):
        for kind in(2,3):yield Case(kind=kind,reference=byte,channel=byte,flags=byte,group=byte&1,found=int(byte!=0),mutation=7),None,None,None
    for value,param,priority in itertools.product((0,1,0x7FFFFFFF,0x80000000,0xFFFFFFFF),(0,0xFFFF,0x1234FFFF),(-1,0,0x7FFFFFFF)):
        yield Case(kind=3,value=value,parameter=param,priority=priority,mutation=3),None,None,None
    for index,identity,mode in itertools.product((-1,0,1,2,3,4,24,25),(0,1,128,255),(0,2)):
        yield Case(kind=2,reference=identity,mode=mode,group=identity&1,mutation=6),index,7,None
    for index,count,identity,mode in itertools.product((-1,0,1,6),(-1,0,1,7),(0,7,255),(0,2)):
        yield Case(kind=3,reference=identity,mode=mode,group=identity&1,mutation=4),index,count,None
    for count,kind,mode,mutation in itertools.product((-1,0,1,2,3),(0,2,3),(0,2),(0,4,2,10)):
        yield Case(kind=kind,mode=mode,group=(kind+count)&1,parameter=0x1234FFFF,mutation=mutation),1,7,count

def little(initial,final,c,calls,connected,parent):
    cells={(DESCRIPTORS+4*g,4)for g in range(2)}|{(RECORDS+4*g,4)for g in range(2)}|{(MARK,4)}
    active=[c]
    for t,a in calls:
        if t==ENTRY:active.append(replace(c,value=a[0],channel=a[1],parameter=a[2],priority=a[3],group=a[4]))
        if t in(FIRST,MIDDLE,FINAL):cells.add((a[7],4))
    cells|={(descriptor(x),2)for x in active}
    if connected:
        cells|={(actual.DIRECT_ACTORS+0x32C*i,4)for i in range(26)}|{(actual.LOOKUP_COUNT,4),(actual.LOOKUP_BASE,4)}
    if parent:
        cells.add((actual.QUEUE,4))
        for base in(actual.QMAIN,actual.QALT):
            for i in range(3):cells|={(base+12*i,4),(base+12*i+4,4),(base+12*i+10,2)}
    result=[]
    for source in(initial,final):
        m=public(source)
        for at,n in cells:
            assert all(at+j in m for j in range(n)),(hex(at),n)
            data=bytes(source[at+j]for j in range(n))[::-1]
            for j,b in enumerate(data):m[at+j]=b
        result.append(m)
    return result
def blocks(initial,final):
    keys=sorted(initial);assert keys==sorted(final);ranges=[];start=prev=keys[0]
    for a in keys[1:]:
        if a!=prev+1:ranges.append((start,prev+1));start=a
        prev=a
    ranges.append((start,prev+1));data=bytearray()
    for start,end in ranges:
        init=[(p-start,initial[p])for p in range(start,end)if initial[p]!=0xA5];delta=[(p-start,final[p])for p in range(start,end)if final[p]!=initial[p]]
        data+=struct.pack('<4I',start,end-start,len(init),len(delta))
        for patch in init+delta:data+=struct.pack('<2I',*patch)
    return bytes(data),len(ranges)
def vectors():
    vector=bytearray(b'N379'+bytes(4));count=0;calls_total=0;opaque=0;connected=0;parents=0;truth=programs()[1]
    for c,index,lookup_count,parent_count in rows():
        connected_mode=index is not None;parent_mode=parent_count is not None
        if connected_mode:
            m=actual.verify(truth,c,index,lookup_count,parent_count);initial=actual.memory(c,index,lookup_count,parent_mode);connected+=not parent_mode;parents+=parent_mode
        else:m=check(truth,c);initial=m.initial;opaque+=1
        init,final=little(initial,m.memory,c,m.calls,connected_mode,parent_mode);memory,nblocks=blocks(init,final);call_data=bytearray();current=c
        for(t,a),snap in zip(m.calls,m.snapshots):
            if t==ENTRY:answer=0;current=replace(c,value=a[0],channel=a[1],parameter=a[2],priority=a[3],group=a[4])
            elif t in(PRIMARY,SECONDARY)and connected_mode:answer=actual.lookup(initial,t,a[0])
            else:answer=result(current,t)
            call_data+=struct.pack('<18I',t,len(a),*(list(a)+[0]*(10-len(a))),*(snap or(0,0,0,0,0)),u32(answer))
        header=struct.pack('<12I',48+len(call_data)+len(memory),int(connected_mode),int(parent_mode),c.mutation,u32(parent_count or 0),*args(c),len(m.calls),nblocks)
        vector+=header+call_data+memory;count+=1;calls_total+=len(m.calls)
    struct.pack_into('<I',vector,4,count);p=O/'native-vectors-v13c.bin';assert not p.exists();p.write_bytes(vector)
    return dict(vectors=count,opaque_root=opaque,actual_lookup_root=connected,actual_parent=parents,provider_observations_per_route=calls_total,bytes=len(vector),SHA256=sha(p))

def reused_private_vectors():
    assert O.name=='game-next-function-1502a8a0-n379-private'
    prior=O/'native-vectors-v13.bin';assert sha(prior)=='24bd9951073e72f2825b870407f5c484fd6d7c2fec41ddaace9a0eb871e04479'
    target=O/'native-vectors-v13c.bin';assert not target.exists();blob=prior.read_bytes();target.write_bytes(blob)
    specs=list(rows());count=len(specs);assert struct.unpack_from('<I',blob,4)[0]==count
    off=8;observations=0
    for unused in specs:
        size=struct.unpack_from('<I',blob,off)[0];observations+=struct.unpack_from('<I',blob,off+40)[0];off+=size
    assert off==len(blob)
    return dict(vectors=count,opaque_root=sum(i is None for c,i,k,p in specs),actual_lookup_root=sum(i is not None and p is None for c,i,k,p in specs),actual_parent=sum(p is not None for c,i,k,p in specs),provider_observations_per_route=observations,bytes=len(blob),SHA256=sha(target))

def executable_entry(path):
    data=path.read_bytes();h=struct.unpack_from('<16sHHIIIIIHHHHHH',data);assert h[0][:6]==b'\x7fELF\x01\x01'
    matches=[]
    for i in range(h[10]):
        ph=struct.unpack_from('<8I',data,h[5]+i*h[9])
        if ph[0]==1 and ph[2]<=h[4]<ph[2]+ph[5]:matches.append(bool(ph[6]&1))
    assert len(matches)==1;return matches[0]

def main():
    dest=O/'native-v13c.json';assert not dest.exists();
    if '--reuse-private-v13-vectors'in sys.argv:
        assert executable_entry(O/'native-v13b-O0.exe')and not executable_entry(O/'native-v13b-O2-LTO.exe')
    counts=reused_private_vectors()if '--reuse-private-v13-vectors'in sys.argv else vectors();whole=(O/'selected-v8.c').read_text();a,b=function_span(whole,FN);body=whole[a:b].replace('void '+FN+'(','void qualified_router_1502A8A0(')
    a,b=function_span(whole,'func_15024130');caller=whole[a:b].replace('void func_15024130(','void native_caller_15024130(')
    real=[]
    for name,source,rename in(('func_15083E90','src/game/generated_AEB40.c','actual_primary'),('func_151149AC','src/game/generated_13D350.c','actual_secondary')):
        text=(B/('conker/'+source)).read_text();view=text.replace('u8 *'+name+'(','void *'+name+'(',1);a,b=function_span(view,name);fragment=view[a:b].replace('void *'+name+'(','u8 *'+name+'(',1);assert text.count(fragment)==1;real.append(fragment.replace(name+'(',rename+'(',1))
    asm='.pushsection .rodata\n.balign 4\n.globl native_vectors\nnative_vectors:\n.incbin '+json.dumps(str(O/'native-vectors-v13c.bin'))+'\n.globl native_vectors_end\nnative_vectors_end:\n.popsection\n'
    driver=DRIVER+'\n'+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)')
    for n,code in{'native-v13c.h':HEADER,'native-driver-v13c.c':driver,'native-vectors-v13c.c':'#include "native-v13c.h"\n__asm__('+json.dumps(asm)+');\n'}.items():p=O/n;assert not p.exists();p.write_text(code)
    first_call='func_150265CC(value, channel, parameter, priority, group,\n                         primary, secondary, record, flags)'
    controls={
      'late-flags':(body.replace('s32 flags = D_800C35E8[group];','s32 flags;').replace('    /* State two skips','    flags = D_800C35E8[group];\n    /* State two skips'),real),
      'skip-middle':(body.replace(first_call,'0'),real),
      'byte-kind':(body.replace('descriptor->kind','(u8)descriptor->kind'),real),
      'primary-record-offset':(body.replace('primary + 0x14','primary + 0x10'),real),
      'record-stride':(body.replace('channel * 0x44','channel * 0x40'),real),
      'special-mode':(body.replace('record, flags, 1)','record, flags, 0)'),real),
      'narrow-parameter':(body.replace('    descriptor =','    parameter = (u16)parameter;\n    descriptor ='),real),
      'ignore-primary-null':(body.replace('        if (primary == NULL) {\n            return;\n        }\n','',1),real),
      'ignore-actor-active':(body,[real[0].replace('(*(s32 *)actor != 0) && ',''),real[1]]),
      'unsigned-secondary-count':(body,[real[0],real[1].replace('if (D_800DBEF0 > 0)','if ((u32)D_800DBEF0 > 0)')])}
    profiles={};effective=[];anchors={'D_800C35E8':FLAGS,'D_800C35F0':DESCRIPTORS,'D_800C3958':RECORDS,'D_800C3C88':MODE,'D_800CC2D0':actual.DIRECT_ACTORS,'D_800DBEF0':actual.LOOKUP_COUNT,'D_800DBEF4':actual.LOOKUP_BASE,'D_800C3D50':actual.QUEUE}
    jobs=[('O0',body,real,'-O0',False),('O2-LTO',body,real,'-O2',True),('O3-LTO',body,real,'-O3',True)]+[(n,code,helpers,'-O2',True)for n,(code,helpers)in controls.items()]
    for name,code,helpers,opt,lto in jobs:
        root=O/('native-root-v13c-'+name+'.c');providers=O/('native-providers-v13c-'+name+'.c');exe=O/('native-v13c-'+name+'.exe');assert not root.exists();root.write_text('#include "native-v13c.h"\n'+caller+'\n'+code+'\n');providers.write_text(PROVIDERS+'\n'+'\n'.join(helpers)+'\n')
        command=native_command(opt)+['-fstrict-aliasing','-Werror=lto-type-mismatch']+(['-flto']if lto else[])+[str(root),str(providers),str(O/'native-driver-v13c.c'),str(O/'native-vectors-v13c.c')]+['-Wl,--defsym,%s=0x%X'%(n,v)for n,v in anchors.items()]+['-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);log=O/('native-compile-v13c-'+name+'.log');log.write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(name,q.stdout+q.stderr)
        assert executable_entry(exe),(name,'Non-executable entry is a fixture failure, not a source control')
        q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=45);assert not(q.stdout or q.stderr)
        if name in controls:assert(code,helpers)!=(body,real)and q.returncode!=0,('Ineffective control',name);effective.append(name)
        else:assert q.returncode==0,(name,q.returncode);profiles[name]=dict(vectors=counts['vectors'],entry_calls=2*counts['vectors'],separate_TUs=4)
        print(json.dumps(dict(profile_or_control=name,exit=q.returncode)),flush=True)
    row=dict(passed=True,**counts,total_native_entry_calls=6*counts['vectors'],profiles=profiles,effective_source_controls=effective,original_guest_checked_vectors=True,private_vector_bytes_reused_under_exact_hash=('--reuse-private-v13-vectors'in sys.argv),both_actual_lookup_C_bodies_and_actual_caller_C=True,transparent_fixture_only_root_name_for_caller_boundary_observation=True,complete_public_memory_and_canaries_verified=True,private_expected_mirror_not_exposed_to_the_router=True,SDK32_strict_aliases_UBSan_fatal_LTO_types=True,embedded_vectors_section_restored_and_every_entry_executable=True,prior_nonexecuting_LTO_entry_rejected_as_fixture_failure=True,three_event_handler_contracts_typed_and_stubs_not_executed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
