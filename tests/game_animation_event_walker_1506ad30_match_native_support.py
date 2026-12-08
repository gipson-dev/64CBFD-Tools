"""SDK32 strict-aliasing execution; explicit canonical endian/pointer schema."""
from tools.tests.game_animation_event_walker_1506ad30_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import zlib,resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
HARNESS=r'''
typedef struct {u32 p,n,kind;} Chunk;
TABLES
static u32 cur[10],completed,ordinal,crc,aa,bb;
static u8 publicBytes[PUBLIC_SIZE];
static void callback(void);
static void write_all(const void *ptr,u32 n){const u8*p=ptr;u32 got;while(n){
 __asm__ volatile("int $0x80":"=a"(got):"0"(4),"b"(1),"c"(p),"d"(n):"memory");
 if(!got||got>n)__builtin_trap();p+=got;n-=got;}}
static void read_all(void *ptr,u32 n){u8*p=ptr;u32 got;while(n){
 __asm__ volatile("int $0x80":"=a"(got):"0"(3),"b"(0),"c"(p),"d"(n):"memory");
 if(!got||got>n)__builtin_trap();p+=got;n-=got;}}
__attribute__((noreturn))static void stop(u32 code){u32 report[8]={completed,code,ordinal,cur[0],crc^0xFFFFFFFFUL,(bb<<16)|aa,cur[7],cur[8]};
 write_all(report,sizeof(report));__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
static u32 load(u32 p,u32 n){u32 v=0,i;for(i=0;i<n;i++)v|=(u32)((u8*)p)[i]<<(8*i);return v;}
static void store(u32 p,u32 v,u32 n){u32 i;for(i=0;i<n;i++)((u8*)p)[i]=(u8)(v>>(8*i));}
static void hash_byte(u8 v){crc=(crc>>8)^crcTable[(crc^v)&255];aa+=v;if(aa>=65521)aa-=65521;bb+=aa;if(bb>=65521)bb-=65521;}
static void hash_word(u32 v){hash_byte(v>>24);hash_byte(v>>16);hash_byte(v>>8);hash_byte(v);}
static void snapshot(void){u32 i,j,k=0,v,index;const Chunk*c;
 for(i=0;i<sizeof(chunks)/sizeof(chunks[0]);i++){c=&chunks[i];
  if(c->kind){v=load(c->p,c->n);
   if(c->kind==2){index=(c->p-TABLE_BASE)/4;
    if(index<165&&originalTable[index]){if(v!=(u32)&callback)stop(81);v=originalTable[index];}
    else if(v!=originalTable[index])stop(82);}
   for(j=0;j<c->n;j++)publicBytes[k++]=(u8)(v>>(8*(c->n-1-j)));}
  else for(j=0;j<c->n;j++)publicBytes[k++]=((u8*)c->p)[j];}
 if(k!=PUBLIC_SIZE)__builtin_trap();for(i=0;i<k;i++)hash_byte(publicBytes[i]);}
static void callback(void){u32 state,base,index,mut=cur[4],j,command,target;
 base=load(ACTOR_BASE+0x1C4,4);index=load(ACTOR_BASE+0x138,1);command=load(base+12*index+7,1);
 target=originalTable[command];if(!target)stop(83);ordinal++;hash_word(target);snapshot();
 state=load(ACTOR_BASE+0x2D0,4);
 if(mut&2)store(ACTOR_BASE+0x2D0,state==STATE_A?STATE_B:STATE_A,4);
 if(mut&4){store(ACTOR_BASE+0x1C4,base==EVENT_A?EVENT_B:EVENT_A,4);store(ACTOR_BASE+0x138,1,1);}
 if(mut&8)store(state+0x28,load(state+0x28,4)^0x80000001UL,4);
 if(mut&16)for(j=0;j<3;j++)store(payloadGlobals[j],patterns[(cur[0]+ordinal+j)%PATTERN_COUNT],4);
 if(mut&32){store(GATE_A,load(GATE_A,1)^1,1);store(GATE_B,load(GATE_B,1)^1,1);}
 if(mut&64){base=load(ACTOR_BASE+0x1C4,4);index=(load(ACTOR_BASE+0x138,1)+1)&255;
  store(base+12*index,0x40000000UL,4);store(base+12*index+8,patterns[(cur[0]+ordinal+5)%PATTERN_COUNT],4);}
 if((mut&1)||ordinal>=3)store(ACTIVE_BASE,0,4);
}
extern u32 invokeAnimation(u32,u32);
__attribute__((force_align_arg_pointer))void _start(void){u32 i,j,p,n,args[6],answer,v;const Chunk*c;
 for(i=0;i<sizeof(pages)/sizeof(pages[0]);i++){p=pages[i][0];n=pages[i][1];args[0]=p;args[1]=n;args[2]=3;args[3]=0x32;args[4]=0xFFFFFFFFUL;args[5]=0;
  __asm__ volatile("int $0x80":"=a"(answer):"0"(90),"b"(args):"memory");if(answer!=p)stop(80);}
 for(completed=0;completed<CASE_COUNT;completed++){
  read_all(cur,sizeof(cur));for(i=0;i<sizeof(ranges)/sizeof(ranges[0]);i++)read_all((void*)ranges[i][0],ranges[i][1]);
  for(i=0;i<sizeof(chunks)/sizeof(chunks[0]);i++){c=&chunks[i];if(c->kind){v=0;for(j=0;j<c->n;j++)v=(v<<8)|((u8*)c->p)[j];store(c->p,v,c->n);}}
  for(i=0;i<165;i++)if(originalTable[i])store(TABLE_BASE+4*i,(u32)&callback,4);
  crc=0xFFFFFFFFUL;aa=1;bb=0;ordinal=0;
  answer=invokeAnimation(cur[1],cur[5]==9?0x7FC11111UL:(cur[5]==10?0x80000000UL:0x40400000UL));
  hash_word(answer);snapshot();if((crc^0xFFFFFFFFUL)!=cur[7]||((bb<<16)|aa)!=cur[8]||ordinal!=cur[9])stop(42);
  write_all(publicBytes,PUBLIC_SIZE);
 }stop(0);
}
'''
def schema():
    cells={}
    def add(p,n,kind=1):
        assert not any(p<q+k and q<p+n for q,(k,_)in cells.items());cells[p]=(n,kind)
    for off in(0xB4,0x1C4,0x2D0):add(ACTOR+off,4)
    for base in(EA,EB):
        for j in range(256):add(base+12*j,4);add(base+12*j+8,4)
    for base in(SA,SB):add(base+8,4);add(base+0x28,4)
    for n,k in GLOBAL_FIELDS:
        if k==4:add(SYMBOLS[n],4)
    for j in range(256):add(TABLE+4*j,4,2)
    chunks=[]
    for p,n in sorted(ranges()):
        end=p+n
        for q,(k,kind)in sorted(cells.items()):
            if p<=q<end:
                if p<q:chunks.append((p,q-p,0))
                chunks.append((q,k,kind));p=q+k
        if p<end:chunks.append((p,end-p,0))
    assert sum(n for _,n,_ in chunks)==len(PUBLIC)
    return chunks
def array(name,values):return 'static const u32 '+name+'[]={'+','.join(hex(v)+'UL'for v in values)+'};\n'
def prepare():
    assert json.loads((O/'guest-v37.json').read_bytes())['passed']
    marker=O/'native-preparation-v38.json';assert not marker.exists()
    chunks=schema();pages=[]
    for p,n in sorted(ranges()):
        lo=p&~4095;hi=(p+n+4095)&~4095
        if pages and lo<=pages[-1][0]+pages[-1][1]:pages[-1]=(pages[-1][0],max(hi,pages[-1][0]+pages[-1][1])-pages[-1][0])
        else:pages.append((lo,hi-lo))
    def table(name,rows):return 'static const u32 '+name+'[][2]={'+','.join('{'+hex(p)+'UL,'+str(n)+'}'for p,n in rows)+'};\n'
    crc_table=[]
    for v in range(256):
        for _ in range(8):v=(v>>1)^(0xEDB88320 if v&1 else 0)
        crc_table.append(v)
    tables=table('ranges',sorted(ranges()))+table('pages',pages)+array('crcTable',crc_table)+array('originalTable',struct.unpack('>256I',TABLE_BYTES))+array('patterns',PATTERNS)
    tables+=array('payloadGlobals',[SYMBOLS[n]for n in('D_800D1580','D_800D1874','D_800D1878')])
    tables+='static const Chunk chunks[]={'+','.join('{'+hex(p)+'UL,'+str(n)+','+str(k)+'}'for p,n,k in chunks)+'};\n'
    corpus_list=list(corpus());inputpath=O/'native-input-v38.bin';expectedpath=O/'native-expected-v38.bin';assert not inputpath.exists()and not expectedpath.exists()
    with inputpath.open('wb')as inp,expectedpath.open('wb')as output:
        for c in corpus_list:
            initial=fixture(c);expected,calls,obs,answer=reference(initial,c);m=Memory(initial);transcript=bytearray()
            # Recreate callback pre-state transcripts independently of digest caches.
            def observe(memory):
                transcript.extend(struct.pack('>I',calls[len(observe.seen)]));transcript.extend(bytes(memory[p]for p in PUBLIC));observe.seen.append(1)
            observe.seen=[]
            # Reference snapshots are SHA256; a separate replay supplies full bytes.
            original_snapshot=Memory.snapshot
            def captured_snapshot(memory):observe(memory);return original_snapshot(memory)
            from unittest.mock import patch
            with patch.object(Memory,'snapshot',captured_snapshot):again,again_calls,again_obs,again_answer=reference(initial,c)
            assert again_calls==calls and again_obs==obs and again_answer==answer and again.values==expected.values
            transcript.extend(struct.pack('>I',answer));transcript.extend(expected.values)
            values=[c.seed,c.mode,c.cursor,c.command,c.mutation,c.route,c.phase,zlib.crc32(transcript),zlib.adler32(transcript),len(calls)]
            inp.write(struct.pack('<10I',*values));inp.write(bytes(initial[p]for p in PUBLIC));output.write(expected.values)
    constants=dict(ACTOR_BASE=ACTOR,EVENT_A=EA,EVENT_B=EB,STATE_A=SA,STATE_B=SB,TABLE_BASE=TABLE,GATE_A=SYMBOLS['D_800C35EA'],GATE_B=SYMBOLS['D_800C365E'],ACTIVE_BASE=SYMBOLS['D_800D1880'],PUBLIC_SIZE=len(PUBLIC),PATTERN_COUNT=len(PATTERNS),CASE_COUNT=len(corpus_list))
    defines=''.join('#define '+n+' '+hex(v)+'UL\n'for n,v in constants.items())
    harness='#include <ultra64.h>\n'+defines+HARNESS.replace('TABLES',tables)
    (O/'native-harness-v38.c').write_text(harness)
    text=(O/'candidate-v32.c').read_text();start=text.index('/* Animation commands');end=text.index('void func_1506AF74(void)');body=text[start:end]
    header='#include <ultra64.h>\n#include "'+str(O/'candidate-v32-structs.h')+'"\n'
    (O/'native-root-v38.c').write_text(header+'#include "variables.h"\n'+body)
    caller=header+'''extern f32 func_1506AD30(struct127 *, f32, u8);
typedef char SizeActor[(sizeof(struct127)==812)?1:-1];
typedef char SizeState[(sizeof(struct197)==64)?1:-1];
typedef char FrameOffset[(__builtin_offsetof(struct127,animationFrame)==0xB4)?1:-1];
typedef char SequenceOffset[(__builtin_offsetof(struct197,animation.sequence)==0x28)?1:-1];
u32 invokeAnimation(u32 mode,u32 frame){f32 f,r;u32 bits;__builtin_memcpy(&f,&frame,4);
 r=func_1506AD30((struct127 *)0x30000,f,(u8)mode);__builtin_memcpy(&bits,&r,4);return bits;}
'''
    (O/'native-caller-v38.c').write_text(caller)
    result=dict(passed=True,cases=len(corpus_list),public_bytes_per_case=len(PUBLIC),chunks=len(chunks),typed_SDK_aliases_only_private=True,
      input_bytes=inputpath.stat().st_size,expected_bytes=expectedpath.stat().st_size,callback_pointers_explicitly_canonicalized_and_checked=True,
      source_installed=False,matching_credit=0)
    marker.write_text(json.dumps(result,indent=2)+'\n');return result
def compile_run(opt,label=None,root=None,negative=False):
    label=label or'native-v38-'+opt[1:];exe=O/(label+'.elf');assert not exe.exists()
    cmd=native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch','-fno-builtin','-fno-tree-loop-distribute-patterns','-g']
    cmd+=list(map(str,[root or O/'native-root-v38.c',O/'native-caller-v38.c',O/'native-harness-v38.c']))
    cmd+=['-Wl,--defsym,'+n+'='+hex(SYMBOLS[n])for n in [n for n,_ in GLOBAL_FIELDS]+['D_800863FC','D_80099A30']]+['-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    out=O/(label+'-output.bin');assert not out.exists()
    with(O/'native-input-v38.bin').open('rb')as inp,out.open('wb')as output:q=subprocess.run([str(exe)],cwd=R,stdin=inp,stdout=output,stderr=subprocess.PIPE,timeout=45)
    (O/(label+'-stderr.log')).write_bytes(q.stderr);blob=out.read_bytes();report=struct.unpack('<8I',blob[-32:])if len(blob)>=32 else None
    if negative:assert q.returncode==42 and report and report[1]==42,(label,q.returncode,report,q.stderr)
    else:assert q.returncode==0 and report and report[0]==926 and blob[:-32]==(O/'native-expected-v38.bin').read_bytes(),(label,q.returncode,report,q.stderr)
    result=dict(passed=True,exit=q.returncode,report=report,output_bytes=len(blob),command=cmd,source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='command'}),flush=True);return result
def main():
    dest=O/'native-v38.json';assert not dest.exists();prepared=prepare();runs=[compile_run(opt)for opt in('-O0','-O2','-O3')]
    root=(O/'native-root-v38.c').read_text();controls=[]
    mutations={'numeric-payload':('D_800D1874 = event->payload.floating','D_800D1874 = (f32)event->payload.word'),
      'no-filter':('if (mode) {','if (0) {'),'no-callback':('if (command != 0) {','if (0) {'),
      'wrong-result':('return D_800D1878;','return D_800D1874;'),'wrong-actor-gate':('actor->unk5 == 4','actor->unk5 == 3')}
    for name,(a,b)in mutations.items():
        assert root.count(a)==1,(name,root.count(a));p=O/('native-negative-v38-'+name+'.c');assert not p.exists();p.write_text(root.replace(a,b))
        controls.append(compile_run('-O2','native-v38-negative-'+name,p,True))
    result=dict(passed=True,cases_per_profile=926,native_executions=2778,profiles=['O0','O2','O3'],effective_compiled_controls=len(controls),
      SDK32_typed_separate_caller_LTO_strict_aliasing_trapping_UBSan=True,all_pre_callback_public_bytes_CRC32_Adler32_and_final_direct_bytes_equal=True,
      callback_pointer_canonicalization_checked=True,mode_formal_u8_with_explicit_native_caller_conversion=True,
      original_caller_and_header_dependency_adoption_still_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
