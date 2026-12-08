"""SDK32 execution of final C with canonical complete public memory and real caller."""
from tools.experiments.game_player_record_setup_150054c4_match import *
import tools.tests.game_player_record_setup_150054c4_match_guest as g
FIELDS=[
 (0x02C,'s32','unk2C',4),(0x084,'s32','unk84',4),(0x0DC,'s32','unkDC',4),
 (0x134,'s32','unk134',4),(0x1B4,'s16','unk1B4',2),(0x1B6,'u16','unk1B6[21]',42),
 (0x1E0,'s16','unk1E0',2),(0x238,'s32','unk238',4),(0x23C,'u8','unk23C',1),
 (0x23D,'u8','unk23D',1),(0x240,'s32','unk240',4),(0x24C,'f32','unk24C',4),
 (0x250,'f32','unk250',4),(0x26C,'f32','unk26C',4),(0x272,'s16','unk272',2),
 (0x2A4,'f32','unk2A4',4),(0x2A8,'f32','unk2A8',4),(0x2AC,'f32','unk2AC',4),
 (0x2B0,'f32','unk2B0',4),(0x2B4,'f32','unk2B4',4),(0x2B8,'f32','unk2B8',4),
 (0x2BC,'PlayerSetupVector','unk2BC',12),(0x2E0,'PlayerSetupVector','unk2E0',12),
 (0x2EC,'PlayerSetupVector','unk2EC',12),(0x2F8,'PlayerSetupVector','unk2F8',12),
 (0x364,'f32','unk364',4),(0x368,'s16','unk368',2),(0x384,'f32','unk384',4),
 (0x3A0,'f32','unk3A0',4),(0x3A8,'f32','unk3A8',4),(0x3CC,'s16','unk3CC',2),
 (0x3D0,'struct127 *','unk3D0',4),(0x3D4,'struct127 *','unk3D4',4),
 (0x3E0,'f32','unk3E0',4),(0x3E8,'u8','unk3E8',1),(0x3F4,'f32','unk3F4',4),
 (0x3F8,'f32','unk3F8',4),(0x5CC,'f32','unk5CC',4),(0x5D4,'f32','unk5D4',4),
 (0x5D8,'f32','unk5D8',4),(0x5F0,'s32','unk5F0',4),(0x5FA,'s16','unk5FA',2),
 (0x5FC,'u16','unk5FC',2),(0x5FE,'s16','unk5FE',2),(0x674,'f32','unk674',4),
 (0x67C,'f32','unk67C',4),(0x7BC,'f32','unk7BC',4),(0x7CC,'s32','unk7CC',4),
 (0x7E8,'f32','unk7E8',4),(0x86C,'f32','unk86C',4),(0x8BC,'s32','unk8BC',4)]
from dataclasses import fields,replace
import ast,re,zlib,resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
from tools.tests.test_game_projected_packet_draw import native_command

def span(text,name):
    # Reuse the exact accepted pure extractor without importing its fixture side effects.
    module=ast.parse((TOOLROOT/'tests/game_player_storage_setup_15005290_match_native.py').read_text())
    node=next(n for n in module.body if isinstance(n,ast.FunctionDef)and n.name=='span')
    env={'re':re};exec(compile(ast.get_source_segment(
        (TOOLROOT/'tests/game_player_storage_setup_15005290_match_native.py').read_text(),node),
        '<accepted-native-span>','exec'),env)
    return env['span'](text,name)

GLOBAL_C=r'''
#define PLACE(name,n) __attribute__((section(name),aligned(n),used,externally_visible))
u8 countBefore[16] PLACE(".n295count",4)={0};
s32 D_800BE624 PLACE(".n295count",4)=0;
u8 countAfter[16] PLACE(".n295count",4)={0};
u8 levelBefore[16] PLACE(".n295level",4)={0};
struct104 *D_800B0DF0 PLACE(".n295level",4)=0;
u8 levelAfter[16] PLACE(".n295level",4)={0};
u8 auxBefore[16] PLACE(".n295aux",4)={0};
void *D_800BE2B0[4] PLACE(".n295aux",4)={0};
u8 auxAfter[16] PLACE(".n295aux",4)={0};
u8 statusBefore[16] PLACE(".n295status",4)={0};
s32 D_80089520 PLACE(".n295status",4)=0;
s32 D_80089524[4] PLACE(".n295status",4)={0};
s32 D_80089534[4] PLACE(".n295status",4)={0};
u8 statusAfter[16] PLACE(".n295status",4)={0};
u8 flagBefore[16] PLACE(".n295flag",1)={0};
u8 D_800C3671 PLACE(".n295flag",1)=0;
u8 flagAfter[16] PLACE(".n295flag",1)={0};
u8 floatBefore[16] PLACE(".n295float",4)={0};
f32 D_800959E0 PLACE(".n295float",4)=0;
f32 D_800959E4 PLACE(".n295float",4)=0;
f32 D_800959E8 PLACE(".n295float",4)=0;
f32 D_800959EC PLACE(".n295float",4)=0;
u8 floatAfter[16] PLACE(".n295float",4)={0};
u8 objectBefore[32] PLACE(".n295objects",4)={0};
struct127 D_800CC2D0[26] PLACE(".n295objects",4)={0};
u8 objectAfter[32] PLACE(".n295objects",4)={0};
'''
HARNESS_C=r'''
typedef struct {u32 guest,size;u8 *host;} Segment;
typedef struct {u32 guest,size,kind;} Chunk;
typedef struct {u32 data[12],crc,adler;} Fixture;
enum {RECORD_SLOT,ARENA,INDEX,KEY,MODE,SCALE,LEVEL_COUNT,ALIAS,MUTATION,SELECTOR,PHASE,SEED};
extern u8 countBefore[],countAfter[],levelBefore[],levelAfter[],auxBefore[],auxAfter[];
extern u8 statusBefore[],statusAfter[],flagBefore[],flagAfter[],floatBefore[],floatAfter[];
extern u8 objectBefore[],objectAfter[];
void invokePlayerSetup(void *,u32,s32,s32);
PATTERN_TABLE
CHUNK_TABLE
FILL_TABLE
FIXTURE_TABLE
CRC_TABLE
static Segment segments[13];
static u8 *arenaBoxes[2],*actorBoxes[2],*levelBoxes[2],*record;
static u8 publicBuffer[PUBLIC_BYTES];
static const Fixture *cur;
static u32 currentIndex,completed,bad,events,crc,adlerA,adlerB,popCount;
static void raw_write(const void *ptr,u32 n) {
 const u8 *p=ptr;
 while(n){u32 wrote;
  __asm__ volatile("int $0x80":"=a"(wrote):"0"(4),"b"(1),"c"(p),"d"(n):"memory");
  if(!wrote||wrote>n){__asm__ volatile("int $0x80"::"a"(1),"b"(83):"memory");__builtin_unreachable();}
  p+=wrote;n-=wrote;
 }
}
__attribute__((noreturn)) static void stop(u32 code) {
 u32 report[8]={completed,bad,events,currentIndex,crc^0xFFFFFFFFUL,
  (adlerB<<16)|adlerA,cur?cur->crc:0,cur?cur->adler:0};
 raw_write(report,sizeof(report));
 __asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();
}
static u8 *allocate(u32 n) {
 u32 args[6]={0,(n+4095)&~4095UL,3,0x22,0xFFFFFFFFUL,0},p;
 __asm__ volatile("int $0x80":"=a"(p):"0"(90),"b"(args):"memory");
 if(p>=0xFFFFF001UL){bad=80;stop(80);}return (u8 *)p;
}
static u8 *physical(u32 guest) {
 u32 i;
 for(i=0;i<13;i++)if(guest>=segments[i].guest&&guest-segments[i].guest<segments[i].size)
  return segments[i].host+(guest-segments[i].guest);
 bad=81;stop(81);
}
static u32 guest_pointer(const void *ptr) {
 u32 p=(u32)ptr,i,b;
 for(i=0;i<13;i++){b=(u32)segments[i].host;
  if(p>=b&&p-b<segments[i].size)return segments[i].guest+(p-b);}
 return p;
}
static u32 host_pointer(u32 p) {
 u32 i;
 for(i=0;i<13;i++)if(p>=segments[i].guest&&p-segments[i].guest<segments[i].size)
  return (u32)(segments[i].host+p-segments[i].guest);
 return p;
}
static u32 le(const u8 *p,u32 n) {u32 v=0,i;for(i=0;i<n;i++)v|=(u32)p[i]<<(8*i);return v;}
static u32 be(const u8 *p,u32 n) {u32 v=0,i;for(i=0;i<n;i++)v=(v<<8)|p[i];return v;}
static void store(u8 *p,u32 v,u32 n) {u32 i;for(i=0;i<n;i++)p[i]=(u8)(v>>(8*i));}
static u32 value(const Fixture *c,u32 field){return c->data[field];}
static void hash_byte(u8 v) {
 crc=(crc>>8)^crcTable[(crc^v)&255];adlerA+=v;if(adlerA>=65521)adlerA-=65521;
 adlerB+=adlerA;if(adlerB>=65521)adlerB-=65521;
}
static void hash_word(u32 v) {hash_byte((u8)(v>>24));hash_byte((u8)(v>>16));hash_byte((u8)(v>>8));hash_byte((u8)v);}
static void snapshot(void) {
 u32 i,j,k=0,v;u8 *p;const Chunk *c;
 for(i=0;i<sizeof(chunks)/sizeof(chunks[0]);i++){
  c=&chunks[i];p=physical(c->guest);
  if(c->kind){v=le(p,c->size);if(c->kind==3)v=guest_pointer((void*)v);
   for(j=0;j<c->size;j++)publicBuffer[k++]=(u8)(v>>(8*(c->size-j-1)));
  }else for(j=0;j<c->size;j++)publicBuffer[k++]=p[j];
 }
 if(k!=sizeof(publicBuffer)){bad=82;stop(82);}
 for(i=0;i<k;i++)hash_byte(publicBuffer[i]);
}
static void event(u32 target,u32 n,const u32 *args) {
 u32 i;events++;hash_word(target);hash_word(n);for(i=0;i<n;i++)hash_word(args[i]);snapshot();
}
static u8 *actor_pointer(u32 slot) {
 switch(value(cur,ALIAS)){
 case 0:return actorBoxes[0]+32;
 case 1:return actorBoxes[1]+32;
 case 2:return (u8*)&D_800CC2D0[slot];
 default:return (u8*)&D_800CC2D0[(slot+1)&3];
 }
}
static void effect(u32 t,const u32 *args) {
 u32 i,j,slot=record[0x23D],seed=value(cur,SEED),m=value(cur,MUTATION);
 static const u32 positions[4]={0x2A4,0x2A8,0x2AC,0x3A0};
 static const u32 vectors[6]={0x2BC,0x2C0,0x2C4,0x2F8,0x2FC,0x300};
 if(t==0x151239CCUL){
  j=args[1];if(j>=21||args[0]!=guest_pointer(record)||j!=popCount++){bad=1;stop(42);}
  store(record+0x1B6+2*j,0x8000+j*37+seed,2);
  if(m&1)record[0x23D]=(value(cur,INDEX)+j+seed)&3;
  if(m&2)store((u8*)&D_800BE624,value(cur,SCALE)^((j+1)*0x80000001UL),4);
 }else if(t==0x15124B18UL){
  for(i=0;i<4;i++)store(record+positions[i],patterns[(seed+i)&15],4);
  store(record+0x5F0,0x10203041UL*seed,4);
  if(m&4)D_800B0DF0=(struct104*)(levelBoxes[1]+32);
 }else if(t==0x15124AB4UL){
  if(m&8)for(i=0;i<3;i++)store(record+positions[i],patterns[(seed+i+7)&15],4);
 }else if(t==0x15125394UL){if(m&16)record[0x23D]=(slot+1)&3;
 }else if(t==0x1512D66CUL){
  if(m&16)record[0x23D]=(slot+2)&3;
  for(i=0;i<4;i++)D_800CC2D0[i].unk31C=(struct126*)actor_pointer((i+seed)&3);
 }else if(t==0x151298C0UL){
  if(args[0]!=guest_pointer(record)||args[1]!=(u32)(s32)(s16)value(cur,KEY)){bad=2;stop(42);}
  store(record+0x3A0,patterns[(seed+3)&15],4);
  if(m&64)store(record+0x3D4,(u32)actor_pointer((slot+1)&3),4);
 }else if(t==0x1512D6F0UL){
  for(i=0;i<6;i++)store(record+vectors[i],patterns[(seed+i+4)&15],4);
 }else if(t==0x15125924UL){
  store(record+0x3A0,patterns[(seed+9)&15],4);
  if(m&128)store(record+0x3D0,(u32)&D_800CC2D0[(slot+1)&3],4);
 }else if(t==0x15085430UL){
  if(args[0]!=guest_pointer((void*)le(record+0x3D0,4))||args[1]!=value(cur,MODE)||args[2]){bad=3;stop(42);}
  if(m&256)record[0x23D]=(slot+3)&3;
  if(m&32)for(i=0;i<4;i++)D_800BE2B0[i]=(void*)(0xC0000UL+0x100*i+seed*4);
 }else{
  if(t!=0x15005A60UL||args[0]!=guest_pointer(record)||args[1]!=(u32)(s32)(s16)value(cur,KEY)){bad=4;stop(42);}
  for(i=0;i<6;i++)store(record+vectors[i],patterns[(seed+i+11)&15],4);
  if(m&256)record[0x23D]=(slot+1)&3;
  if(m&512)for(i=0;i<4;i++)D_800BE2B0[i]=(void*)(0xD0000UL+0x100*i+seed*4);
 }
}
void bzero(void *p,int n) {
 u32 a[2]={guest_pointer(p),(u32)n},i;event(0x100226F0UL,2,a);
 if(p!=record||n<0||n>0x9A0){bad=5;stop(42);}
 for(i=0;i<(u32)n;i++)((u8*)p)[i]=0;
}
static void unary(u32 t,void *p) {
 u32 a[1]={guest_pointer(p)};
 if(p!=record){bad=6;stop(42);}event(t,1,a);effect(t,a);
}
s32 func_151239CC(struct108 *p,s32 state){u32 a[2]={guest_pointer(p),(u32)state};
 event(0x151239CCUL,2,a);effect(0x151239CCUL,a);return 0x12345678L;}
void func_15124B18(struct108 *p){unary(0x15124B18UL,p);}
void func_15124AB4(struct108 *p){unary(0x15124AB4UL,p);}
void func_15125394(struct108 *p){unary(0x15125394UL,p);}
void func_1512D66C(u8 *p){unary(0x1512D66CUL,p);}
void func_1512D6F0(u8 *p){unary(0x1512D6F0UL,p);}
void func_15125924(struct108 *p){unary(0x15125924UL,p);}
void func_151298C0(struct108 *p,s32 key){u32 a[2]={guest_pointer(p),(u32)key};
 event(0x151298C0UL,2,a);effect(0x151298C0UL,a);}
s32 func_15085430(struct127 *p,s32 mode,s32 flag){u32 a[3]={guest_pointer(p),(u32)mode,(u32)flag};
 event(0x15085430UL,3,a);effect(0x15085430UL,a);return 0x87654321UL;}
void func_15005A60(struct108 *p,s32 key){u32 a[2]={guest_pointer(p),(u32)key};
 event(0x15005A60UL,2,a);effect(0x15005A60UL,a);}
static void initialize_segments(void) {
 u32 i;
 for(i=0;i<2;i++){arenaBoxes[i]=allocate(4*0x9A0+64);actorBoxes[i]=allocate(0x32C+64);levelBoxes[i]=allocate(192);}
 if(sizeof(s32)!=4||sizeof(u32)!=4||sizeof(void*)!=4||sizeof(struct108)!=0x9A0||
    sizeof(PlayerSetupView)!=0x9A0||sizeof(struct127)!=0x32C||
    __builtin_offsetof(PlayerSetupActorView,unk18C)!=0x18C){bad=84;stop(84);}
 if((u8*)&D_800BE624!=countBefore+16||countAfter!=(u8*)&D_800BE624+4||
    (u8*)&D_800B0DF0!=levelBefore+16||levelAfter!=(u8*)&D_800B0DF0+4||
    (u8*)D_800BE2B0!=auxBefore+16||auxAfter!=(u8*)D_800BE2B0+16||
    (u8*)&D_80089520!=statusBefore+16||(u8*)D_80089524!=statusBefore+20||
    (u8*)D_80089534!=statusBefore+36||statusAfter!=statusBefore+52||
    &D_800C3671!=flagBefore+16||flagAfter!=flagBefore+17||
    (u8*)&D_800959E0!=floatBefore+16||(u8*)&D_800959E4!=floatBefore+20||
    (u8*)&D_800959E8!=floatBefore+24||(u8*)&D_800959EC!=floatBefore+28||
    floatAfter!=floatBefore+32||(u8*)D_800CC2D0!=objectBefore+32||
    objectAfter!=(u8*)D_800CC2D0+26*0x32C){bad=85;stop(85);}
 SEGMENT_INITIALIZERS
}
static void setup(void) {
 u32 i,j,v,seed=value(cur,SEED);u8 *p;const Chunk *c;
 for(i=0;i<sizeof(fills)/sizeof(fills[0]);i++)
  for(j=0;j<fills[i].size;j++)*physical(fills[i].guest+j)=(u8)(j*29+seed*11+90);
 /* Convert every typed field's initial guest representation to SDK32 host. */
 for(i=0;i<sizeof(chunks)/sizeof(chunks[0]);i++){c=&chunks[i];if(!c->kind)continue;
  p=physical(c->guest);v=be(p,c->size);if(c->kind==3)v=host_pointer(v);store(p,v,c->size);}
 record=arenaBoxes[value(cur,ARENA)]+32+value(cur,RECORD_SLOT)*0x9A0;
 for(i=0;i<26;i++){D_800CC2D0[i].camera=(struct108*)record;
  D_800CC2D0[i].unk31C=(struct126*)actor_pointer(i&3);}
 for(i=0;i<4;i++)D_800BE2B0[i]=(void*)(0xB0000UL+0x100*i+seed*4);
 store((u8*)&D_800BE624,value(cur,SCALE),4);D_800B0DF0=(struct104*)(levelBoxes[0]+32);
 store(levelBoxes[0]+34,value(cur,LEVEL_COUNT),2);store(levelBoxes[1]+34,value(cur,LEVEL_COUNT)^0xFFFFUL,2);
 levelBoxes[0][32+0xE]=levelBoxes[1][32+0xE]=(u8)value(cur,SELECTOR);
 CONSTANT_INITIALIZERS
 crc=0xFFFFFFFFUL;adlerA=1;adlerB=events=popCount=bad=0;
}
__attribute__((force_align_arg_pointer)) void _start(void) {
 initialize_segments();
 for(currentIndex=0;currentIndex<sizeof(fixtures)/sizeof(fixtures[0]);currentIndex++){
  cur=&fixtures[currentIndex];setup();
  invokePlayerSetup(record,value(cur,INDEX),(s32)value(cur,KEY),(s32)value(cur,MODE));
  snapshot();
  if(events!=31||popCount!=21||(crc^0xFFFFFFFFUL)!=cur->crc||((adlerB<<16)|adlerA)!=cur->adler){bad=7;stop(42);}
  raw_write(publicBuffer,sizeof(publicBuffer));completed++;
 }
 currentIndex--;stop(0);
}
'''
def corpus():
    base=list(g.corpus());yield from base
    for i in range(512-len(base)):
        n=i+len(base);c=base[i%len(base)]
        yield replace(c,record_slot=n&3,arena=(n>>2)&1,index=g.U((n&3)+n*0x80000100),
            key=g.U(n*0x10208001),mode=g.U(0x87654321+n*0x80010001),scale=g.U(n*0x80000101),
            level_count=(n*193)&65535,alias=(n>>4)&3,mutation=n&1023,selector=n%27,seed=n)
def schema(addresses):
    typed={}
    def add(at,n,kind):
        assert all(at+i in addresses for i in range(n))
        assert not any(p<=at<p+size or at<=p<at+n for p,(size,k)in typed.items())
        typed[at]=(n,kind)
    for base in(g.ARENA_A,g.ARENA_B):
        for slot in range(4):
            record=base+slot*g.RECORD
            for off,kind,name,size in FIELDS:
                if size==1:continue
                width=2 if kind in('s16','u16')else 4
                flag=3 if '*'in kind else 1
                for n in range(size//width):add(record+off+n*width,width,flag)
    for base,count in((g.SYMBOLS['D_800CC2D0'],26),(g.ACTOR_A,1),(g.ACTOR_B,1)):
        for i in range(count):
            for off,kind in((0x18C,1),(0x318,3),(0x31C,3)):add(base+i*g.ACTOR+off,4,kind)
    for base in(g.LEVEL_A,g.LEVEL_B):add(base+2,2,1)
    for name,n in g.GLOBALS:
        if n==1:continue
        kind=3 if name in('D_800B0DF0','D_800BE2B0')else 1
        for i in range(n//4):add(g.SYMBOLS[name]+4*i,4,kind)
    ordered=sorted(addresses);chunks=[];i=0
    while i<len(ordered):
        at=ordered[i]
        if at in typed:
            n,kind=typed[at];assert ordered[i:i+n]==list(range(at,at+n))
        else:
            n=1;kind=0
            while i+n<len(ordered)and ordered[i+n]==at+n and ordered[i+n]not in typed:n+=1
        chunks.append((at,n,kind));i+=n
    return chunks
def intervals(addresses):
    result=[]
    for at in sorted(addresses):
        if result and result[-1][0]+result[-1][1]==at:result[-1][1]+=1
        else:result.append([at,1])
    return result
def prepare():
    assert json.loads((O/'screen-v10.json').read_bytes())['passed']
    final=json.loads((O/'final-source-v20.json').read_bytes());text=(O/'selected-source-v20.c').read_text()
    assert sha(O/'selected-source-v20.c')==final['source_SHA256']
    header=text[:text.index('/* Remaining unmatched neighbors. */')]
    header='#ifndef N295_NATIVE_V23_H\n#define N295_NATIVE_V23_H\n'+header+'''
void func_150054C4(struct108 *,u32,s16,s32) __attribute__((noinline));
#endif
'''
    root=span(text,FN);cases=list(corpus());assert len(cases)==512
    addresses=set(g.PublicMemory(g.fixture(cases[0]),cases[0]).addresses)
    chunks=schema(addresses);regions=intervals(addresses);assert len(regions)==13,regions
    mapping={
      g.ARENA_A-32:'arenaBoxes[0]',g.ARENA_B-32:'arenaBoxes[1]',
      g.ACTOR_A-32:'actorBoxes[0]',g.ACTOR_B-32:'actorBoxes[1]',
      g.LEVEL_A-32:'levelBoxes[0]',g.LEVEL_B-32:'levelBoxes[1]',
      g.SYMBOLS['D_800CC2D0']-32:'objectBefore',g.SYMBOLS['D_800BE624']-16:'countBefore',
      g.SYMBOLS['D_800B0DF0']-16:'levelBefore',g.SYMBOLS['D_800BE2B0']-16:'auxBefore',
      g.SYMBOLS['D_80089520']-16:'statusBefore',g.SYMBOLS['D_800C3671']-16:'flagBefore',
      g.SYMBOLS['D_800959E0']-16:'floatBefore'}
    fill=[(g.ARENA_A-32,4*g.RECORD+64),(g.ARENA_B-32,4*g.RECORD+64),
      (g.SYMBOLS['D_800CC2D0']-32,26*g.ACTOR+64),(g.ACTOR_A-32,g.ACTOR+64),
      (g.ACTOR_B-32,g.ACTOR+64),(g.LEVEL_A-32,192),(g.LEVEL_B-32,192)]
    fill +=[(g.SYMBOLS[n]-16,size+32)for n,size in g.GLOBALS]
    rows=[];expected=O/'native-final-expected-v23.bin';assert not expected.exists()
    with expected.open('wb')as output:
        for i,c in enumerate(cases):
            crc=0;adler=1;events=0
            def observe(t,args,m):
                nonlocal crc,adler,events
                blob=struct.pack('>II',t,len(args))+b''.join(g.U(v).to_bytes(4,'big')for v in args)+m.public_bytes
                crc=zlib.crc32(blob,crc);adler=zlib.adler32(blob,adler);events+=1
            m,_,_=g.reference(g.fixture(c),c,observer=observe)
            crc=zlib.crc32(m.public_bytes,crc)&0xFFFFFFFF;adler=zlib.adler32(m.public_bytes,adler)&0xFFFFFFFF
            assert events==31;output.write(m.public_bytes)
            values=[g.U(getattr(c,f.name))for f in fields(c)]
            rows.append('{{%s},0x%08XUL,0x%08XUL}'%(','.join('0x%08XUL'%v for v in values),crc,adler))
            if(i+1)%128==0:print(json.dumps(dict(native_expected_cases=i+1)),flush=True)
    table=[]
    for v in range(256):
        for _ in range(8):v=(v>>1)^(0xEDB88320 if v&1 else 0)
        table.append(v)
    harness=HARNESS_C.replace('PATTERN_TABLE','static const u32 patterns[]={'+','.join('0x%08XUL'%v for v in g.PATTERNS)+'};')
    harness=harness.replace('CHUNK_TABLE','static const Chunk chunks[]={'+','.join('{0x%XUL,%d,%d}'%c for c in chunks)+'};')
    harness=harness.replace('FILL_TABLE','static const Chunk fills[]={'+','.join('{0x%XUL,%d,0}'%c for c in fill)+'};')
    harness=harness.replace('FIXTURE_TABLE','static const Fixture fixtures[]={\n'+',\n'.join(rows)+'\n};')
    harness=harness.replace('CRC_TABLE','static const u32 crcTable[]={'+','.join('0x%08XUL'%v for v in table)+'};')
    harness=harness.replace('PUBLIC_BYTES',str(len(addresses)))
    harness=harness.replace('SEGMENT_INITIALIZERS','\n'.join('segments[%d].guest=0x%XUL;segments[%d].size=%d;segments[%d].host=%s;'%(i,a,i,n,i,mapping[a])for i,(a,n)in enumerate(regions)))
    harness=harness.replace('CONSTANT_INITIALIZERS','\n'.join('store((u8*)&%s,0x%08XUL,4);'%(name,g.read(g.CONSTANTS,g.SYMBOLS[name]))for name in('D_800959E0','D_800959E4','D_800959E8','D_800959EC')))
    prefix='#include "native-shared-v23.h"\n'
    files={'native-shared-v23.h':header,'native-root-v23.c':prefix+root+'\n',
      'native-globals-v23.c':prefix+GLOBAL_C,
      'native-caller-v23.c':prefix+'''__attribute__((noinline)) void invokePlayerSetup(void *p,u32 index,s32 key,s32 mode){
 func_150054C4((struct108*)p,index,(s16)key,mode);
}
''','native-harness-v23.c':prefix+harness}
    for n,value in files.items():
        p=O/n;assert not p.exists();p.write_text(value)
    receipt=dict(passed=True,preparation_only=True,cases=512,public_bytes=len(addresses),canonical_chunks=len(chunks),
       continuous_public_ranges=regions,source_SHA256=final['source_SHA256'],
       final_expected_bytes=expected.stat().st_size,final_expected_SHA256=sha(expected),
       files={n:sha(O/n)for n in files},source_installed=False,matching_credit=0)
    (O/'native-preparation-v23.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:v for k,v in receipt.items()if k!='files'}),flush=True)
def compile_run(opt,root=None,label=None,negative=False):
    label=label or'native-v25-'+opt.lstrip('-')
    exe=O/(label+'.elf');assert not exe.exists()
    root=root or O/'native-root-v23.c'
    flags=native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',
       '-fno-toplevel-reorder','-fno-builtin','-fno-tree-loop-distribute-patterns','-g']
    command=flags+[str(root),str(O/'native-caller-v23.c'),str(O/'native-harness-v23.c'),
       str(O/'native-globals-v23.o'),'-o',str(exe)]
    q=subprocess.run(command,cwd=R,capture_output=True,text=True)
    (O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    output=O/(label+'-output.bin')
    with output.open('xb')as dest:q=subprocess.run([str(exe)],cwd=R,stdout=dest,stderr=subprocess.PIPE)
    (O/(label+'-stderr.log')).write_bytes(q.stderr)
    data=output.read_bytes();report=struct.unpack('<8I',data[-32:])if len(data)>=32 else None
    if negative:
        assert q.returncode==42 and report and report[1]!=0,(label,q.returncode,report,q.stderr)
    else:
        assert q.returncode==0 and report and report[0]==512 and report[1]==0 and report[2]==31,(label,q.returncode,report,q.stderr)
        expected=(O/'native-final-expected-v23.bin').read_bytes()
        assert data[:-32]==expected,('Final direct public bytes',label)
    receipt=dict(passed=True,label=label,command=command,exit=q.returncode,report=report,
        output_bytes=len(data),all_final_public_bytes_directly_equal=not negative,
        source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items()if k!='command'}),flush=True)
    return receipt
def main():
    dest=O/'native-v25.json';assert not dest.exists();prepare()
    command=native_command('-O2')+['-fstrict-aliasing','-fno-toplevel-reorder','-fno-builtin',
      '-fno-tree-loop-distribute-patterns','-g','-c',str(O/'native-globals-v23.c'),'-o',str(O/'native-globals-v23.o')]
    q=subprocess.run(command,cwd=R,capture_output=True,text=True)
    (O/'native-globals-v23-compile.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    runs=[compile_run(opt)for opt in('-O0','-O2','-O3')]
    body=(O/'native-root-v23.c').read_text()
    changes={
      'short-clear':('bzero(base, 0x9A0);','bzero(base, 0x99C);'),
      'short-loop':('state < 21','state < 20'),
      'truncated-scale':('((f32)D_800BE624 * 60.0f) / 216.0f','(s32)(((f32)D_800BE624 * 60.0f) / 216.0f)'),
      'signed-level-count':('(f32)(u32)D_800B0DF0->unk2','(f32)(s16)D_800B0DF0->unk2'),
      'masked-key':('func_151298C0(base, resourceKey);','func_151298C0(base, (s32)((u16)resourceKey & 0x7FFFU));'),
      'truncated-mode':('func_15085430(record->unk3D0, setupMode, 0);','func_15085430(record->unk3D0, (s16)setupMode, 0);'),
      'stale-slot':('slot = record->unk23D;\n    record->unk238','slot = (u8)index;\n    record->unk238'),
      'wrong-secondary-target':('record->unk3D4->unk18C = value;','((PlayerSetupActorView *)object->unk31C)->unk18C = value;'),
      'wrong-second-vector':('record->unk2EC = record->unk2F8;','record->unk2EC = record->unk2BC;'),
      'stale-auxiliary-pointer':('record->unk8BC = (s32)D_800BE2B0[record->unk23D];','record->unk8BC = (s32)D_800BE2B0[(u8)index];')}
    controls=[]
    for name,(before,after)in changes.items():
        assert body.count(before)==1,(name,body.count(before))
        source=O/('native-control-v23-'+name+'.c');assert not source.exists()
        source.write_text(body.replace(before,after))
        controls.append(compile_run('-O2',source,'native-v25-negative-'+name,True))
    result=dict(passed=True,function=FN,cases_per_profile=512,native_executions=1536,profiles=['O0','O2','O3'],
      effective_compiled_controls=len(controls),strict_aliasing_and_trapping_UBSan=True,
      separately_compiled_typed_caller_and_LTO_checks=True,guarded_typed_global_layout_verified_at_runtime=True,
      record_backing_from_anonymous_untyped_mmap=True,
      all_31_calls_and_pre_call_full_public_snapshots_crc32_and_adler32_checked=True,
      all_final_public_bytes_compared_directly=True,native_guest_byteorder_and_pointers_canonicalized=True,
      final_source='selected-source-v20.c',actual_C_body_executed=True,provider_contracts_explicit=True,
      physical_native_frame_or_hardware_gameplay_not_claimed=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
