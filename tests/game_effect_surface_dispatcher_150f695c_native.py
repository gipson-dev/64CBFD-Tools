"""Actual C in separate SDK32 translation units against original-guest vectors."""
from pathlib import Path
from tools.experiments import game_effect_surface_dispatcher_150f695c_packet as target_packet
import hashlib,json,re,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.tests import game_effect_surface_dispatcher_150f695c_reference as cases
from tools.experiments import game_effect_surface_dispatcher_150f695c_objects as objects
from tools.tests import game_effect_surface_dispatcher_150f695c_guest as guest
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
def hash_bytes(values):
 h=2166136261
 for v in values:h=((h^v)*16777619)&0xffffffff
 return h
def public_values(m,c):
 return[*(cases.read(m,p+j*4)for p in cases.pointers(c)for j in range(3)),*(cases.read(m,p)for p in cases.GLOBALS),*(hash_bytes(m[p+i]for i in range(cases.SIZE))for p in(cases.EMITTER,cases.OTHER))]
def vectors():
 rows=[];steps=[];retail=objects.original()
 for c in cases.cases(native=True):
  machine=guest.check(retail,c);m,calls,boundaries,packet,fcsr=cases.reference(machine.initial,c);start=len(steps)
  for b in boundaries:
   args=list(b['args'])+[0]*(16-len(b['args']));p=[0]*3;v=[0]*3;surface=[0]*14
   if b['target']==cases.EMIT:
    args[0],args[1],args[11]=1,2,3;p=list(packet['position']);v=list(packet['velocity']);fields=dict(packet['surface']);surface[0]=fields[0]
    if args[7]:
     for j in range(9):surface[1+j]=fields[4+j*2]
    for k,off in enumerate((24,28,29,32),10):surface[k]=fields[off]
   steps.append((b['target'],args,public_values(b['before'],c),p,v,surface))
  rows.append((c,start,len(boundaries),cases.decoded(c),public_values(m,c)))
 def arr(v):return'{'+','.join('0x%Xu'%cases.U(x)for x in v)+'}'
 text='typedef struct{u32 target,args[16],before[17],position[3],velocity[3],surface[14];}Step;\n'
 text+='typedef struct{u32 seed,group,context,alias,mode,floats[3],fraction,lifetime,alpha,scale,start,count,position[3],second[3],velocity[3],parameter,final[17];}Row;\n'
 text+='static const Step steps[]={'+','.join('{0x%Xu,%s,%s,%s,%s,%s}'%(t,arr(a),arr(before),arr(p),arr(v),arr(s))for t,a,before,p,v,s in steps)+'};\n'
 text+='static const Row rows[]={'+','.join('{'+','.join([*(str(x)+'u'for x in(c.seed,c.group,c.context,c.alias,c.mode)),arr(c.floats),str(c.fraction)+'u',*(str(x)+'u'for x in(c.lifetime,c.alpha,c.scale,start,count)),arr(d[0]),arr(d[1]),arr(d[2]),str(d[3])+'u',arr(final)])+'}'for c,start,count,d,final in rows)+'};\n'
 (O/'native-vectors.h').write_text(text);return len(rows)
HARNESS=r'''
typedef union {u32 word;f32 value;} FloatBits;
typedef struct {Emitter1228D0 value;u8 tail[472-sizeof(Emitter1228D0)];} ContextStorage;
typedef char layout[sizeof(void*)==4&&sizeof(s32)==4&&sizeof(HeightResult71820)==36&&sizeof(ContextStorage)==472&&__builtin_offsetof(Emitter1228D0,actor)==28&&__builtin_offsetof(Emitter1228D0,derivativeScale)==116?1:-1];
f32 D_800A1B74,D_800A1B78,D_800A1B7C;
static ContextStorage storage[2];static HeightActor71820 actors[2];static f32 input[4][3];
static f32 *outPosition,*outSecond,*outVelocity,*outParameter,*outScale;static s16 *outLife;static u8 *outAlpha;static HeightResult71820 *knownSurface;
static u32 rowIndex,stepIndex,randomIndex,bad,output;
static u32 raw(f32 v){FloatBits x;x.value=v;return x.word;}
static f32 number(u32 v){FloatBits x;x.word=v;return x.value;}
static void check(u32 yes){if(!yes)bad=1;}
static f32 *pointer(u32 i){return rows[rowIndex].alias==1?input[0]:rows[rowIndex].alias==2?input[i<2?0:2]:input[i];}
static u32 contextHash(u32 k){
 const u8 *p=(const u8*)&storage[k];u32 i,v,h=2166136261u;
 for(i=0;i<472;i++){
  if(i>=28&&i<32){u32 a=storage[k].value.actor==&actors[0]?0x70000u:0x71000u;v=(a>>(8*(31-i)))&255u;}
  else if(i>=116&&i<120)v=(raw(storage[k].value.derivativeScale)>>(8*(119-i)))&255u;
  else v=p[i];h=(h^v)*16777619u;
 }return h;
}
static void comparePublic(const u32 *wanted){
 u32 i,j,n=0;for(i=0;i<4;i++)for(j=0;j<3;j++)check(raw(pointer(i)[j])==wanted[n++]);
 check(raw(D_800A1B74)==wanted[12]&&raw(D_800A1B78)==wanted[13]&&raw(D_800A1B7C)==wanted[14]);check(contextHash(0)==wanted[15]&&contextHash(1)==wanted[16]);
}
static const Step *boundary(u32 t){
 const Row *r=&rows[rowIndex];check(stepIndex<r->count);if(stepIndex>=r->count)return &steps[0];
 const Step *s=&steps[r->start+stepIndex++];check(s->target==t);comparePublic(s->before);return s;
}
void func_15137F30(f32 *a,f32 *b,f32 *c,f32 *d,f32 time,void *emitter,f32 *p,f32 *other,f32 *velocity,f32 *parameter,s16 *life,u8 *alpha,f32 *scale){
 const Row *r=&rows[rowIndex];u32 i;boundary(0x15137F30u);
 check(a==pointer(0)&&b==pointer(1)&&c==pointer(2)&&d==pointer(3)&&raw(time)==r->fraction&&emitter==&storage[0].value);
 check(!((u32)p&3)&&!((u32)other&3)&&!((u32)velocity&3)&&!((u32)parameter&3)&&!((u32)life&1)&&!((u32)scale&3));
 outPosition=p;outSecond=other;outVelocity=velocity;outParameter=parameter;outLife=life;outAlpha=alpha;outScale=scale;
 for(i=0;i<3;i++){p[i]=number(r->position[i]);other[i]=number(r->second[i]);velocity[i]=number(r->velocity[i]);}
 *parameter=number(r->parameter);*life=(s16)r->lifetime;*alpha=(u8)r->alpha;*scale=number(r->scale);
}
f32 func_150ADA68(void){
 const Row *r=&rows[rowIndex];Emitter1228D0 *e=&storage[0].value;boundary(0x150ADA68u);randomIndex++;check(randomIndex<=3);if(randomIndex>3)return 0.f;
 if((r->mode&1)&&randomIndex==1){*outScale=42.25f;outVelocity[2]=-9.f;}
 if((r->mode&2)&&randomIndex==2){D_800A1B74=.25f;e->group^=0x55;e->context^=0xAA;}
 if((r->mode&8)&&randomIndex==3){check(knownSurface!=0);if(knownSurface)knownSurface->value=0x1357ACE0;D_800A1B7C=2.25f;*outScale=4.5f;outVelocity[0]=99.f;e->group^=0x99;e->context^=0x66;}
 return number(r->floats[randomIndex-1]);
}
void func_1504715C(HeightResult71820 *p,HeightActor71820 *actor){
 const Row *r=&rows[rowIndex];Emitter1228D0 *e=&storage[0].value;u32 i;boundary(0x1504715Cu);check(actor==e->actor);knownSurface=p;
 p->height=120.25f+(r->seed%7);for(i=0;i<9;i++)p->vertices[i]=(s16)((r->seed*31+i*1001)&65535);p->metadata=0x89ABCDEFu^r->seed;p->flags=7;p->state=2;p->value=0x70000;
 if(r->mode&4){e->group=(u8)(e->group+7);e->context^=0x33;e->actor=&actors[1];}
}
void *func_151D9014(void *position,f32 *velocity,u8 kind,f32 parameter,s16 lifetime,u8 alpha,f32 scale,u8 use,f32 first,f32 second,u8 mode,s32 addressWord,u8 extra,u8 alternate,u8 group,s32 context){
 const Step *s=boundary(0x151D9014u);HeightResult71820 *p=(HeightResult71820*)(u32)addressWord;u32 i;
 u32 args[16]={1,2,kind,raw(parameter),(u32)(s32)lifetime,alpha,raw(scale),use,raw(first),raw(second),mode,3,extra,alternate,group,(u32)context};
 for(i=0;i<16;i++)check(args[i]==s->args[i]);check(position==outPosition&&velocity==outVelocity&&p!=0&&!((u32)p&3));
 if(!p){bad=1;return &output;}if(use)check(p==knownSurface);
 for(i=0;i<3;i++){check(raw(((f32*)position)[i])==s->position[i]);check(raw(velocity[i])==s->velocity[i]);}
 check(raw(p->height)==s->surface[0]);if(use)for(i=0;i<9;i++)check((u16)p->vertices[i]==s->surface[i+1]);
 check(p->metadata==s->surface[10]&&p->flags==s->surface[11]&&p->state==s->surface[12]&&(u32)p->value==s->surface[13]);output=0x13579BDF;return &output;
}
static int run(void){
 u32 i,j,k;
 for(rowIndex=0;rowIndex<sizeof(rows)/sizeof(rows[0]);rowIndex++){
  const Row *r=&rows[rowIndex];stepIndex=randomIndex=bad=output=0;knownSurface=0;outPosition=outSecond=outVelocity=outParameter=outScale=0;outLife=0;outAlpha=0;
  for(k=0;k<2;k++){
   u8 *b=(u8*)&storage[k];for(i=0;i<sizeof(storage[k]);i++)b[i]=(u8)((i+16)*19+r->seed+0xA5);
   storage[k].value.actor=&actors[k];storage[k].value.derivativeScale=2.f;storage[k].value.group=(u8)(k?0xFE:r->group);storage[k].value.context=(u8)(k?0x81:r->context);
  }
  for(i=0;i<4;i++)for(j=0;j<3;j++)pointer(i)[j]=((s32)(r->seed%17)-8)*.25f+i*3+j;
  D_800A1B74=number(0x3F19999A);D_800A1B78=-10000.f;D_800A1B7C=number(0x3FE66666);
  func_150F695C(pointer(0),pointer(1),pointer(2),pointer(3),number(r->fraction),&storage[0].value);
  comparePublic(r->final);check(stepIndex==r->count&&output==0x13579BDF);if(bad)return 42;
 }return 0;
}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){int code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
def main():
 target_packet.prepare()
 count=vectors();source=(O/'selected-source.c').read_text();a,z=function_span(source,'func_150F695C');body=source[a:z];types=source[source.index('typedef struct HeightActor71820'):source.index('/* Interpolate an emitter sample')]
 sdk=(O/'baseline/conker/src/game/generated_71820.c').read_text();actor_types='\n'.join(re.search(r'typedef struct '+name+r' \{[\s\S]*?\} '+name+r';',sdk).group()for name in('HeightCoordinates71820','HeightActor71820'))
 header='#include <ultra64.h>\n'+types+'\nf32 func_150ADA68(void);\nvoid func_150F695C(f32*,f32*,f32*,f32*,f32,Emitter1228D0*);\n'
 (O/'native-types.h').write_text(header);(O/'native-harness.c').write_text('#include "native-types.h"\n'+actor_types+'\n#include "native-vectors.h"\n'+HARNESS)
 controls={'wrong-size-factor':body.replace('* 2.0f','* 3.0f'),'lost-scale-multiply':body.replace('scale *=','scale ='),'wrong-surface-threshold':body.replace('< D_800A1B74','< D_800A1B7C'),'wrong-default-height':body.replace('surface.height = D_800A1B78','surface.height = D_800A1B7C'),'wrong-default-metadata':body.replace('surface.metadata = 0;','surface.metadata = 1;'),'wrong-alternate-threshold':body.replace('< 0.5f','< 0.25f'),'wrong-lifetime-word':body.replace('1, angle, lifetime, alpha','1, angle, 0, alpha'),'wrong-emitted-vector':body.replace('func_151D9014(interpolatedPosition, velocity','func_151D9014(interpolatedPosition, interpolatedDirection'),'wrong-group-byte':body.replace('alternate, emitter->group','alternate, emitter->context')}
 profiles=[];negative=[]
 for label,text,opt in [('O0',body,'-O0'),('O2',body,'-O2'),('O3',body,'-O3')]+[(n,b,'-O2')for n,b in controls.items()]:
  if label in controls:assert text!=body,label
  path=O/('native-'+label+'.c');path.write_text('#include "native-types.h"\n'+text+'\n');exe=O/('native-'+label)
  p=subprocess.run(native_command(opt)+['-fstrict-aliasing','-fno-inline','-flto','-Werror=lto-type-mismatch',str(path),str(O/'native-harness.c'),'-o',str(exe)],cwd=R,capture_output=True,text=True);(O/('native-'+label+'-build.txt')).write_text(p.stdout+p.stderr);assert p.returncode==0 and not(p.stdout or p.stderr),(label,p.stderr)
  p=subprocess.run([str(exe)],capture_output=True,timeout=30);assert p.returncode==(42 if label in controls else 0),(label,p.returncode)
  (negative if label in controls else profiles).append(dict(label=label,exit=p.returncode));print(json.dumps(dict(profile=label,exit=p.returncode)),flush=True)
 q=dict(cases_per_profile=count,profiles=profiles,effective_controls=negative,SDK32_layout=True,strict_aliasing_trapping_UBSan_LTO_types=True,separate_translation_units=True,original_guest_checked_vectors=True,all13_interpolation_argument_words_checked=True,all16_submission_argument_words_checked=True,signed_surface_address_word_round_trip_checked=True,complete_context_bytes=944,input_vector_bytes=48,global_bytes=12,defined_surface_fields_only=True,opaque_providers_not_actual_native_definitions=True,native_incoming_home_mutations_excluded=True,source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
