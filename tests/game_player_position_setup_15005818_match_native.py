"""Execute the final SDK32 C and existing C wrapper/queue on anonymous backing."""
from tools.experiments.game_player_position_setup_15005818_match import *
import tools.tests.game_player_position_setup_15005818_match_guest as g
from dataclasses import fields
import re,resource,zlib
from tools.tests.test_game_projected_packet_draw import native_command
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def span(text,name):
    match=re.search(r'\b(?:void|s32)\s+'+re.escape(name)+r'\([^;{}]*\)\s*\{',text)
    assert match,name;start=match.start();at=match.end();depth=1
    while depth:
        depth+=(text[at]=='{')-(text[at]=='}');at+=1
    return text[start:at]
def schema():
    cells={}
    def add(p,n):
        assert all(not(set(range(p,p+n))&set(range(q,q+k)))for q,k in cells.items()),('overlap',hex(p))
        cells[p]=n
    for slot in range(4):
        r=g.RECORDS+slot*g.RECORD;a=g.ACTORS+slot*g.ACTOR
        for off in g.VECTOR_FIELDS:
            for j in range(3):add(r+off+4*j,4)
        for off in(0x348,0x34C,0x354,0x358,0x35C,0x360,0x374,0x37C,0x5F0,0x640,0x644):add(r+off,4)
        for off in(0x648,0x64A,0x64C):add(r+off,2)
        for j in range(3):add(a+0x14+4*j,4)
        for base in(g.QUEUE_A,g.QUEUE_B):
            for j in range(40):add(base+slot*0xB0+4*j,4)
            add(base+slot*0xB0+0xAC,4)
    for j in range(3):add(g.VECTOR+4*j,4)
    for name in('D_800959F0','D_800BE9F0','D_800DC2B0'):add(SYMBOLS[name],4)
    add(SYMBOLS['D_800C3600']+12,4)
    chunks=[]
    for p,n in g.public_ranges():
        end=p+n
        for q,k in sorted(cells.items()):
            if p<=q<end:
                if p<q:chunks.append((p,q-p,0))
                chunks.append((q,k,1));p=q+k
        if p<end:chunks.append((p,end-p,0))
    assert sum(n for _,n,_ in chunks)==sum(n for _,n in g.public_ranges())
    return cells,chunks
HARNESS=r'''
typedef struct {u32 p,n,kind;} Chunk;
TABLES
static u32 cur[14],completed,ordinal,crc,aa,bb,bad;
static u8 publicBytes[PUBLIC_SIZE];
static void write_all(const void *ptr,u32 n) {
 const u8 *p=ptr;u32 got;
 while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(4),"b"(1),"c"(p),"d"(n):"memory");
  if(!got||got>n)__builtin_trap();p+=got;n-=got;}
}
static void read_all(void *ptr,u32 n) {
 u8 *p=ptr;u32 got;
 while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(3),"b"(0),"c"(p),"d"(n):"memory");
  if(!got||got>n)__builtin_trap();p+=got;n-=got;}
}
__attribute__((noreturn))static void stop(u32 code) {
 u32 report[8]={completed,bad,ordinal,cur[6],crc^0xFFFFFFFFUL,(bb<<16)|aa,cur[11],cur[12]};
 write_all(report,sizeof(report));__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();
}
static u32 load(u32 p,u32 n){u32 v=0,i;for(i=0;i<n;i++)v|=(u32)((u8*)p)[i]<<(8*i);return v;}
static void store(u32 p,u32 v,u32 n){u32 i;for(i=0;i<n;i++)((u8*)p)[i]=(u8)(v>>(8*i));}
static void hash_byte(u8 v){crc=(crc>>8)^crcTable[(crc^v)&255];aa+=v;if(aa>=65521)aa-=65521;
 bb+=aa;if(bb>=65521)bb-=65521;}
static void hash_word(u32 v){hash_byte(v>>24);hash_byte(v>>16);hash_byte(v>>8);hash_byte(v);}
static void snapshot(void){u32 i,j,k=0,v;const Chunk*c;
 for(i=0;i<sizeof(chunks)/sizeof(chunks[0]);i++){c=&chunks[i];
  if(c->kind){v=load(c->p,c->n);for(j=0;j<c->n;j++)publicBytes[k++]=(u8)(v>>(8*(c->n-1-j)));}
  else for(j=0;j<c->n;j++)publicBytes[k++]=((u8*)c->p)[j];}
 if(k!=PUBLIC_SIZE)__builtin_trap();for(i=0;i<k;i++)hash_byte(publicBytes[i]);
}
static void event(u32 t,u32 n,const u32 *args){u32 i;ordinal++;hash_word(t);hash_word(n);
 for(i=0;i<n;i++)hash_word(args[i]);snapshot();}
static void gate(u32 g){static const u32 levels[4]={0,0x21,0x80000000UL,0x10021};
 static const u8 modes[4]={0,255,1,255};D_800BE9F0=(s32)levels[g];D_800C35EA=modes[g];}
static u32 float_bits(f32 v){u32 u;__builtin_memcpy(&u,&v,4);return u;}
static void xyz(u32 p,u32 seed,f32 bias){store(p,float_bits(((s32)(seed%23)-11)*0.25f+bias),4);
 store(p+4,float_bits(((s32)(seed%17)-8)*0.5f-bias),4);store(p+8,float_bits(((s32)(seed%31)-15)*0.75f+bias),4);}
static void service(u32 t,struct108 *record){u32 a[1]={(u32)record},r=(u32)record,seed=cur[6],mut=cur[3],i,j=0;
 event(t,1,a);for(i=0;i<4;i++)if(t==serviceIds[i])j=i;
 if(mut&4){store(r+0x37C,patterns[(seed+j*3)&15],4);store(r+0x5F0,0x87654321UL+seed+j,4);
  store(r+0x27C,patterns[(seed+j)&15],4);store(r+0x2E0,patterns[(seed+j+1)&15],4);store(r+0x2EC,patterns[(seed+j+2)&15],4);}
 if(j==3&&(mut&8)){gate((cur[2]+1)&3);((u8*)r)[0x23D]=(cur[0]+1)&3;D_800DC2B0=(void*)QUEUE_B;}
}
void func_15124B18(struct108*p){service(0x15124B18,p);}
void func_15125330(struct108*p){service(0x15125330,p);}
void func_1512523C(struct108*p){service(0x1512523C,p);}
void func_15123070(struct108*p){service(0x15123070,p);}
void func_1510E950(s32 a0,s32 a1,s32 a2,s32 a3,s32 a4,s32 a5,s32 a6,f32 a7,f32 a8,f32 a9,
 f32 a10,u16 a11,s32 a12,f32 a13,f32 a14,s32 a15){u32 a[16]={(u32)a0,(u32)a1,(u32)a2,(u32)a3,(u32)a4,(u32)a5,(u32)a6,
 float_bits(a7),float_bits(a8),float_bits(a9),float_bits(a10),a11,(u32)a12,float_bits(a13),float_bits(a14),(u32)a15};
 u32 seed=cur[6],r=cur[8],actor=cur[9],j;event(0x1510E950,16,a);
 store((u32)a0,0x81234567UL+seed,4);store((u32)a3,float_bits(((s32)(seed%19)-9)*0.125f),4);
 store((u32)a4,float_bits(((s32)(seed%13)-6)*0.25f),4);store((u32)a5,0xF1234567UL^seed,4);
 {u32 v[3]={0x8001+seed,0x7FFF-seed,0xFFFF-seed*17};for(j=0;j<NORMAL_COUNT;j++)store((u32)a1+2*j,v[j],2);}
 if(cur[3]&1)xyz(actor+0x14,seed,99.25f);if(cur[3]&2)xyz(r+0x2F8,seed,13.5f);
}
void func_1510E7A4(s32 a0,s32 a1,s32 a2,s32 a3,s32 a4,s32 a5,f32 a6,f32 a7,f32 a8,f32 a9,
 u16 a10,s32 a11,f32 a12,f32 a13){u32 a[14]={(u32)a0,(u32)a1,(u32)a2,(u32)a3,(u32)a4,(u32)a5,
 float_bits(a6),float_bits(a7),float_bits(a8),float_bits(a9),a10,(u32)a11,float_bits(a12),float_bits(a13)};
 event(0x1510E7A4,14,a);executeQuery(a0,a1,a2,a3,a4,a5,a6,a7,a8,a9,a10,a11,a12,a13);
}
void func_1512D560(u8 *r,s32 cmd,void *payload){u32 a[3]={(u32)r,(u32)cmd,(u32)payload};
 event(0x1512D560,3,a);executeQueue(r,cmd,payload);}
f32 sqrtf(f32 input){f32 out;__asm__("sqrtss %1,%0":"=x"(out):"x"(input));return out;}
__attribute__((force_align_arg_pointer))void _start(void){u32 i,j,p,n,args[6],answer;const Chunk*c;
 for(i=0;i<sizeof(pages)/sizeof(pages[0]);i++){p=pages[i][0];n=pages[i][1];
  args[0]=p;args[1]=n;args[2]=3;args[3]=0x32;args[4]=0xFFFFFFFFUL;args[5]=0;
  __asm__ volatile("int $0x80":"=a"(answer):"0"(90),"b"(args):"memory");if(answer!=p){bad=80;stop(80);}}
 for(completed=0;completed<CASE_COUNT;completed++){
  read_all(cur,sizeof(cur));for(i=0;i<sizeof(ranges)/sizeof(ranges[0]);i++)read_all((void*)ranges[i][0],ranges[i][1]);
  for(i=0;i<sizeof(chunks)/sizeof(chunks[0]);i++){c=&chunks[i];if(c->kind){answer=0;
   for(j=0;j<c->n;j++)answer=(answer<<8)|((u8*)c->p)[j];store(c->p,answer,c->n);}}
  crc=0xFFFFFFFFUL;aa=1;bb=0;ordinal=0;
  invokePlayerPosition((struct108*)cur[8],(struct127*)cur[9],(PlayerSetupVector*)cur[10]);snapshot();
  if((crc^0xFFFFFFFFUL)!=cur[11]||((bb<<16)|aa)!=cur[12]||ordinal!=cur[13]){bad=1;stop(42);}
  write_all(publicBytes,PUBLIC_SIZE);
 }stop(0);
}
'''
def table(name,rows):return 'static const u32 '+name+'[][2]={'+','.join('{0x%Xu,%du}'%(p,n)for p,n in rows)+'};\n'
def prepare():
    assert not(O/'native-preparation-v21.json').exists()
    text=(O/'selected-source-v25.c').read_text();root=span(text,FN)
    header=text[:text.index('/* Interfaces used by the player setup routines. */')]
    header+="\nvoid func_15005818(struct108*,struct127*,PlayerSetupVector*);\nvoid invokePlayerPosition(struct108*,struct127*,PlayerSetupVector*);\n"
    header+='void executeQuery(s32,s32,s32,s32,s32,s32,f32,f32,f32,f32,u16,s32,f32,f32);\nvoid executeQueue(u8*,s32,void*);\n'
    header='#ifndef N296_NATIVE_V21\n#define N296_NATIVE_V21\n'+header+'\n#endif\n'
    query=span((B/'conker/src/game/generated_13BB20.c').read_text(),'func_1510E7A4').replace('func_1510E7A4(', 'executeQuery(',1)
    queue=span((B/'conker/src/game/generated_15AA10.c').read_text(),'func_1512D560').replace('func_1512D560(', 'executeQueue(',1)
    cells,chunks=schema();ranges=g.public_ranges();pages=[]
    for p,n in ranges:
        lo=p&~4095;end=(p+n+4095)&~4095
        if pages and lo<=pages[-1][0]+pages[-1][1]:pages[-1]=(pages[-1][0],max(end,pages[-1][0]+pages[-1][1])-pages[-1][0])
        else:pages.append((lo,end-lo))
    tables=table('ranges',ranges)+table('pages',pages)
    tables+='static const Chunk chunks[]={'+','.join('{0x%Xu,%du,%du}'%row for row in chunks)+'};\n'
    tables+='static const u32 patterns[]={'+','.join('0x%Xu'%n for n in g.PATTERNS)+'};\n'
    tables+='static const u32 serviceIds[]={'+','.join('0x%Xu'%n for n in g.SERVICES)+'};\n'
    crc=[]
    for v in range(256):
        for _ in range(8):v=(v>>1)^(0xEDB88320 if v&1 else 0)
        crc.append(v)
    tables+='static const u32 crcTable[]={'+','.join('0x%Xu'%n for n in crc)+'};\n'
    expected=bytearray();input_data=bytearray();cases=list(g.corpus())
    for c in cases:
        initial=g.fixture(c);transcript=bytearray()
        def observe(t,args,m):
            transcript.extend(struct.pack('>II',t,len(args)))
            transcript.extend(struct.pack('>'+str(len(args))+'I',*args));transcript.extend(m.public_bytes)
        final,calls,obs=g.reference(initial,c,observe);transcript.extend(final.public_bytes)
        values=[getattr(c,f.name)for f in fields(c)]+[g.record_address(c),g.actor_address(c),g.position_address(c),
            zlib.crc32(transcript),zlib.adler32(transcript),len(calls)]
        assert len(values)==14
        input_data.extend(struct.pack('<14I',*values))
        for p,n in ranges:input_data.extend(g.data(initial,p,n))
        expected.extend(final.public_bytes)
    size=sum(n for _,n in ranges)
    harness=HARNESS.replace('TABLES',tables).replace('PUBLIC_SIZE',str(size)).replace('CASE_COUNT',str(len(cases))).replace('QUEUE_B','0x%Xu'%g.QUEUE_B).replace('NORMAL_COUNT','3')
    prefix='#include "native-shared-v21.h"\n'
    queryprefix=prefix+'void func_1510E950(s32,s32,s32,s32,s32,s32,s32,f32,f32,f32,f32,u16,s32,f32,f32,s32);\n'
    files={'native-shared-v21.h':header,'native-root-v21.c':prefix+root+'\n',
      'native-query-v21.c':queryprefix+query+'\n','native-queue-v21.c':'#include <ultra64.h>\nextern u8 *D_800DC2B0;\n'+queue+'\n',
      'native-caller-v21.c':prefix+'__attribute__((noinline))void invokePlayerPosition(struct108*r,struct127*a,PlayerSetupVector*p){func_15005818(r,a,p);}\n',
      'native-harness-v21.c':prefix+harness}
    for name,content in files.items():
        path=O/name;assert not path.exists();path.write_text(content)
    (O/'native-input-v21.bin').write_bytes(input_data);(O/'native-final-expected-v21.bin').write_bytes(expected)
    result=dict(passed=True,cases=len(cases),public_bytes=size,initial_input_bytes=len(input_data),final_expected_bytes=len(expected),
      cells=len(cells),chunks=len(chunks),absolute_anonymous_backing_pages=pages,source_SHA256=sha(O/'selected-source-v25.c'),
      files={n:sha(O/n)for n in files},source_installed=False,matching_credit=0)
    (O/'native-preparation-v21.json').write_text(json.dumps(result,indent=2)+'\n');return result
def compile_run(opt,root=None,harness=None,queue=None,label=None,negative=False):
    label=label or 'native-v21-'+opt.lstrip('-');exe=O/(label+'.elf');assert not exe.exists()
    root=root or O/'native-root-v21.c';harness=harness or O/'native-harness-v21.c';queue=queue or O/'native-queue-v21.c'
    command=native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch','-fno-builtin',
      '-fno-tree-loop-distribute-patterns','-g',str(root),str(O/'native-query-v21.c'),str(queue),str(O/'native-caller-v21.c'),str(harness)]
    command+=['-Wl,--defsym,'+name+'=0x%X'%SYMBOLS[name]for name,_ in g.GLOBALS]
    command+=['-o',str(exe)]
    q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0,q.stderr
    output=O/(label+'-output.bin')
    with(O/'native-input-v21.bin').open('rb')as src,output.open('xb')as out:q=subprocess.run([str(exe)],cwd=R,stdin=src,stdout=out,stderr=subprocess.PIPE)
    (O/(label+'-stderr.log')).write_bytes(q.stderr);blob=output.read_bytes();report=struct.unpack('<8I',blob[-32:])if len(blob)>=32 else None
    if negative:assert q.returncode==42 and report and report[1]==1,(label,q.returncode,report,q.stderr)
    else:
        assert q.returncode==0 and report and report[0]==192 and report[1]==0,(label,q.returncode,report,q.stderr)
        assert blob[:-32]==(O/'native-final-expected-v21.bin').read_bytes(),('Direct final public bytes',label)
    receipt=dict(passed=True,label=label,command=command,exit=q.returncode,report=report,output_bytes=len(blob),
      final_public_bytes_directly_equal=not negative,source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items()if k!='command'}),flush=True);return receipt
def main():
    assert not(O/'native-v21.json').exists();prepared=prepare()
    runs=[compile_run(opt)for opt in('-O0','-O2','-O3')]
    root=(O/'native-root-v21.c').read_text();controls=[]
    changes={
      'wrong-source-component':('unk2F8.z = position->z','unk2F8.z = position->x'),
      'wrong-actor-coordinate':('unk2A4.y = actor->y_position','unk2A4.y = actor->x_position'),
      'wrong-vector-snapshot':('unk304 = ((PlayerPositionView *)base)->unk2F8','unk304 = ((PlayerPositionView *)base)->unk27C'),
      'wrong-query-height':('(s32)&((PlayerPositionView *)base)->unk354,','(s32)&((PlayerPositionView *)base)->unk358,'),
      'truncated-level-test':('D_800BE9F0 != 0x21','(u16)D_800BE9F0 != 0x21'),
      'wrong-payload-heading':('D_800C3600.heading = ((PlayerPositionView *)base)->unk37C','D_800C3600.heading = ((PlayerPositionView *)base)->unk374'),
      'wrong-status-test':('D_800C35EA != 1','D_800C35EA == 0'),
    }
    # The first snapshot precedes 27C overwrite, so use a different live vector.
    changes['wrong-vector-snapshot']=('unk304 = ((PlayerPositionView *)base)->unk2F8','unk304 = ((PlayerPositionView *)base)->unk2A4')
    for name,(before,after)in changes.items():
        assert root.count(before)==1,(name,root.count(before));p=O/('native-control-v21-'+name+'.c');p.write_text(root.replace(before,after))
        controls.append(compile_run('-O2',root=p,label='native-v21-negative-'+name,negative=True))
    for name,filename,before,after,kind in(
      ('short-normal-output','native-harness-v21.c','j<3;j++)store((u32)a1','j<2;j++)store((u32)a1','harness'),
      ('wrong-queue-wrap','native-queue-v21.c','== 20','== 19','queue'),
      ('wrong-payload-slot','native-queue-v21.c','* 8 + 4','* 8 + 8','queue')):
        text=(O/filename).read_text();assert text.count(before)==1,(name,text.count(before));p=O/('native-control-v21-'+name+'.c');p.write_text(text.replace(before,after))
        controls.append(compile_run('-O2',**{kind:p},label='native-v21-negative-'+name,negative=True))
    result=dict(passed=True,cases_per_profile=192,profiles=['O0','O2','O3'],native_executions=576,effective_compiled_controls=len(controls),
      SDK32_typed_caller_and_LTO_type_checks=True,strict_aliasing_and_trapping_UBSan=True,untyped_anonymous_backing=True,
      actual_existing_query_wrapper_and_queue_C_executed=True,complete_transcripts_crc32_and_adler32_checked=True,
      final_public_bytes_directly_compared_per_profile=prepared['final_expected_bytes'],absolute_guest_addresses_and_endian_schema_verified=True,
      finite_RNE_numeric_domain_and_all_heading_copy_bit_patterns=True,source_installed=False,matching_credit=0,goal_status='active')
    (O/'native-v21.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
