from tools.experiments import game_owner_segment_query_151c87e0_packet as target_packet
"""Actual SDK32 C against guest-checked provider vectors and public-byte hashes."""
import itertools, json, re, subprocess
from tools.tests import game_owner_segment_query_151c87e0_guest as g
from tools.tests import game_owner_segment_query_151c87e0_caller_native as caller_native
from tools.tests.test_game_projected_packet_draw import native_command
O, R = g.O, g.R

HARNESS=r'''
typedef struct {u32 target,args[9],hash,vec[9],vectors,start,count,answer;} Step;
typedef struct {u32 address,value;} Write;
typedef struct {u32 seed,id,model,height,scale,norm,hit,mode,alias,first,count,result,finalHash;} Row;
TABLES
typedef struct {u8 leading[0x14];f32 position[3];u8 gap20[0x14];f32 first[3],second[3];u8 gap4C[0x100];f32 scale;u8 tail[0x2B0];} Record;
typedef struct {u8 pre[16];Record record;u8 post[16];} Box;
typedef struct {struct124 record;u8 pad[20];} ModelBox;
static Box objects[3];static ModelBox models[2];struct124 *D_800D1C90[187];
static u8 tableBytes[780];static u32 tableShadow[187],marks[8];
typedef struct {u32 address,n;u8*pointer;} Field;
static Field fields[96];static u32 fieldCount,rowIndex,stepIndex,bad;
static struct17 *normalizerDirection;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(struct17)==12,"SDK32 ABI");
_Static_assert(sizeof(Record)==0x400&&sizeof(Box)==0x420&&sizeof(ModelBox)==64,"record spans");
_Static_assert(__builtin_offsetof(Record,first)==0x34&&__builtin_offsetof(Record,second)==0x40&&__builtin_offsetof(Record,scale)==0x14C,"record fields");
_Static_assert(__builtin_offsetof(struct124,unk1A)==0x1A,"signed model height");
static u32 bits(f32 x){union{f32 f;u32 u;}v;v.f=x;return v.u;}
static f32 floating(u32 x){union{f32 f;u32 u;}v;v.u=x;return v.f;}
static void field(u32 a,u32 n,void*p){u32 i;for(i=0;i<fieldCount;i++)if(fields[i].address==a){if(fields[i].n!=n||fields[i].pointer!=(u8*)p)bad=1;return;}fields[fieldCount].address=a;fields[fieldCount].n=n;fields[fieldCount++].pointer=(u8*)p;}
static u8 *raw(u32 a){u32 i;static const u32 bases[3]={ACTOR,OWNER,ALT};
for(i=0;i<3;i++)if(a>=bases[i]-16&&a<bases[i]+0x410)return(u8*)&objects[i]+a-(bases[i]-16);
if(a>=MODELS&&a<MODELS+128)return(u8*)models+a-MODELS;
if(a>=MARK&&a<MARK+32)return(u8*)marks+a-MARK;
if(a>=TABLE-16&&a<TABLE+764)return tableBytes+a-(TABLE-16);
bad=1;return tableBytes;}
static Field *find(u32 a){u32 i;for(i=0;i<fieldCount;i++)if(a>=fields[i].address&&a<fields[i].address+fields[i].n)return fields+i;return NULL;}
static u32 table_pointer(u32 i){if(D_800D1C90[i]==&models[0].record)return MODELS;if(D_800D1C90[i]==&models[1].record)return MODELS+64;bad=1;return 0;}
static u8 byte(u32 a){Field*f;if(a>=TABLE&&a<TABLE+748){u32 off=a-TABLE;return table_pointer(off/4)>>(24-8*(off&3));}f=find(a);if(f)return f->pointer[f->n-1-(a-f->address)];return*raw(a);}
static void writebyte(u32 a,u32 v){Field*f;if(a>=TABLE&&a<TABLE+748){u32 off=a-TABLE,shift=24-8*(off&3);tableShadow[off/4]=(tableShadow[off/4]&~(255u<<shift))|((v&255u)<<shift);return;}f=find(a);if(f)f->pointer[f->n-1-(a-f->address)]=(u8)v;else*raw(a)=(u8)v;}
static void sync_table(void){u32 i;for(i=0;i<187;i++){if(tableShadow[i]==MODELS)D_800D1C90[i]=&models[0].record;else if(tableShadow[i]==MODELS+64)D_800D1C90[i]=&models[1].record;else{bad=1;D_800D1C90[i]=&models[0].record;}}}
static u32 public_hash(void){static const u32 ranges[][2]={{ACTOR-16,0x420},{OWNER-16,0x420},{ALT-16,0x420},{MODELS,128},{MARK,32},{TABLE-16,780}};u32 i,j,h=2166136261u;for(i=0;i<6;i++)for(j=0;j<ranges[i][1];j++)h=(h^byte(ranges[i][0]+j))*16777619u;return h;}
static void point(u32 address,struct17*p){field(address,4,&p->unk0);field(address+4,4,&p->unk4);field(address+8,4,&p->unk8);}
static void check_point(struct17*p,const u32*v){if(bits(p->unk0)!=v[0]||bits(p->unk4)!=v[1]||bits(p->unk8)!=v[2])bad=1;}
static const Step *begin(u32 t){const Row*c=rows+rowIndex;const Step*s;if(stepIndex>=c->count){bad=1;return steps;}s=steps+c->first+stepIndex++;if(s->target!=t||s->hash!=public_hash())bad=1;return s;}
static u32 apply(const Step*s){u32 i;for(i=0;i<s->count;i++){const Write*w=writes+s->start+i;writebyte(w->address,w->value);}sync_table();return s->answer;}
void __attribute__((noinline))func_1507C3E0(struct127*a,u16*h,u16*w,u16*d){const Step*s=begin(DIM);if((void*)a!=(void*)&objects[0].record||!h||!w||!d||h==w||w==d||h==d)bad=1;field(FRAME+0x4A,2,h);field(FRAME+0x48,2,w);field(FRAME+0x46,2,d);apply(s);}
s32 __attribute__((noinline))func_15145128(struct17*a,struct17*b,f32*length,f32*reciprocal){const Step*s=begin(NORM);if(a!=b||!length||!reciprocal||length==reciprocal)bad=1;normalizerDirection=a;check_point(a,s->vec);point(FRAME+0x70,b);field(FRAME+0x6C,4,length);field(FRAME+0x40,4,reciprocal);return apply(s);}
s32 __attribute__((noinline))func_151451F0(struct17*a,struct17*b,struct17*c,f32 radius,f32 length,struct17*first,struct17*second,f32*d0,f32*d1){const Step*s=begin(HIT);if(b!=normalizerDirection||bits(radius)!=s->args[3]||bits(length)!=s->args[4]||a==b||b==c||a==c||!first||!second||first==second||!d0||!d1||d0==d1)bad=1;check_point(a,s->vec);check_point(b,s->vec+3);check_point(c,s->vec+6);point(FRAME+0x88,a);point(FRAME+0x98,c);point(FRAME+0x60,first);point(FRAME+0x54,second);field(FRAME+0x50,4,d0);field(FRAME+0x4C,4,d1);return apply(s);}
static void initialize(void){const Row*c=rows+rowIndex;u32 i,j;static const u32 bases[3]={ACTOR,OWNER,ALT};static const u32 offsets[]={0x14,0x18,0x1C,0x34,0x38,0x3C,0x40,0x44,0x48,0x14C};static const u32 ranges[][2]={{ACTOR-16,0x420},{OWNER-16,0x420},{ALT-16,0x420},{MODELS,128},{MARK,32},{TABLE-16,780}};fieldCount=0;normalizerDirection=NULL;
for(i=0;i<3;i++)for(j=0;j<10;j++)field(bases[i]+offsets[j],4,(u8*)&objects[i].record+offsets[j]);
field(MODELS+0x1A,2,&models[0].record.unk1A);field(MODELS+64+0x1A,2,&models[1].record.unk1A);for(i=0;i<8;i++)field(MARK+4*i,4,marks+i);
for(i=0;i<6;i++)for(j=0;j<ranges[i][1];j++)writebyte(ranges[i][0]+j,(j*29+c->seed*11+90)&255);
for(i=0;i<3;i++){Record*p=&objects[i].record;p->leading[4]=(u8)c->id;p->scale=floating(c->scale);for(j=0;j<3;j++){p->position[j]=floating(initial_values[rowIndex][j]);p->first[j]=floating(initial_values[rowIndex][3+j]);p->second[j]=floating(initial_values[rowIndex][6+j]);}}
models[0].record.unk1A=(s16)c->model;models[1].record.unk1A=(s16)c->model;for(i=0;i<187;i++)tableShadow[i]=MODELS+64*(i&1);sync_table();}
static int run(void){for(rowIndex=0;rowIndex<sizeof(rows)/sizeof(rows[0]);rowIndex++){const Row*c=rows+rowIndex;s32 answer;initialize();stepIndex=0;answer=func_151C87E0((u8*)&objects[0].record,(u8*)&objects[c->alias?0:1].record);if((u32)answer!=c->result||stepIndex!=c->count||public_hash()!=c->finalHash)bad=1;if(bad)return 1;}return 0;}
void __attribute__((force_align_arg_pointer))_start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status));__builtin_unreachable();}
'''

def cases():
    for identity,mode in itertools.product(range(256),(0,7)):
        yield g.Case(identity=identity,model=(-32768,-1,0,32767)[identity%4],height=(1,6,-3)[identity%3],mode=mode,alias=identity&1,seed=identity%7,hit=(0,1,256,-1)[identity%4])
    for height,model,scale,mode,alias in itertools.product((-32768,-1,1,32767),(-32768,-1,0,32767),(g.bits(-1.25),0,0x80000000,g.bits(1.25)),(0,7),(0,1)):
        yield g.Case(height=height,model=model,scale=scale,mode=mode,alias=alias,identity=128)
    for height,norm,hit,mode,alias in itertools.product((0,1,6),(0,1,256,-1),(0,1,256,-1),(0,7),(0,1)):
        yield g.Case(height=height,norm=norm,hit=hit,mode=mode,alias=alias)

def main():
    target_packet.prepare()
    rows=[];steps=[];writes=[];initial_values=[];truth=g.streams()[0]
    # Native automatic outputs do not start with the guest stack's seeded
    # bytes. Serialize every byte the provider initializes, even if its value
    # happened to equal that seed; a changed-byte diff alone is insufficient.
    original_service=g.Service
    class NativeProtocol(original_service):
        def effect(self,t,args,step=None):
            value=super().effect(t,args,step)
            if step is not None:
                ranges=[(p,2) for p in args[1:]] if t==g.DIM else [(args[1],12),(args[2],4),(args[3],4)] if t==g.NORM else [(args[5],12),(args[6],12),(args[7],4),(args[8],4)]
                complete=dict(step['writes'])
                for base,n in ranges:
                    for i in range(n):complete[base+i]=self.mem[base+i]
                step['writes']=sorted(complete.items())
            return value
    for c in cases():
        initial=g.fixture(c);g.check(truth,c,initial)
        g.Service=NativeProtocol
        try:final,service,value=g.reference(initial,c)
        finally:g.Service=original_service
        first=len(steps)
        for step in service.steps:
            args=list(step['args'])+[0]*(9-len(step['args']));vec=[word for v in step['vectors'] for word in v];vec+= [0]*(9-len(vec))
            start=len(writes);writes+=step['writes'];steps.append((step['target'],args,step['public_hash'],vec,len(step['vectors']),start,len(step['writes']),step['answer']))
        rows.append((c.seed,c.identity,c.model,c.height,c.scale,c.norm,c.hit,c.mode,c.alias,first,len(service.steps),value,g.public_hash(final,c)))
        initial_values.append(tuple(g.read(initial,g.ACTOR+offset) for offset in (0x14,0x18,0x1C,0x34,0x38,0x3C,0x40,0x44,0x48)))
    scalar=lambda v:f'0x{v&0xFFFFFFFF:X}u'
    array=lambda values:'{'+','.join(map(scalar,values))+'}'
    tables='static const Write writes[]={'+','.join(array(w) for w in writes)+'};\n'
    tables+='static const Step steps[]={'+','.join('{'+','.join((scalar(t),array(a),scalar(h),array(v),scalar(n),scalar(s),scalar(z),scalar(ans)))+'}' for t,a,h,v,n,s,z,ans in steps)+'};\n'
    tables+='static const Row rows[]={'+','.join(array(row) for row in rows)+'};\n'
    tables+='static const u32 initial_values[][9]={'+','.join(array(v) for v in initial_values)+'};\n'
    for name in ('ENTRY','DIM','NORM','HIT','ACTOR','OWNER','ALT','MODELS','MARK','TABLE'):tables+='#define '+name+' '+scalar(getattr(g,name))+'\n'
    tables+='#define FRAME '+scalar(g.STACK-176)+'\n'
    source=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text() if target_packet.installed() else (O/'qualified-source.c').read_text();body=re.search(r's32 func_151C87E0\([^;{]*\{\n.*?\n\}',source,re.S).group(0)
    prefix=source.split('/* Non-matching placeholders')[0]
    text=prefix+body+'\n'+HARNESS.replace('TABLES',tables)
    root=O/'replay-native';root.mkdir(exist_ok=True)
    def execute(text,label,opt):
        path=root/(label+'.c');exe=root/label;path.write_text(text)
        q=subprocess.run(native_command(opt)+['-fno-inline','-fstrict-aliasing',str(path),'-o',str(exe)],cwd=R,capture_output=True,text=True)
        (root/(label+'-compile.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-4000:]
        return subprocess.run([str(exe)],capture_output=True,timeout=30)
    print(json.dumps(dict(native_cases=len(rows),provider_steps=len(steps),byte_writes=len(writes))),flush=True)
    for opt in ('-O0','-O2','-O3'):
        q=execute(text,'sdk32'+opt,opt);assert(q.returncode,q.stdout,q.stderr)==(0,b'',b''),(opt,q.returncode,q.stderr)
    controls={
        'wrong-tag-boundary':('actor[4] < 0xBB','actor[4] < 0xBC'),
        'unsigned-model-height':('D_800D1C90[actor[4]]->unk1A','(u16)D_800D1C90[actor[4]]->unk1A'),
        'wrong-fallback-radius':('radius = 50.0f','radius = 51.0f'),
        'wrong-dimension-home':('(u16 *)&height, (u16 *)&baseRadius, (u16 *)&objectRadius','(u16 *)&baseRadius, (u16 *)&height, (u16 *)&objectRadius'),
        'wrong-half-height':('actorHeight * 0.5f','actorHeight * 0.25f'),
        'wrong-Y-division':('scale = radius / halfHeight','scale = radius * halfHeight'),
        'wrong-segment-direction':('endpoint.unk0 - origin.unk0','origin.unk0 - endpoint.unk0'),
        'wrong-wrapper-length':('&center, radius, length','&center, radius, reciprocal'),
        'unnormalized-result':('        return 1;','        return 2;')}
    for label,(old,new) in controls.items():
        assert old in body
        q=execute(text.replace(body,body.replace(old,new)),label,'-O2');assert q.returncode!=0,(label,'ineffective control')
    caller_native.main()
    q=dict(cases_per_profile=len(rows),executions=3*len(rows),profiles=['-O0','-O2','-O3'],
        actual_SDK32_body=True,strict_aliasing_no_inline_UBSan=True,all256_unsigned_tags=True,
        signed_model_and_height_extrema=True,zero_negative_height_and_signed_zero_scale=True,
        guest_checked_independent_provider_vectors=True,all_public_bytes_and_call_boundary_hashes=True,
        valid_actor_owner_alias=True,guest_only_private_homes_and_nondefault_rounding_excluded=True,
        native_private_stack_addresses_not_compared=True,scalar_and_vector_nine_argument_interface_checked=True,
        additional_actual_SDK32_integer_event_caller_executions=196608,
        bounded_mutable_dimension_normalizer_intersection_contracts=True,original_providers_not_connected=True,
        effective_controls=list(controls),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
