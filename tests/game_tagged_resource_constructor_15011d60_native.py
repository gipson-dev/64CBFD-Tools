from tools.experiments import game_tagged_resource_constructor_15011d60_packet as target_packet
"""Actual SDK32 body on declared source/query/payload objects; providers explicit."""
import hashlib,json,subprocess
from tools.tests import game_tagged_resource_constructor_15011d60_guest as g
from tools.experiments import game_tagged_resource_constructor_15011d60_compile as r
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
def body():
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'interleaved-source.c').read_text();a=text.index('/* Build a tagged resource payload');return text[a:text.index('\n}',a)+2]
def fixture():
    rows=['{%du,0x%Xu,%d,%d,%d,%d,%d}'%(c.tag,c.random,c.count,c.matches,c.success,c.alias,c.mutation)for c in g.cases()if c.tag<8]
    data=','.join(str(v)for v in(r.O/'resource-table-window.bin').read_bytes())
    return '#include <ultra64.h>\n#include "functions.h"\n#include "variables.h"\n'+r.DECLARATIONS+r'''
s32 func_15011D60(u8 *);
typedef char ABI[(sizeof(void*)==4&&sizeof(TaggedPayload15011D60)==76&&sizeof(TaggedQuery15011D60)==52&&sizeof(s32)==4)?1:-1];
typedef struct{u8 prefix[28];s32 tag;} NativeSource;
typedef struct{NativeSource source;u8 gap[8];TaggedPayload15011D60 payload;} NativeObject;
typedef char Layout[__builtin_offsetof(NativeObject,payload)==40?1:-1];
struct Case{u32 tag,random; s32 count,pattern,success,alias,mutation;};
static const struct Case cases[]={ROWS};
static const u8 initialTable[320]={DATA};
u8 D_800A1C00[320];s32 D_800D3094;
static const struct Case*current;
static NativeSource independent,*source;
static NativeObject object;
static TaggedQuery15011D60 records[10],*chosen;
static u8 tokens[8][256];static u32 identifiers[8],lookupCount,zeroCount,copyCount,rngCount,queryCount,factoryCount,error;
static void rawcopy(void*d,const void*s,u32 n){u8*x=d;const u8*y=s;u32 i;for(i=0;i<n;i++)x[i]=y[i];}
static u32 word(const void*p){u32 v;rawcopy(&v,p,4);return v;}
static u32 fword(f32 v){return word(&v);}
void bzero(void*p,int n){int i;if(n!=76)error=1;zeroCount++;for(i=0;i<n;i++)((u8*)p)[i]=0;}
s32 func_150ADA20(void){s32 v;if(rngCount++||zeroCount!=1)error=2;if(current->mutation)source->tag=(s32)(0xFACA0000u|(current->tag^3));rawcopy(&v,&current->random,4);return v;}
u8 *func_151149AC(u8 id){
 u32 tag=current->tag^(current->mutation?3u:0u),i=lookupCount++;
 if(i>=8||id!=D_800A1C00[i*8+tag]){error=3;return NULL;}
 identifiers[i]=id;
 if(current->mutation&&i==3){D_800D3094=current->count?0:4;D_800A1C00[(i+1)*8+tag]^=128;}
 return &tokens[i][id];
}
TaggedQuery15011D60 *func_151438D8(s32 start,s32 end,u16 flags,TaggedQuery15011D60*q){
 s32 i,low=end<0?end:0,high=end>0?end:0;u32 tag=current->tag^(current->mutation?3u:0u);
 if(queryCount++||start||end!=D_800D3094||flags!=0x11A0||q->flags!=3||q->value17!=21||(u32)q->word18!=tag)error=4;
 chosen=NULL;
 for(i=low;i<high;i++){TaggedQuery15011D60*p=&records[i+4];if(p->flags>>2==3&&p->value17==21&&(u32)p->word18==tag)chosen=p;}
 return chosen;
}
struct260 *func_15149130(s16 time,s8 a,s8 b,s8 c,u8 flags,u8 kind,struct37*bytes,u8 channel,s32 context){
 if(factoryCount++||time!=300||a!=-1||b!=-1||c!=-1||flags||kind!=56||(u32)bytes!=76||channel!=255||context!=1)error=5;
 if(current->mutation)source->tag=(s32)0xDEADBEEFu;
 return current->success?(struct260*)&object:NULL;
}
void *memcpy(void*d,const void*s,size_t n){if(copyCount++||d!=&object.payload||n!=76){error=6;return d;}rawcopy(d,s,n);return(void*)0xBAD00BADu;}
int run(void){
 u32 n,i; s32 j,result;TaggedPayload15011D60*p=&object.payload;
 for(n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
  current=&cases[n];lookupCount=zeroCount=copyCount=rngCount=queryCount=factoryCount=error=0;chosen=NULL;
  for(i=0;i<sizeof(object);i++)((u8*)&object)[i]=(u8)(i*17+93);
  source=current->alias?&object.source:&independent;source->tag=(s32)(0xA5C30000u|current->tag);
  rawcopy(D_800A1C00,initialTable,320);D_800D3094=current->count;
  for(j=-4;j<6;j++){
   TaggedQuery15011D60*q=&records[j+4];s32 k=(j%3+3)%3;
   static const s16 a[3]={-32768,32767,1},b[3]={32767,-32768,-2},c[3]={-1,0,32767};
   q->x=a[k];q->z=b[k];q->radius=c[k];q->flags=(u8)(12|(j&3));q->value17=(current->pattern==2||(current->pattern==1&&j%2==0))?21:20;q->word18=current->tag;
  }
  result=func_15011D60((u8*)source);
  if(error)return error;
  if(result!=1||lookupCount!=8||zeroCount!=1||rngCount!=1||queryCount!=1||factoryCount!=1||copyCount!=(u32)current->success)return 7;
  if(!current->success)continue;
  if(p->source!=(u8*)source||p->tag!=(u8)(current->tag^(current->mutation?3u:0u))||p->alternate!=(p->tag>=4)||p->lifetime!=(s16)(current->random%121u+300))return 8;
  for(i=0;i<8;i++)if(p->resources[i]!=&tokens[i][identifiers[i]])return 9;
  if(p->zero08||word(&p->zero2C)||word(&p->zero30)||word(&p->zero34)||word(&p->zero38)||p->zero3C)return 10;
  if(p->reserved09[0]||p->reserved09[1]||p->reserved09[2]||p->reserved3E[0]||p->reserved3E[1])return 11;
  if(word(&p->values.unk0)!=fword(chosen?chosen->x:0.0f)||word(&p->values.unk4)!=fword(chosen?chosen->z:0.0f)||word(&p->values.unk8)!=fword(chosen?chosen->radius:10.0f))return 12;
 }
 return 0;
}
'''.replace('ROWS',',\n'.join(rows)).replace('DATA',data)
def main():
    target_packet.prepare()
    return exercise(body(), target_packet.installed())

def exercise(selected, installed):
    header=fixture();results=[];variants=[('selected-O0',selected,'-O0',True),('selected-O2',selected,'-O2',True),('selected-O3',selected,'-O3',True)]
    for name,old,new in[('wrong-random-bound','% 121U','% 120U'),('wrong-tag','payload.tag = *(s32 *)(source + 0x1C);','payload.tag = *(s32 *)(source + 0x1C) >> 8;'),('wrong-stride','index * 8 + payload.tag','index * 4 + payload.tag'),('wrong-factory-size','(struct37 *)sizeof(payload)','(struct37 *)72'),('wrong-query-mask','0x11A0','0x01A0')]:
        assert selected.count(old)==1;variants.append((name,selected.replace(old,new),'-O2',False))
    for name,text,opt,valid in variants:
        src=r.O/('replay-native-'+name+'.c');exe=src.with_suffix('');src.write_text(header+'\n'+text+'\n'+START)
        command=native_command(opt)+['-fstrict-aliasing','-fno-inline','-fno-builtin','-Wno-unused-variable','-o',str(exe),str(src)]
        p=subprocess.run(command,cwd=r.R,capture_output=True,text=True);(r.O/('replay-native-'+name+'.compile.log')).write_text(p.stdout+p.stderr);assert p.returncode==0 and not(p.stdout or p.stderr),(name,p.stderr)
        q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert(q.returncode==0)==valid,(name,q.returncode,q.stderr)
        results.append(dict(name=name,optimization=opt,exit=q.returncode,valid=valid))
    count=sum(c.tag<8 for c in g.cases());q=dict(cases_per_profile=count,profiles=3,executions=count*3,SDK32_declared_objects=True,strict_aliasing_no_inline_and_UBSan_traps=True,tag_domain='0..7; wider mapped guest cases are not native-array-domain proof',legacy_pointer_byte_count_ABI_explicit=True,factory_query_RNG_and_lookup_are_providers=True,effective_source_controls=5,actual_body_SHA256=hashlib.sha256(selected.encode()).hexdigest(),results=results,source_installed=installed,matching_credit=0)
    (r.O/'replay-native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
