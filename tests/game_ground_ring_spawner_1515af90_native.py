"""Compile the exact typed C against initialized-byte native32 service fixtures."""
import hashlib,json,struct,subprocess
from tools.experiments import game_ground_ring_spawner_1515af90_compile as r
from tools.experiments import game_ground_ring_spawner_1515af90_packet as target_packet
from tools.tests import game_ground_ring_spawner_1515af90_guest as g
from tools.experiments.game_ground_ring_spawner_1515af90_compile import DECL,BODY
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
RUNTIME=r'''
typedef struct {u32 target,count,args[8],lo[2],hi[2];u8 observed[2][48];u32 payload[6];} Call;
typedef struct {u32 slot,seed,mutation,gate,angle,duration,sample,hit1,hit2,allocated,count,wantedGlobal;u32 initial[8],wanted[8];u8 output[256],wantedOutput[256];Call calls[12];} Row;
extern const Row rows[ROW_COUNT];
typedef char ABI[(sizeof(void*)==4&&sizeof(Call)==176&&sizeof(Row)==2736&&sizeof(struct108)==0x9A0&&sizeof(HeightResult71820)==36&&sizeof(GroundQuery1515AF90)==48&&sizeof(GroundWorkspace1515AF90)==148&&__builtin_offsetof(GroundWorkspace1515AF90,payload)==124)?1:-1];
static struct108 players[4],others[4];struct108*D_800DBFF0;
static union {u32 align;u8 bytes[256];} outputStorage;
f32 D_800A6420,D_800A6424,D_800A6428,D_800A642C,D_800A6430,D_800A6434;
static const Row*current;static u32 ordinal,error,randomIndex,realIndex,queryIndex;
static u8*queries[2];static u32 queryCount,queryFull[2],queryGuest[2];static const u8*payloadAddress;static u32 payloadGuest;
static void copybytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 word(const void*p){u32 v;copybytes(&v,p,4);return v;}
static void setword(void*p,u32 v){copybytes(p,&v,4);}
static f32 number(u32 v){f32 f;copybytes(&f,&v,4);return f;}
static u32 fbits(f32 f){return word(&f);}
static u32 address(const void*p){u32 a=(u32)p,i;
 if(a>=(u32)outputStorage.bytes&&a<(u32)outputStorage.bytes+256)return 0x70000u+a-(u32)outputStorage.bytes;
 for(i=0;i<queryCount;i++)if(a>=(u32)queries[i]&&a<(u32)queries[i]+48)return queryGuest[i]+a-(u32)queries[i];
 if(payloadAddress&&a>=(u32)payloadAddress&&a<(u32)payloadAddress+24)return payloadGuest+a-(u32)payloadAddress;
 return a;
}
static u32 wordOffset(u32 i){return i<16||(i>=36&&i<40)||(i>=44&&i<48);}
static u8 canonical(const u8*p,u32 i){if(wordOffset(i)){u32 v=word(p+(i&~3u));return (u8)(v>>(24-8*(i&3)));}return p[i];}
static u32 initialized(u32 i){return i<16||(i>=36&&i<42)||(i>=44&&i<48);}
static void record(u32 target,u32 n,const u32*a){u32 i,j,lo,hi;const Call*c;
 if(ordinal>=current->count){error=1;return;}c=current->calls+ordinal;
 if(c->target!=target||c->count!=n)error=2;for(i=0;i<n;i++)if(c->args[i]!=a[i])error=3;
 for(i=0;i<2;i++){lo=hi=0;if(i<queryCount)for(j=0;j<48;j++)if(queryFull[i]||initialized(j)){
  if(j<32)lo|=1u<<j;else hi|=1u<<(j-32);
  if(canonical(queries[i],j)!=c->observed[i][j])error=4;
 }if(lo!=c->lo[i]||hi!=c->hi[i])error=5;}
 if(target==0x10022EC0u)for(i=0;i<6;i++)if(word(payloadAddress+4*i)!=c->payload[i])error=6;
 ordinal++;
}
static void nativeize(u8*p){u32 i,v;for(i=0;i<48;i+=4)if(wordOffset(i)){v=(u32)p[i]<<24|(u32)p[i+1]<<16|(u32)p[i+2]<<8|p[i+3];setword(p+i,v);}}
static void effect(void){u32 i,j,n=ordinal;struct108*p;
 if(current->mutation&1){for(i=0;i<2;i++){p=(i?others:players)+current->slot;
  p->unk2F8=current->seed*.125f+n*.75f;p->unk2FC=100.f+current->seed*.25f+n;p->unk300=-20.f-current->seed*.125f-n;p->unk380=((s32)current->seed-127)*1.25f+n;
 }D_800DBFF0=(n&1)?others:players;}
 if(current->mutation&2)for(i=0;i<queryCount;i++){for(j=0;j<48;j++)queries[i][j]=(u8)(current->seed+n*11+j*3);nativeize(queries[i]);queryFull[i]=1;}
}
s32 func_150ADA20(void){u32 v;record(0x150ADA20u,0,0);effect();v=randomIndex==0?current->gate:randomIndex==1?current->angle:current->duration;randomIndex++;return(s32)v;}
f32 func_150ADA68(void){u32 v;record(0x150ADA68u,0,0);effect();v=realIndex++?0x3F700000u:current->sample;return number(v);}
extern const u32 sineTable[65];
f32 func_151423D8(u8 angle){u32 a[1],i,v;a[0]=angle;record(0x151423D8u,1,a);effect();i=(angle&64)?64-(angle&63):(angle&63);v=sineTable[i];if((angle&192)!=0&&(angle&192)!=192)v^=0x80000000u;return number(v);}
s32 func_1504697C(f32*position,u16 selector,f32 threshold,HeightResult71820*result){u32 a[4],i,v,index=queryIndex++;u8*p=(u8*)position;
 if(queryCount>=2){error=7;return 0;}queries[queryCount]=p;queryFull[queryCount]=0;queryGuest[queryCount]=current->calls[ordinal].args[0];queryCount++;
 a[0]=address(position);a[1]=selector;a[2]=fbits(threshold);a[3]=address(result);record(0x1504697Cu,4,a);effect();
 for(i=0;i<36;i++)((u8*)result)[i]=(u8)(current->seed+index*17+i*7);
 for(i=24;i<=32;i+=8){u8*q=(u8*)result+i;v=(u32)q[0]<<24|(u32)q[1]<<16|(u32)q[2]<<8|q[3];setword(q,v);}
 result->height=current->seed*.125f+17.f+index*3.5f;queryFull[queryCount-1]=1;return(s32)(index?current->hit2:current->hit1);
}
struct260*func_151491F4(s16 lifetime,s8 first,s8 kind,u8 enabled,u8 flags,s32 size,u8 priority,s32 context){u32 a[8];a[0]=(u32)(s32)lifetime;a[1]=(u32)(s32)first;a[2]=(u32)(s32)kind;a[3]=enabled;a[4]=flags;a[5]=size;a[6]=priority;a[7]=context;record(0x151491F4u,8,a);effect();return current->allocated?(struct260*)outputStorage.bytes:0;}
void*memcpy(void*d,const void*s,size_t n){u32 a[3];payloadAddress=s;payloadGuest=current->calls[ordinal].args[1];a[0]=address(d);a[1]=address(s);a[2]=n;record(0x10022EC0u,3,a);effect();copybytes(d,s,n);return d;}
static int run(void){u32 n,i,j;struct108*p;
 D_800A6420=number(0x3F360B61u);D_800A6424=number(0x44EDE000u);D_800A6428=number(0x46985800u);D_800A642C=D_800A6430=number(0xC61C4000u);D_800A6434=number(0x3A83126Fu);
 for(n=0;n<ROW_COUNT;n++){current=rows+n;D_800DBFF0=players;
  for(i=0;i<2;i++){p=(i?others:players)+current->slot;for(j=0;j<3;j++)setword((u8*)p+0x2F8+4*j,current->initial[i*4+j]);setword(&p->unk380,current->initial[i*4+3]);}
  copybytes(outputStorage.bytes,current->output,256);ordinal=error=randomIndex=realIndex=queryIndex=queryCount=0;payloadAddress=0;for(i=0;i<2;i++)queries[i]=0;
  func_1515AF90((s16)current->slot);
  if(error)return 20+error;if(ordinal!=current->count)return 30;
  if((D_800DBFF0==others)!=current->wantedGlobal)return 31;
  for(i=0;i<2;i++){p=(i?others:players)+current->slot;for(j=0;j<3;j++)if(word((u8*)p+0x2F8+4*j)!=current->wanted[i*4+j])return 32;if(word(&p->unk380)!=current->wanted[i*4+3])return 33;}
  for(i=0;i<256;i++)if(outputStorage.bytes[i]!=current->wantedOutput[i])return 34;
 }return 0;
}
'''
def native_output(blob):
 a=bytearray(blob)
 for i in range(40,64,4):a[i:i+4]=a[i:i+4][::-1]
 return a
def row(c):
 initial=g.fixture(c);wanted,s=g.reference(initial,c);g.compare(c,[('original',g.streams()[0][1])])
 b=bytearray(struct.pack('<12I',g.u32(c.slot),c.seed,c.mutation,c.gate,c.angle,c.duration,c.sample,g.u32(c.hit1),g.u32(c.hit2),c.allocated,len(s.calls),int(g.read(wanted,g.GLOBAL)==g.u32(g.OTHER-g.s16(c.slot)*0x9A0))))
 for m in(initial,wanted):
  b+=struct.pack('<8I',*(g.read(m,p+off)for p in(g.PLAYER,g.OTHER)for off in(0x2F8,0x2FC,0x300,0x380)))
 b+=native_output(g.data(initial,g.OUTPUT,256));b+=native_output(g.data(wanted,g.OUTPUT,256))
 for n in range(12):
  target,args=s.calls[n]if n<len(s.calls)else(0,());snap,payload=s.obs[n]if n<len(s.obs)else((),b'');lo=[0,0];hi=[0,0];obs=[bytearray(48),bytearray(48)]
  for i,(p,values)in enumerate(snap):
   for at,v in values:
    (lo if at<32 else hi)[i]|=1<<(at if at<32 else at-32);obs[i][at]=v
  b+=struct.pack('<14I',target,len(args),*args,*([0]*(8-len(args))),*lo,*hi)+obs[0]+obs[1]+struct.pack('<6I',*(struct.unpack('>6I',payload)if payload else(0,)*6))
 assert len(b)==2736,len(b)
 return b
def main():
 target_packet.prepare()
 cases=[c for c in g.corpus()if 0<=c.slot<4];blob=b''.join(row(c)for c in cases);fixture=r.O/'replay-ground-native-rows.bin';fixture.write_bytes(blob)
 table=struct.unpack('>65I',g.table_bytes());asm=r.O/'replay-ground-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.global sineTable\nsineTable:\n'+''.join('.long '+hex(v)+'\n'for v in table)+'.section .note.GNU-stack,"",@progbits\n')
 selected=DECL+BODY;current=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'typed-selected-source.c').read_text();assert selected.rstrip()in current
 variants=[('selected',selected)];results=[]
 for name,old,new in(('wrong-ring-radius','+ 107.0f','+ 106.0f'),('wrong-angular-range','% 41U','% 40U'),('wrong-lower-height','+ -250.0f','+ -249.0f'),('missing-unused-random','        func_150ADA68(); /* Retail','        /* Retail'),('wrong-payload-size','created + 0x28, &work.payload, 24','created + 0x28, &work.payload, 20'),('wrong-allocation-kind',', -1, 12, 1, 7, 24,',', -1, 11, 1, 7, 24,')):
  assert old in selected,name;variants.append((name,selected.replace(old,new)))
 for label,body in variants:
  for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
   src=r.O/('replay-ground-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text('#include <ultra64.h>\n'+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
   q=subprocess.run(native_command(opt,True)+['-Wno-unused-variable','-fstrict-aliasing','-fno-inline',str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True)
   (r.O/('replay-ground-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not(q.stdout or q.stderr),(label,opt,q.stdout,q.stderr)
   assert(q.returncode==0)==(label=='selected'),(label,opt,q.returncode);results.append(dict(variant=label,optimization=opt,exit=q.returncode))
 report=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,effective_C_controls=len(variants)-1,actual_typed_C=True,SDK32_UBSan_strict_aliasing_no_inline=True,initialized_query_bytes_only_observed=True,full_payload_allocation_arguments_and_public_state_checked=True,all_native_rows_original_ISA_checked=True,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-ground-semantic-native.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
