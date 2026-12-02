"""Actual SDK32 C over typed records and real pointer-valued resource fields."""
import hashlib,json,struct,subprocess
from tools.experiments import game_record_resource_activation_15113c88_compile as r
from tools.experiments import game_record_resource_activation_15113c88_packet as target_packet
from tools.tests import game_record_resource_activation_15113c88_guest as g
from tools.experiments.game_record_resource_activation_15113c88_compile import BODY
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
RUNTIME=r'''
typedef struct {u8 pad0[0x4C],active,pad4D[2],flags,pad50[0x20],state,pad71[0x1A],players[4],pad8F[5];struct102 *resource;u8 pad98[8];} Record;
typedef char RecordSizeCheck[sizeof(Record)==160?1:-1];
typedef char ActiveOffsetCheck[__builtin_offsetof(Record,active)==0x4C?1:-1];
typedef char FlagsOffsetCheck[__builtin_offsetof(Record,flags)==0x4F?1:-1];
typedef char StateOffsetCheck[__builtin_offsetof(Record,state)==0x70?1:-1];
typedef char PlayersOffsetCheck[__builtin_offsetof(Record,players)==0x8B?1:-1];
typedef char ResourceOffsetCheck[__builtin_offsetof(Record,resource)==0x94?1:-1];
typedef char ResourceWidthCheck[sizeof(struct102)<=4096?1:-1];
typedef char SignatureCheck[__builtin_types_compatible_p(__typeof__(&func_15113C88),void(*)(void))?1:-1];
typedef char StatusSignatureCheck[__builtin_types_compatible_p(__typeof__(&func_150859AC),s32(*)(s16,s16))?1:-1];
typedef struct {s32 count,players;u32 suppress,mode,flags,state,active,mask,results,gate,has,success,mutation,alias,seed;u8 wanted[2560];s32 wantedCount,wantedPlayers;u32 wantedTable;u8 wantedSuppress,wantedMode,pad[2];u32 wantedHash,wantedCalls;} Row;
extern const Row rows[];
static Record recordsA[8] __attribute__((section(".test_records_a")));
static Record recordsB[8] __attribute__((section(".test_records_b")));
static struct102 resourceA __attribute__((section(".test_resource_a")));
static struct102 resourceB __attribute__((section(".test_resource_b")));
s32 D_800DBEF0,D_80082FA0;u8 *D_800DBEF4;u8 D_800C3658,D_800C35EA;
static const Row *row;static u32 calls,hash,error;
static void word(u32 v){hash=(hash^v)*16777619u;}
static void note(u32 id,const u32*a,u32 n){u32 i;word(id);for(i=0;i<n;i++)word(a[i]);calls++;}
static void effect(u32 id,u32 number){u32 bank,i,j;Record*p;
if(row->mutation&1){D_800DBEF0=2;D_80082FA0=2;D_800C3658=0;D_800C35EA=1;}
if(row->mutation&2)D_800DBEF4=row->alias==0?(u8*)recordsB:row->alias==1?(u8*)recordsA:(u8*)(recordsA+1);
if(row->mutation&4)for(bank=0;bank<2;bank++){p=bank?recordsB:recordsA;for(i=0;i<8;i++){p[i].active=1;p[i].flags^=0x11;p[i].resource=&resourceB;for(j=0;j<4;j++)p[i].players[j]=(u8)((i+number+j)&1);}}
if((row->mutation&8)&&id==2)for(bank=0;bank<2;bank++){p=bank?recordsB:recordsA;for(i=0;i<8;i++){p[i].flags=(p[i].flags^1)|0x10;p[i].active=0;p[i].state|=8;}}
}
s32 func_150859AC(s16 slot,s16 field){u32 a[2]={(u32)(s32)slot,(u32)(s32)field},n=calls;note(1,a,2);if(field||slot<0||slot>3)error=1;effect(1,n);return ((row->results>>((u16)slot&3))&1)?(row->seed&1?(s32)0x80000000u:1):0;}
s32 func_15022B08(s32 index,s32 category){u32 a[2]={(u32)index,(u32)category},n=calls;note(2,a,2);if(index<0||index>3||category)error=2;effect(2,n);return row->gate?-1:0;}
void *func_1510D970(s32 kind,void *owner,s32 mode,s32 flags,s32 variant){u32 a[5]={(u32)kind,(u32)owner,(u32)mode,(u32)flags,(u32)variant},n=calls,p=(u32)owner;note(3,a,5);
if(kind!=1||mode||flags!=1||variant||!((p>=0x30000&&p<0x30500&&(p-0x30000)%160==0)||(p>=0x34000&&p<0x34500&&(p-0x34000)%160==0)))error=3;
effect(3,n);return row->success?(row->seed&1?(void*)&resourceB:(void*)&resourceA):NULL;}
void func_1516972C(struct102 *resource){u32 a[1]={(u32)resource},n=calls;note(4,a,1);if(resource!=&resourceA&&resource!=&resourceB)error=4;effect(4,n);}
static int failure(u32 code,u32 number,u32 offset,u32 actual,u32 wanted){u32 info[5]={code,number,offset,actual,wanted};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(info),"d"(20):"memory");return code;}
static int run(void){u32 n,bank,i,j;Record *p;u8 *bytes;
if(sizeof(Row)!=2644||(u32)recordsA!=0x30000||(u32)recordsB!=0x34000||(u32)&resourceA!=0x50000||(u32)&resourceB!=0x51000)return 10;
for(n=0;n<ROW_COUNT;n++){row=rows+n;calls=error=0;hash=2166136261u;
for(bank=0;bank<2;bank++){p=bank?recordsB:recordsA;bytes=(u8*)p;for(i=0;i<1280;i++)bytes[i]=(u8)(bank*0x4000+i*29+row->seed*37+91);
for(i=0;i<8;i++){p[i].active=(u8)row->active;p[i].flags=(u8)row->flags;p[i].state=(u8)row->state;p[i].resource=row->has?&resourceA:NULL;for(j=0;j<4;j++)p[i].players[j]=(u8)((row->mask>>j)&1);}}
D_800DBEF0=row->count;D_80082FA0=row->players;D_800DBEF4=(u8*)recordsA;D_800C3658=(u8)row->suppress;D_800C35EA=(u8)row->mode;
func_15113C88();
if(error)return failure(20,n,0,error,0);if(hash!=row->wantedHash||calls!=row->wantedCalls)return failure(21,n,calls,hash,row->wantedHash);
if(D_800DBEF0!=row->wantedCount||D_80082FA0!=row->wantedPlayers||(u32)D_800DBEF4!=row->wantedTable||D_800C3658!=row->wantedSuppress||D_800C35EA!=row->wantedMode)return failure(22,n,0,(u32)D_800DBEF4,row->wantedTable);
for(bank=0;bank<2;bank++){bytes=(u8*)(bank?recordsB:recordsA);for(i=0;i<1280;i++)if(bytes[i]!=row->wanted[bank*1280+i])return failure(30,n,bank*1280+i,bytes[i],row->wanted[bank*1280+i]);}
}return 0;}
'''
def call_hash(calls):
 h=2166136261;ids={g.PLAYER:1,g.GATE:2,g.CREATE:3,g.REMOVE:4}
 for target,args in calls:
  for v in(ids[target],*args):h=((h^g.u32(v))*16777619)&0xFFFFFFFF
 return h
def packed(c):
 initial=g.fixture(c);wanted,calls=g.reference(initial,c);b=struct.pack('<ii13I',c.count,c.players,*[g.u32(getattr(c,n))for n in('suppress','mode','flags','state','active','mask','results','gate','has','success','mutation','alias','seed')])
 for base in(g.A,g.B):
  for slot in range(8):
   p=base+slot*160;part=bytearray(g.data(wanted,p,160));part[148:152]=part[148:152][::-1];b+=part
 b+=struct.pack('<iiIBB2xII',g.s32(g.read(wanted,g.COUNT)),g.s32(g.read(wanted,g.PLAYERS)),g.read(wanted,g.TABLE),g.read(wanted,g.SUPPRESS,1),g.read(wanted,g.MODE,1),call_hash(calls),len(calls));assert len(b)==2644;return b
def main():
 target_packet.prepare()
 current=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();assert BODY.rstrip()in current
 cases=list(g.corpus());blob=b''.join(packed(c)for c in cases);fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob);asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 variants=[('selected',BODY)]
 for name,a,b in(('wrong-required-bit','(record[0x4F] & 1))','!(record[0x4F] & 1))'),('wrong-player-byte','record[0x8B + player]','record[0x8C + player]'),('wrong-create-variant','func_1510D970(1, record, 0, 1, 0)','func_1510D970(1, record, 0, 1, 1)'),('wrong-record-stride','offset += 0xA0','offset += 0xA4'),('lost-captured-record','*(struct102 **)(record + 0x94) = NULL;','*(struct102 **)(D_800DBEF4 + offset + 0x94) = NULL;'),('wrong-empty-guard','if (D_800DBEF0 > 0)','if (D_800DBEF0 >= 0)')):
  assert a in BODY;variants.append((name,BODY.replace(a,b)))
 placement=['-Wl,--section-start=.test_records_a=0x30000','-Wl,--section-start=.test_records_b=0x34000','-Wl,--section-start=.test_resource_a=0x50000','-Wl,--section-start=.test_resource_b=0x51000'];results=[]
 for label,body in variants:
  for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
   src=r.O/('replay-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text('#include <ultra64.h>\nextern s32 D_800DBEF0,D_80082FA0;\nextern u8 *D_800DBEF4;\n'+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
   q=subprocess.run(native_command(opt,True)+['-fstrict-aliasing','-fno-inline',*placement,str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True);(r.O/('replay-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not q.stderr,(label,opt,q.stderr)
   assert(q.returncode==0)==(label=='selected'),(label,opt,q.returncode,struct.unpack('<5I',q.stdout)if len(q.stdout)==20 else q.stdout)
   if label=='selected':assert not q.stdout
   results.append(dict(variant=label,optimization=opt,exit=q.returncode))
 q=dict(function=r.FN,cases=len(cases),executions=3*len(cases),actual_typed_SDK32_C=True,UBSan_strict_aliasing_no_inline=True,record_size_field_offsets_and_helper_signature_static_assertions=True,real_mapped_typed_records_and_resource_objects=True,all16_record_bytes_and_five_live_globals_checked=True,call_argument_hash_and_count_checked=True,helper_mutation_modes=16,table_alias_placements=3,effective_C_controls=6,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0,scope='Valid typed 160-byte records, SDK32 pointers and up to four player-byte fields; callbacks implement the independently modeled ordinary ABI effects')
 (r.O/'replay-native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
