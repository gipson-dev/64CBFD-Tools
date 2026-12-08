"""SDK32 source execution with literal existing camera/query/queue/event C."""
from tools.experiments.game_actor_placement_15085430_match import *
import tools.tests.game_actor_placement_15085430_match_guest as g
from dataclasses import fields
import re, resource, zlib
from tools.tests.test_game_projected_packet_draw import native_command
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
HARNESS='\ntypedef struct {u32 p,n,kind;} Chunk;\nTABLES\nstatic u32 cur[14],completed,ordinal,crc,aa,bb,bad;\nstatic u8 publicBytes[PUBLIC_SIZE];\nstatic void write_all(const void *ptr,u32 n) {\n const u8 *p=ptr;u32 got;\n while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(4),"b"(1),"c"(p),"d"(n):"memory");\n  if(!got||got>n)__builtin_trap();p+=got;n-=got;}\n}\nstatic void read_all(void *ptr,u32 n) {\n u8 *p=ptr;u32 got;\n while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(3),"b"(0),"c"(p),"d"(n):"memory");\n  if(!got||got>n)__builtin_trap();p+=got;n-=got;}\n}\n__attribute__((noreturn))static void stop(u32 code) {\n u32 report[8]={completed,bad,ordinal,cur[6],crc^0xFFFFFFFFUL,(bb<<16)|aa,cur[11],cur[12]};\n write_all(report,sizeof(report));__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();\n}\nstatic u32 load(u32 p,u32 n){u32 v=0,i;for(i=0;i<n;i++)v|=(u32)((u8*)p)[i]<<(8*i);return v;}\nstatic void store(u32 p,u32 v,u32 n){u32 i;for(i=0;i<n;i++)((u8*)p)[i]=(u8)(v>>(8*i));}\nstatic void hash_byte(u8 v){crc=(crc>>8)^crcTable[(crc^v)&255];aa+=v;if(aa>=65521)aa-=65521;\n bb+=aa;if(bb>=65521)bb-=65521;}\nstatic void hash_word(u32 v){hash_byte(v>>24);hash_byte(v>>16);hash_byte(v>>8);hash_byte(v);}\nstatic void snapshot(void){u32 i,j,k=0,v;const Chunk*c;\n for(i=0;i<sizeof(chunks)/sizeof(chunks[0]);i++){c=&chunks[i];\n  if(c->kind){v=load(c->p,c->n);for(j=0;j<c->n;j++)publicBytes[k++]=(u8)(v>>(8*(c->n-1-j)));}\n  else for(j=0;j<c->n;j++)publicBytes[k++]=((u8*)c->p)[j];}\n if(k!=PUBLIC_SIZE)__builtin_trap();for(i=0;i<k;i++)hash_byte(publicBytes[i]);\n}\nstatic void event(u32 t,u32 n,const u32 *args){u32 i;ordinal++;hash_word(t);hash_word(n);\n for(i=0;i<n;i++)hash_word(args[i]);snapshot();}\nstatic void gate(u32 g){static const u32 levels[4]={0,0x21,0x80000000UL,0x10021};\n static const u8 modes[4]={0,255,1,255};D_800BE9F0=(s32)levels[g];D_800C35EA=modes[g];}\nstatic u32 float_bits(f32 v){u32 u;__builtin_memcpy(&u,&v,4);return u;}\nstatic void xyz(u32 p,u32 seed,f32 bias){store(p,float_bits(((s32)(seed%23)-11)*0.25f+bias),4);\n store(p+4,float_bits(((s32)(seed%17)-8)*0.5f-bias),4);store(p+8,float_bits(((s32)(seed%31)-15)*0.75f+bias),4);}\nstatic void service(u32 t,struct108 *record){u32 a[1]={(u32)record},r=(u32)record,seed=cur[6],mut=cur[3],i,j=0;\n event(t,1,a);for(i=0;i<4;i++)if(t==serviceIds[i])j=i;\n if(mut&4){store(r+0x37C,patterns[(seed+j*3)&15],4);store(r+0x5F0,0x87654321UL+seed+j,4);\n  store(r+0x27C,patterns[(seed+j)&15],4);store(r+0x2E0,patterns[(seed+j+1)&15],4);store(r+0x2EC,patterns[(seed+j+2)&15],4);}\n if(j==3&&(mut&8)){gate((cur[2]+1)&3);((u8*)r)[0x23D]=(cur[0]+1)&3;D_800DC2B0=(void*)QUEUE_B;}\n}\nvoid func_15124B18(struct108*p){service(0x15124B18,p);}\nvoid func_15125330(struct108*p){service(0x15125330,p);}\nvoid func_1512523C(struct108*p){service(0x1512523C,p);}\nvoid func_15123070(struct108*p){service(0x15123070,p);}\nvoid func_1510E950(s32 a0,s32 a1,s32 a2,s32 a3,s32 a4,s32 a5,s32 a6,f32 a7,f32 a8,f32 a9,\n f32 a10,u16 a11,s32 a12,f32 a13,f32 a14,s32 a15){u32 a[16]={(u32)a0,(u32)a1,(u32)a2,(u32)a3,(u32)a4,(u32)a5,(u32)a6,\n float_bits(a7),float_bits(a8),float_bits(a9),float_bits(a10),a11,(u32)a12,float_bits(a13),float_bits(a14),(u32)a15};\n u32 seed=cur[6],r=cur[8],actor=cur[9],j;event(0x1510E950,16,a);\n store((u32)a0,0x81234567UL+seed,4);store((u32)a3,float_bits(((s32)(seed%19)-9)*0.125f),4);\n store((u32)a4,float_bits(((s32)(seed%13)-6)*0.25f),4);store((u32)a5,0xF1234567UL^seed,4);\n {u32 v[3]={0x8001+seed,0x7FFF-seed,0xFFFF-seed*17};for(j=0;j<NORMAL_COUNT;j++)store((u32)a1+2*j,v[j],2);}\n if(cur[3]&1)xyz(actor+0x14,seed,99.25f);if(cur[3]&2)xyz(r+0x2F8,seed,13.5f);\n}\nvoid func_1510E7A4(s32 a0,s32 a1,s32 a2,s32 a3,s32 a4,s32 a5,f32 a6,f32 a7,f32 a8,f32 a9,\n u16 a10,s32 a11,f32 a12,f32 a13){u32 a[14]={(u32)a0,(u32)a1,(u32)a2,(u32)a3,(u32)a4,(u32)a5,\n float_bits(a6),float_bits(a7),float_bits(a8),float_bits(a9),a10,(u32)a11,float_bits(a12),float_bits(a13)};\n event(0x1510E7A4,14,a);executeQuery(a0,a1,a2,a3,a4,a5,a6,a7,a8,a9,a10,a11,a12,a13);\n}\nvoid func_1512D560(u8 *r,s32 cmd,void *payload){u32 a[3]={(u32)r,(u32)cmd,(u32)payload};\n event(0x1512D560,3,a);executeQueue(r,cmd,payload);}\nf32 sqrtf(f32 input){f32 out;__asm__("sqrtss %1,%0":"=x"(out):"x"(input));return out;}\n__attribute__((force_align_arg_pointer))void _start(void){u32 i,j,p,n,args[6],answer;const Chunk*c;\n for(i=0;i<sizeof(pages)/sizeof(pages[0]);i++){p=pages[i][0];n=pages[i][1];\n  args[0]=p;args[1]=n;args[2]=3;args[3]=0x32;args[4]=0xFFFFFFFFUL;args[5]=0;\n  __asm__ volatile("int $0x80":"=a"(answer):"0"(90),"b"(args):"memory");if(answer!=p){bad=80;stop(80);}}\n for(completed=0;completed<CASE_COUNT;completed++){\n  read_all(cur,sizeof(cur));for(i=0;i<sizeof(ranges)/sizeof(ranges[0]);i++)read_all((void*)ranges[i][0],ranges[i][1]);\n  for(i=0;i<sizeof(chunks)/sizeof(chunks[0]);i++){c=&chunks[i];if(c->kind){answer=0;\n   for(j=0;j<c->n;j++)answer=(answer<<8)|((u8*)c->p)[j];store(c->p,answer,c->n);}}\n  crc=0xFFFFFFFFUL;aa=1;bb=0;ordinal=0;\n  invokePlayerPosition((struct108*)cur[8],(struct127*)cur[9],(PlayerSetupVector*)cur[10]);snapshot();\n  if((crc^0xFFFFFFFFUL)!=cur[11]||((bb<<16)|aa)!=cur[12]||ordinal!=cur[13]){bad=1;stop(42);}\n  write_all(publicBytes,PUBLIC_SIZE);\n }stop(0);\n}\n'

def span(text,name):
    m=re.search(r'\b(?:void|s32)\s+'+re.escape(name)+r'\([^;{}]*\)\s*\{',text)
    assert m,name
    start=m.start();at=m.end();depth=1
    while depth:depth+=(text[at]=='{')-(text[at]=='}');at+=1
    return text[start:at]

def schema():
    cells={}
    def add(p,n):
        assert not any(set(range(p,p+n))&set(range(q,q+k))for q,k in cells.items()),hex(p)
        cells[p]=n
    for slot in range(26):
        a=SYMBOLS['D_800CC2D0']+slot*812
        for off in(0x14,0x18,0x1C,0x28,0x2C,0x30,0x34,0x40,0x94,0xB8,0x164,0x168,0x16C,0x170,0x180,0x1CC,0x318,0x31C):add(a+off,4)
        for off in(0x76,0x78,0x7A,0x22C,0x2F8):add(a+off,2)
    for slot in range(4):
        r=g.VIEWS+slot*0x9A0
        for off in g.child.VECTOR_FIELDS:
            for j in range(3):add(r+off+4*j,4)
        for off in(0x348,0x34C,0x354,0x358,0x35C,0x360,0x374,0x37C,0x5F0,0x640,0x644):add(r+off,4)
        for off in(0x648,0x64A,0x64C):add(r+off,2)
        for base in(g.child.QUEUE_A,g.child.QUEUE_B):
            for j in range(40):add(base+slot*0xB0+4*j,4)
            add(base+slot*0xB0+0xAC,4)
    for base in(g.LINK_A,g.LINK_B):
        for off in(0x114,0x116,0x118):add(base+off,2)
    for name in('D_800959F0','D_800BE9F0','D_800DC2B0','D_800D154C'):add(SYMBOLS[name],4)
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

ROOT_SERVICES=r'''
static u32 outputs[6];
s32 func_15084D70(s32 id,s32 mode,s32 status,s16*coords,f32*position,u8*heading,u8*moving,s32*unused,s32*state,s32 flag,s32*optional){
 u32 a[11]={(u32)id,(u32)mode,(u32)status,cur[20]+0x78,cur[20]+0x6C,cur[20]+0x6B,cur[20]+0x6A,cur[20]+0x60,cur[20]+0x64,(u32)flag,(u32)optional};
 u32 seed=cur[6],j;event(0x15084D70,11,a);
 outputs[0]=(u32)coords;outputs[1]=(u32)position;outputs[2]=(u32)heading;outputs[3]=(u32)moving;outputs[4]=(u32)unused;outputs[5]=(u32)state;
 store((u32)coords,0x8000,2);store((u32)coords+2,0x7FFF,2);store((u32)coords+4,(seed*7919&65535)-32768,2);
 xyz((u32)position,seed,1.25f);*heading=cur[16];*moving=cur[17];store((u32)unused,0x12345678UL^seed,4);store((u32)state,0xA5C38000UL+seed*0x10201,4);
 for(j=0;j<6;j++)if(!outputs[j])__builtin_trap();return 0;
}
f32 func_1506AD30(struct127*actor,f32 amount,s32 mode){u32 a[3]={(u32)actor,float_bits(amount),(u32)mode},seed=cur[6];event(0x1506AD30,3,a);
 if((u32)D_800D154C!=(u32)actor||D_800C3E78!=cur[19]){bad=1;stop(42);}D_800D154C=(void*)0xCAFEBABE;D_800C3E78=255;
 if(cur[3]&1){store(outputs[0],32767,2);store(outputs[0]+2,0x8000,2);store(outputs[0]+4,(seed*997&65535)-32768,2);xyz(outputs[1],seed,7.75f);}return 17.5f;
}
void func_1507C3E0(struct127*actor,u16*x,u16*y,u16*z){u32 a[4]={(u32)actor,(u32)x,(u32)y,(u32)z},seed=cur[6];event(0x1507C3E0,4,a);
 store((u32)x,0x8001+seed,2);store((u32)y,0x8001+seed+73,2);store((u32)z,0x8001+seed+146,2);
 if(cur[3]&2)actor->unk31C=(void*)LINK_B;if(cur[3]&4){store((u32)actor+0x18,patterns[seed&15],4);((u8*)actor)[0x3B]^=0x53;}
}
s32 func_1505D6F0(s32 actorAddress,s32 slot){u32 a[2]={(u32)actorAddress,(u32)slot},seed=cur[6];struct127*actor=(void*)actorAddress;event(0x1505D6F0,2,a);
 if(cur[3]&2)actor->unk31C=(void*)LINK_B;if(cur[3]&4){store((u32)actor+0x18,patterns[(seed+7)&15],4);((u8*)actor)[0x3B]^=0xA7;}return 13;
}
static void vector_hash(const PlayerSetupVector*p){hash_word(float_bits(p->x));hash_word(float_bits(p->y));hash_word(float_bits(p->z));}
static void packet_hash(s32 p){hash_word(load((u32)p,4));hash_byte(((u8*)p)[4]);}
void func_15005818(struct108*r,struct127*a,PlayerSetupVector*p){u32 args[3]={(u32)r,(u32)a,cur[20]+0x6C};event(0x15005818,3,args);vector_hash(p);executeChild(r,a,p);}
void func_15169040(s32 payload,u8 opcode){u32 a[2]={cur[20]+0x50,opcode};event(0x15169040,2,a);packet_hash(payload);executePacket(payload,opcode);}
void func_15169070(s32 first,s32 last,s32 payload,u8 opcode){u32 a[4]={(u32)first,(u32)last,cur[20]+0x50,opcode};event(0x15169070,4,a);packet_hash(payload);
 if(cur[3]&8){((u8*)cur[9])[0x3B]^=0xE1;store(cur[9]+0x94,0x97531BDFUL^cur[6],4);}}
'''

def table(name,rows):return 'static const u32 '+name+'[][2]={'+','.join('{0x%Xu,%du}'%(p,n)for p,n in rows)+'};\n'

def prepare():
    assert not(O/'native-preparation-v31.json').exists()
    harness=HARNESS
    harness=harness.replace('cur[14]','cur[21]').replace('invokePlayerPosition((struct108*)cur[8],(struct127*)cur[9],(PlayerSetupVector*)cur[10]);','invokeActorPlacement((struct127*)cur[9],(s32)cur[14],(s32)cur[15]);')
    harness=harness.replace('__attribute__((force_align_arg_pointer))void _start',ROOT_SERVICES+'\n__attribute__((force_align_arg_pointer))void _start')
    child_source=(B/'conker/src/game_32740.c').read_text();header=child_source[:child_source.index('/* Interfaces used by the player setup routines. */')]
    header=header.replace('s32 func_15085430(struct127 *object, s32 setupMode, s32 flag);','void func_15085430(struct127 *object, s32 setupMode, s32 flag);')
    own=(O/'selected-source-v16.c').read_text();a=own.index('typedef struct { struct127 *actor;');b=own.index('/* Non-matching placeholders')
    header+='\nextern u8 D_800D18A8;\n'+own[a:b]+'\ns32 func_15084D70();\n'
    header+='void invokeActorPlacement(struct127*,s32,s32);\nvoid executeChild(struct108*,struct127*,PlayerSetupVector*);\nvoid executePacket(s32,u8);\n'
    header+='void executeQuery(s32,s32,s32,s32,s32,s32,f32,f32,f32,f32,u16,s32,f32,f32);\nvoid executeQueue(u8*,s32,void*);\n'
    header='#ifndef N297_NATIVE_V31\n#define N297_NATIVE_V31\n'+header+'\n#endif\n'
    root=span(own,FN);child=span(child_source,'func_15005818').replace('func_15005818(', 'executeChild(',1)
    query=span((B/'conker/src/game/generated_13BB20.c').read_text(),'func_1510E7A4').replace('func_1510E7A4(', 'executeQuery(',1)
    queue=span((B/'conker/src/game/generated_15AA10.c').read_text(),'func_1512D560').replace('func_1512D560(', 'executeQueue(',1)
    packet=span((B/'conker/src/game_1944C0.c').read_text(),'func_15169040').replace('func_15169040(', 'executePacket(',1)
    cells,chunks=schema();ranges=g.public_ranges();pages=[]
    for p,n in ranges:
        lo=p&~4095;end=(p+n+4095)&~4095
        if pages and lo<=pages[-1][0]+pages[-1][1]:pages[-1]=(pages[-1][0],max(end,pages[-1][0]+pages[-1][1])-pages[-1][0])
        else:pages.append((lo,end-lo))
    tables=table('ranges',ranges)+table('pages',pages)+'static const Chunk chunks[]={'+','.join('{0x%Xu,%du,%du}'%row for row in chunks)+'};\n'
    tables+='static const u32 patterns[]={'+','.join('0x%Xu'%n for n in g.child.PATTERNS)+'};\n'
    tables+='static const u32 serviceIds[]={'+','.join('0x%Xu'%n for n in g.child.SERVICES)+'};\n'
    crc=[]
    for v in range(256):
        for _ in range(8):v=(v>>1)^(0xEDB88320 if v&1 else 0)
        crc.append(v)
    tables+='static const u32 crcTable[]={'+','.join('0x%Xu'%n for n in crc)+'};\n'
    input_path=O/'native-input-v31.bin';expected_path=O/'native-final-expected-v31.bin';assert not input_path.exists()and not expected_path.exists()
    cases=list(g.corpus())
    with input_path.open('xb')as inp,expected_path.open('xb')as exp:
        for c in cases:
            initial=g.fixture(c);transcript=bytearray()
            def observe(t,args,m):
                transcript.extend(struct.pack('>II',t,len(args)));transcript.extend(struct.pack('>'+str(len(args))+'I',*args));transcript.extend(m.public_bytes)
                if t==g.CHILD:transcript.extend(g.data(m,args[2],12))
                if t in(g.PACKET,g.NODE):transcript.extend(g.data(m,args[0]if t==g.PACKET else args[2],5))
            final,calls,obs,packets=g.reference(initial,c,observe);transcript.extend(final.public_bytes)
            home=g.STACK+c.phase-128
            values=[c.view,0,c.seed&3,c.mutation,0,c.phase,c.seed,0,g.view(c),g.actor(c),home+0x6C,zlib.crc32(transcript),zlib.adler32(transcript),len(calls),g.U(c.mode),g.U(c.flag),c.heading,c.moving,c.route,c.slot,home]
            inp.write(struct.pack('<21I',*values))
            for p,n in ranges:inp.write(g.data(initial,p,n))
            exp.write(final.public_bytes)
    size=sum(n for _,n in ranges)
    harness=harness.replace('TABLES',tables).replace('PUBLIC_SIZE',str(size)).replace('CASE_COUNT',str(len(cases))).replace('QUEUE_B','0x%Xu'%g.child.QUEUE_B).replace('LINK_B','0x%Xu'%g.LINK_B).replace('NORMAL_COUNT','3')
    prefix='#include "native-shared-v31.h"\n'
    files={'native-shared-v31.h':header,'native-root-v31.c':prefix+root+'\n','native-child-v31.c':prefix+child+'\n',
      'native-query-v31.c':prefix+'void func_1510E950(s32,s32,s32,s32,s32,s32,s32,f32,f32,f32,f32,u16,s32,f32,f32,s32);\n'+query+'\n',
      'native-queue-v31.c':'#include <ultra64.h>\nextern u8 *D_800DC2B0;\n'+queue+'\n',
      'native-packet-v31.c':prefix+'void func_15169070(s32,s32,s32,u8);\n'+packet+'\n',
      'native-caller-v31.c':prefix+'__attribute__((noinline))void invokeActorPlacement(struct127*a,s32 m,s32 f){func_15085430(a,m,f);}\n',
      'native-harness-v31.c':prefix+harness}
    for n,t in files.items():p=O/n;assert not p.exists();p.write_text(t)
    result=dict(passed=True,cases=len(cases),public_bytes=size,cells=len(cells),chunks=len(chunks),input_bytes=input_path.stat().st_size,expected_bytes=expected_path.stat().st_size,
      source_SHA256=sha(O/'selected-source-v16.c'),files={n:sha(O/n)for n in files},source_installed=False,matching_credit=0)
    (O/'native-preparation-v31.json').write_text(json.dumps(result,indent=2)+'\n');return result

def compile_run(opt,root=None,label=None,negative=False):
    label=label or'native-v31-'+opt.lstrip('-');exe=O/(label+'.elf');assert not exe.exists()
    paths=[root or O/'native-root-v31.c']+[O/('native-'+s+'-v31.c')for s in('child','query','queue','packet','caller','harness')]
    cmd=native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch','-fno-builtin','-fno-tree-loop-distribute-patterns','-g']+list(map(str,paths))
    cmd+=['-Wl,--defsym,'+n+'=0x%X'%SYMBOLS[n]for n in dict(g.PUBLIC_GLOBALS+ (('D_800CC2D0',26*812),))]+['-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    output=O/(label+'-output.bin')
    with(O/'native-input-v31.bin').open('rb')as inp,output.open('xb')as out:q=subprocess.run([str(exe)],cwd=R,stdin=inp,stdout=out,stderr=subprocess.PIPE)
    (O/(label+'-stderr.log')).write_bytes(q.stderr);blob=output.read_bytes();report=struct.unpack('<8I',blob[-32:])if len(blob)>=32 else None
    if negative:assert q.returncode==42 and report and report[1]==1,(label,q.returncode,report,q.stderr)
    else:
        assert q.returncode==0 and report and report[0]==512 and report[1]==0,(label,q.returncode,report,q.stderr)
        assert blob[:-32]==(O/'native-final-expected-v31.bin').read_bytes(),('Direct final public bytes',label)
    result=dict(passed=True,label=label,exit=q.returncode,report=report,output_bytes=len(blob),command=cmd,source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='command'}),flush=True);return result

def main():
    assert not(O/'native-v31.json').exists();prepared=prepare();runs=[compile_run(opt)for opt in('-O0','-O2','-O3')]
    root=(O/'native-root-v31.c').read_text();controls=[]
    changes={
      'unsigned-coordinate':('(f32)coordinates[0]','(f32)(u16)coordinates[0]'),
      'wrong-coordinate':('coordinates[2]','coordinates[1]'),
      'wrong-context-restore':('D_800D154C = previousActor','D_800D154C = ((void)previousActor,actor)'),
      'wrong-heading-wrap':('> 180.0f','> 179.0f'),
      'wrong-turn-offset':('+ 0x4000','+ 0x2000'),
      'wrong-state-byte':('[0x23] = state','[0x23] = state >> 8'),
      'wrong-slot-stride':('slot = actor - D_800CC2D0','slot = (u32)((u8*)actor - (u8*)D_800CC2D0) / 816'),
      'wrong-late-Y-copy':('actor->unk1CC = actor->y_position','actor->unk1CC = actor->old_y_position'),
      'wrong-event-identity':('event.identity = actor->unique_id','event.identity = actor->unk127'),
      'wrong-event-opcode':('func_15169040((s32)&event, 4)','func_15169040((s32)&event, 5)'),
      'wrong-private-view-component':('&viewPosition)','(viewPosition.x=viewPosition.z,&viewPosition))')}
    for name,(before,after)in changes.items():
        assert root.count(before)==1,(name,root.count(before));p=O/('native-negative-v31-'+name+'.c');assert not p.exists();p.write_text(root.replace(before,after))
        controls.append(compile_run('-O2',root=p,label='native-v31-negative-'+name,negative=True))
    result=dict(passed=True,cases_per_profile=512,profiles=['O0','O2','O3'],native_executions=1536,effective_compiled_controls=len(controls),
      SDK32_separately_typed_caller_LTO_strict_aliasing_trapping_UBSan=True,actual_existing_camera_query_queue_and_event_C=True,
      complete_public_snapshots_CRC32_Adler32_and_final_bytes=True,private_vector_twelve_bytes_and_packet_five_bytes_checked=True,
      absolute_public_addresses_endian_schema_and_untyped_anonymous_backing=True,private_pointer_arguments_canonicalized_not_physical_native_frame=True,
      finite_RNE_numeric_domain_NaN_payloads_only_copied=True,source_installed=False,matching_credit=0,goal_status='active')
    (O/'native-v31.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
