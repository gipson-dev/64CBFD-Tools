"""SDK32 source, real allocator wrapper, separate typed caller, full transcripts."""
from tools.experiments.game_player_storage_setup_15005290_match import *
import tools.tests.game_player_storage_setup_15005290_match_guest as g
from dataclasses import fields,replace
import re,zlib
from tools.tests.test_game_projected_packet_draw import native_command

def span(text,name):
    match=re.search(r'^[A-Za-z_]\w*(?:\s*\*+\s*|\s+)'+name+r'\s*\([^;{}]*\)\s*\{',text,re.M)
    assert match,name
    opening=text.index('{',match.start());depth=0
    for token in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|[{}]',text[opening:]):
        if token[0]=='{':depth+=1
        if token[0]=='}':
            depth-=1
            if depth==0:return text[match.start():opening+token.end()]
    raise AssertionError('Unclosed function '+name)

def corpus():
    base=list(g.corpus())
    yield from base
    for i in range(1024-len(base)):
        c=base[i%len(base)]
        yield replace(c,count=g.U(i*0x80000001),aux=g.U(i*0x80010001),
            final_count=g.U(i*0x80000101),key=g.U(i*0x10208001),
            mode=g.U(i*0x80000001+0x12345678),seed=i+len(base))

def expected(c):
    crc=0;adler=1;events=0
    def observe(t,args,m):
        nonlocal crc,adler,events
        if t==g.RESOURCE:args=(0xF0000000,*args[1:])
        blob=struct.pack('>II',t,len(args))+b''.join(g.U(v).to_bytes(4,'big') for v in args)+g.canonical_snapshot(m)
        crc=zlib.crc32(blob,crc);adler=zlib.adler32(blob,adler);events+=1
    m,_,_=g.reference(g.fixture(c),c,observer=observe)
    blob=g.canonical_snapshot(m);crc=zlib.crc32(blob,crc);adler=zlib.adler32(blob,adler)
    return crc&0xFFFFFFFF,adler&0xFFFFFFFF,events

HARNESS=r'''
typedef struct {u8 before[32];struct108 records[4];u8 after[32];} ArenaBox;
typedef char ArenaExtent[(sizeof(ArenaBox)==9920&&sizeof(struct108)==0x9a0&&
 sizeof(s32)==4&&sizeof(u32)==4&&sizeof(void*)==4&&sizeof(u64)==8)?1:-1];
static ArenaBox arenas[2];
static const Fixture *cur;static u32 crc,adlerA,adlerB,events,ordinal,finalPhase,bad,completed;
struct108 *D_800DBFF0;
u8 D_800DBFF4[4];void *D_800BE2B0[4];
void *D_800DC020,*D_800DC2B0,*D_800DC2A0[2],*D_800DC010;
s32 D_80082FA0,D_800BE620,D_800894B0;s16 D_80089550;
CRC_TABLE
static void byte(u8 v){crc=(crc>>8)^crcTable[(crc^v)&255];adlerA+=v;
 if(adlerA>=65521)adlerA-=65521;adlerB+=adlerA;if(adlerB>=65521)adlerB-=65521;}
static void word(u32 v){byte((u8)(v>>24));byte((u8)(v>>16));byte((u8)(v>>8));byte((u8)v);}
static void blob(const void *p,u32 n){const u8 *b=p;u32 i;for(i=0;i<n;i++)byte(b[i]);}
static u32 pointer(const void *p){u32 q=(u32)p,b,i;for(i=0;i<2;i++){b=(u32)&arenas[i];
 if(q>=b&&q-b<sizeof(ArenaBox))return (i?0x60000u:0x30000u)-32u+(q-b);}return q;}
static void snapshot(void){u32 i;
 word(pointer(D_800DC020));word((u16)D_80089550);word((u32)D_80082FA0);
 word(pointer(D_800DBFF0));word(pointer(D_800DC2B0));
 for(i=0;i<2;i++)word(pointer(D_800DC2A0[i]));
 for(i=0;i<4;i++)word(pointer(D_800BE2B0[i]));
 for(i=0;i<4;i++)word(D_800DBFF4[i]);
 word((u32)D_800BE620);word((u32)D_800894B0);word(pointer(D_800DC010));
 blob(&arenas[0],sizeof(ArenaBox));blob(&arenas[1],sizeof(ArenaBox));
}
static void event(u32 t,u32 n,const u32 *a){u32 i;events++;word(t);word(n);for(i=0;i<n;i++)word(a[i]);snapshot();}
static void report(void){u32 v[4]={completed,bad,events,ordinal};
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(v),"d"(sizeof(v)):"memory");}
__attribute__((noreturn))static void stop(u32 v){report();
 __asm__ volatile("int $0x80"::"a"(1),"b"(v):"memory");__builtin_unreachable();}
static u32 bound(u32 index){static const u32 values[4]={1,3,2,0};
 return cur->values[BOUND_MODE]==0?cur->values[LIMIT]:cur->values[BOUND_MODE]==1?0:
 cur->values[BOUND_MODE]==2?3:values[index];}
void *func_1502B5C8(s32 *out,u32 depth,...){
 __builtin_va_list ap;s32 x,key,z;u32 a[5];
 __builtin_va_start(ap,depth);x=__builtin_va_arg(ap,s32);
 key=__builtin_va_arg(ap,s32);z=__builtin_va_arg(ap,s32);__builtin_va_end(ap);
 if(depth!=3||x!=12||z!=8){bad|=2;stop(42);}
 a[0]=0xf0000000u;a[1]=depth;a[2]=(u32)x;a[3]=(u32)key;a[4]=(u32)z;
 event(0x1502b5c8,5,a);*out=(s32)cur->values[RESOURCE_BYTES];
 if(cur->values[MUTATION]&32)D_80082FA0=(s32)(cur->values[COUNT]^0x80000000u);
 return (cur->values[MUTATION]&16)?(void*)0:(void*)0x5f000;
}
s32 func_10003C6C(s32 size,s32 region,s32 policy,s32 zero,s32 flag){
 u32 a[5]={(u32)size,(u32)region,(u32)policy,(u32)zero,(u32)flag},n=ordinal++;
 event(0x10003c6c,5,a);
 if(region!=1||zero||flag){bad|=4;stop(42);}
 if(finalPhase)return 0x55000;
 if(n==0){if(cur->values[MUTATION]&4)D_80082FA0=(s32)cur->values[LIMIT];
  return (s32)&arenas[0].records[0];}
 if(n<4){
  if(cur->values[MUTATION]&8){
   if(n==1)return (s32)&arenas[0].records[0];
   if(n==2)return 0;return (s32)((u8*)&arenas[1].records[0]+64);
  }return (s32)(0x50000+n*0x1000);
 }
 if(cur->values[MUTATION]&1)
  D_800DBFF0=&arenas[((n+cur->values[SEED])&1)?1:0].records[0];
 return (s32)(0x54000+(n-4)*0x100);
}
s32 allocate_memory(s32 size,s32 region,s32 policy,s32 flag){
 u32 a[4]={(u32)size,(u32)region,(u32)policy,(u32)flag};
 event(0x10003c40,4,a);return actualAllocatorWrapper15005290(size,region,policy,flag);
}
s32 func_150054C4(struct108 *record,u32 index,s16 key,s32 mode){
 u32 a[4]={pointer(record),index,(u32)(s32)key,(u32)mode},j;u8 *p=(u8*)record;
 if(index>=4||(record!=&arenas[0].records[index]&&record!=&arenas[1].records[index])){
  bad|=8;stop(42);}
 event(0x150054c4,4,a);
 for(j=0;j<0x9a0;j++)p[j]=(u8)(j*17+index*31+cur->values[SEED]*13+((u32)key&255)+((u32)mode&255));
 D_80082FA0=(s32)bound(index);
 if(cur->values[MUTATION]&2){
  D_800BE620=(s32)(cur->values[AUX]+(index+1)*0x80000001u);
  D_800DBFF0=&arenas[(index&1)?0:1].records[0];
 }return (s32)0x87654321u;
}
void func_1512ABF8(void){event(0x1512abf8,0,(const u32*)0);
 if(cur->values[MUTATION]&8)D_80082FA0=(s32)(cur->values[FINAL_COUNT]^0x80000000u);}
void func_1512D238(void){event(0x1512d238,0,(const u32*)0);
 D_80082FA0=(s32)cur->values[FINAL_COUNT];finalPhase=1;}
static s32 run(void){u32 k,i,j;u8*p;
 for(k=0;k<fixtureCount;k++){cur=fixtures+k;crc=0xffffffffu;adlerA=1;adlerB=0;
  events=ordinal=finalPhase=bad=0;
  for(i=0;i<2;i++){p=(u8*)&arenas[i];for(j=0;j<sizeof(ArenaBox);j++)
   p[j]=(u8)((j-32u)*29+cur->values[SEED]*11+90);}
  D_800DC020=(void*)0x11111111;D_80089550=(s16)0xa55a;
  D_80082FA0=(s32)cur->values[COUNT];D_800DBFF0=&arenas[0].records[0];
  D_800DC2B0=(void*)0x22222222;D_800DC2A0[0]=(void*)0x33333333;D_800DC2A0[1]=(void*)0x44444444;
  for(i=0;i<4;i++){D_800BE2B0[i]=(void*)(0x66660000+i);D_800DBFF4[i]=(u8)(0xa0+i);}
  D_800BE620=(s32)cur->values[AUX];D_800894B0=(s32)0xdeadbeef;D_800DC010=(void*)0x55555555;
  typedSetupCaller15005290((s32)cur->values[KEY],(s32)cur->values[MODE]);snapshot();
  if((crc^0xffffffffu)!=cur->expectedCRC||(adlerB<<16|adlerA)!=cur->expectedAdler||
     events!=cur->expectedEvents){bad|=1;stop(42);}
  completed++;
 }report();return 0;
}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 value=run();
 __asm__ volatile("int $0x80"::"a"(1),"b"(value):"memory");__builtin_unreachable();}
'''

def main():
    dest=O/'native-v26.json';assert not dest.exists()
    assert json.loads((O/'final-source-v23.json').read_bytes())['passed']
    source=(O/'selected-source-v23.c').read_text()
    body=span(source,FN)
    names=[f.name for f in fields(g.Case)]
    declarations=source[source.index('/* Original setup storage:'):source.index('/* Load the player resource')]
    header='#include <ultra64.h>\n#include "structs.h"\n'+declarations+'\n'+\
        'void func_15005290(s32,volatile s32) __attribute__((noipa));\n'+\
        'void typedSetupCaller15005290(s32,s32) __attribute__((noipa));\n'+\
        's32 actualAllocatorWrapper15005290(s32,s32,s32,s32);\n'+\
        's32 func_10003C6C(s32,s32,s32,s32,s32);\n'+\
        'typedef struct {u32 values['+str(len(names))+'];u32 expectedCRC,expectedAdler,expectedEvents;} Fixture;\n'+\
        'extern const Fixture fixtures[];extern const u32 fixtureCount;\n'
    header+=''.join('#define '+n.upper()+' '+str(i)+'\n' for i,n in enumerate(names))
    (O/'native-shared-v17.h').write_text(header)
    include='#include "native-shared-v17.h"\n'
    root=O/'native-root-v17.c';root.write_text(include+body+'\n')
    caller=O/'native-caller-v17.c';caller.write_text(include+
        'void typedSetupCaller15005290(s32 key,s32 mode){func_15005290(key,mode);}\n')
    actual=span((B/'conker/src/init_3C40.c').read_text(),'allocate_memory')
    wrapper=O/'native-allocator-wrapper-v17.c'
    wrapper.write_text(include+actual.replace('s32 allocate_memory(','s32 actualAllocatorWrapper15005290(',1)+'\n')
    rows=[];cases=list(corpus())
    for i,c in enumerate(cases,1):
        crc,adler,n=expected(c)
        rows.append('{{'+','.join('0x%08xu'%g.U(getattr(c,name)) for name in names)+'},0x%08xu,0x%08xu,%du}'%(crc,adler,n))
        if i%256==0:print(json.dumps(dict(prepared_native_cases=i)),flush=True)
    fixtures=O/'native-fixtures-v17.c'
    fixtures.write_text(include+'const Fixture fixtures[]={\n'+',\n'.join(rows)+'\n};\nconst u32 fixtureCount='+str(len(cases))+';\n')
    table=[]
    for i in range(256):
        value=i
        for _ in range(8):value=(value>>1)^(0xEDB88320 if value&1 else 0)
        table.append(value)
    harness=O/'native-harness-v17.c'
    harness.write_text(include+HARNESS.replace('CRC_TABLE','static const u32 crcTable[256]={'+','.join('0x%08xu'%v for v in table)+'};'))
    records=[]
    def run(opt,label,path,negative=False):
        binary=O/(label+'.elf')
        cmd=native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',
            str(path),str(caller),str(wrapper),str(fixtures),str(harness),'-o',str(binary)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True)
        (O/(label+'-compile.log')).write_text(q.stdout+q.stderr)
        assert q.returncode==0,(q.stdout[-3000:],q.stderr[-3000:])
        q=subprocess.run([str(binary)],cwd=R,capture_output=True,timeout=30)
        if negative and 'cached-loop-bound' in label and q.returncode==-4:
            assert not q.stdout and not q.stderr
            check=subprocess.run(['gdb','-q','-nx','-batch','-ex','run','-ex','info registers eip','-ex','x/i $pc','--args',str(binary)],cwd=R,capture_output=True,text=True,timeout=30)
            log=check.stdout+check.stderr;(O/(label+'-gdb.log')).write_text(log)
            assert 'SIGILL' in log and 'ud2' in log and 'func_15005290' in log
            record=dict(label=label,optimization=opt,negative=True,exit=-4,diagnostic=None,owned_UBSan_ud2_verified=True,command=cmd)
            records.append(record);print(json.dumps({k:v for k,v in record.items() if k!='command'}),flush=True);return
        assert len(q.stdout)==16,(label,q.returncode,q.stderr)
        state=struct.unpack('<4I',q.stdout)
        assert q.returncode==(42 if negative else 0) and (state[0]<len(cases) and state[1] if negative else state[0]==len(cases) and state[1]==0),(label,q.returncode,state)
        record=dict(label=label,optimization=opt,negative=negative,exit=q.returncode,diagnostic=list(state),command=cmd)
        records.append(record)
        print(json.dumps({k:v for k,v in record.items() if k!='command'}),flush=True)
    for opt in ('-O0','-O2','-O3'):run(opt,'native-v26-'+opt[1:],root)
    capture='        record = (struct108 *)((u8 *)D_800DBFF0 + byteOffset);\n'
    late=body.replace(capture,'').replace('        func_150054C4(record,',capture+'        func_150054C4(record,')
    negatives={
        'resource-count-divisor':body.replace('/ 24U','/ 12U'),
        'record-allocation-stride':body.replace('count * 0x9A0U','count * 0x9B0U'),
        'pointer-pair-slot':body.replace('D_800DC2A0[1]','D_800DC2A0[0]'),
        'lost-key-sign-bit':body.replace('(s16)resourceKey','(s16)(resourceKey & 0x7FFF)'),
        'lost-setup-mode':body.replace('(s16)resourceKey, setupMode','(s16)resourceKey, 0'),
        'late-record-address-capture':late,
        'stale-final-allocation-count':body.replace('(u32)D_80082FA0 * 0x9A0U','(count - 1U) * 0x9A0U'),
        'wrong-player-flag':body.replace('D_800DBFF4[index] = 0','D_800DBFF4[index] = 1'),
        'cached-loop-bound':body.replace('(u32)D_80082FA0 >= index','(count - 1U) >= index'),
        'per-record-allocation-size':body.replace('(u32)D_800BE620 << 1','(u32)D_800BE620 << 2'),
    }
    for name,text in negatives.items():
        assert text!=body,name
        path=O/('native-v26-negative-'+name+'.c')
        path.write_text(include+text+'\n')
        run('-O2','native-v26-negative-'+name,path,True)
    q=dict(passed=True,cases_per_profile=len(cases),profiles=['-O0','-O2','-O3'],
        executions=3*len(cases),effective_compiled_controls=len(negatives),
        full_public_call_transcripts_and_complete_record_arenas_checked_by_CRC32_and_Adler32=True,
        separate_typed_two_argument_caller_actually_invoked=True,
        actual_existing_allocator_wrapper_C_separately_compiled=True,
        SDK32_pointer_long_struct108_extents_asserted=True,
        proper_s32_variadic_component_types_executed=True,
        strict_aliasing_trapping_UBSan_and_LTO_typecheck=True,
        native_frame_identity_not_claimed=True,opaque_provider_models_are_explicit=True,
        records=records,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps({k:v for k,v in q.items() if k!='records'}),flush=True)

if __name__=='__main__':main()
