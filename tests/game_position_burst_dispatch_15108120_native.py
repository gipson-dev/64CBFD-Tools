from tools.experiments import game_position_burst_dispatch_15108120_packet as target_packet
"""SDK32 actual body, declared actor/packet objects and effect-provider ABI."""
import hashlib,json,subprocess
from tools.experiments import game_position_burst_dispatch_15108120_compile as r
from tools.tests import game_position_burst_dispatch_15108120_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
def body():
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/(g.LABEL+'-source.c')).read_text();a=text.index('/* Submit the captured actor position');return text[a:text.index('\n}',a)+2]
def fixture():
    rows=['{0x%Xu,0x%Xu,0x%Xu,0x%Xu,%d}'%(c.random,c.y,c.channel,c.context,c.mutation)for c in g.cases()if c.y&0x7F800000!=0x7F800000]
    return '#include <ultra64.h>\n'+r.DECLARATIONS+r'''
typedef char ABI[(sizeof(void*)==4&&sizeof(struct17)==12&&sizeof(BurstConfiguration15108120)==60&&sizeof(struct127)==0x32C)?1:-1];
typedef char Fields[(__builtin_offsetof(BurstConfiguration15108120,position)==8&&__builtin_offsetof(BurstConfiguration15108120,scale)==48&&__builtin_offsetof(struct127,x_position)==20)?1:-1];
struct Case{u32 random,y,channel,context;u32 mutation;};
static const struct Case cases[]={ROWS};
static const struct Case *current;
static struct127 actor;
static struct17 point;
static int stage,error;
s32 D_800A2430;
f32 D_800A2434,D_800A2438,D_800A243C,D_800A2440,D_800A2444;
static f32 floating(u32 x){f32 f;__builtin_memcpy(&f,&x,4);return f;}
static u32 word(f32 f){u32 x;__builtin_memcpy(&x,&f,4);return x;}
static int equal(const void *a,const void *b,u32 n){const u8 *x=a,*y=b;u32 i;for(i=0;i<n;i++)if(x[i]!=y[i])return 0;return 1;}
static void mutate(u32 which){
 if(current->mutation&which){
  actor.x_position=floating(0xC1100000|which);actor.y_position=floating(0x42C80000|which);actor.z_position=floating(0x80000000|which);
  D_800A2430=227;D_800A2434=floating(0x3F000000);D_800A2438=floating(0x3F400000);D_800A243C=floating(0xBE800000);D_800A2440=floating(0x3E800000);D_800A2444=floating(0x41200000);
 }
}
s32 func_150ADA20(void){s32 value;__builtin_memcpy(&value,&current->random,4);if(stage++!=0)error=1;mutate(1);return value;}
void func_150E83AC(struct17 *p,s16 lifetime,u8 channel,s32 context){
 if(stage++!=1||!equal(p,&point,12)||(u32)lifetime!=current->random%201U+500U||channel!=(current->channel&255)||(u32)context!=current->context)error=2;
 mutate(2);p->unk0=floating(0xFEDCBA98);
}
void func_15152190(BurstConfiguration15108120 *p,s32 *selector,f32 *scale,s32 count,f32 amount,u8 mode,u8 channel,s32 context){
 BurstConfiguration15108120 expected;
 expected.count=15;expected.countRange=8;expected.position=point;expected.position.unk4=floating(current->y)+30.0f;
 expected.angle=0;expected.angleRange=255;expected.pitch=-64;expected.pitchRange=41;
 expected.speed=8.0f;expected.speedRange=10.0f;expected.vertical=D_800A243C;expected.verticalRange=D_800A2440;
 expected.lifetime=39;expected.lifetimeRange=20;expected.scale=D_800A2438;expected.scaleRange=D_800A2438;expected.spread=D_800A2444;
 if(stage++!=2||!equal(p,&expected,60)||selector!=&D_800A2430||scale!=&D_800A2434||count!=1||word(amount)!=0x42200000||mode!=0||channel!=(current->channel&255)||(u32)context!=current->context)error=3;
 mutate(4);p->count=0;
}
void func_15136C3C(struct127 *p,u8 a,u8 b,u8 c,u8 d,u8 e,u8 channel,s32 context){
 if(stage++!=3||p!=&actor||a!=1||b!=1||c!=1||d||e||channel!=(current->channel&255)||(u32)context!=current->context)error=4;
}
'''.replace('ROWS',',\n'.join(rows))
def main():
    target_packet.prepare()
    selected=body();header=fixture();variants=[('selected-O0',selected,'-O0',True),('selected-O2',selected,'-O2',True),('selected-O3',selected,'-O3',True)]
    raised='    raised.unk0 = source->x_position;\n    raised.unk4 = source->y_position + 30.0f;\n    raised.unk8 = source->z_position;\n'
    assert selected.count(raised)==1
    late=selected.replace(raised,'').replace('    packet.scaleRange = packet.scale = D_800A2438;',raised+'    packet.scaleRange = packet.scale = D_800A2438;')
    variants.append(('late-raised-capture',late,'-O2',False))
    for name,old,new in[('wrong-raise','+ 30.0f','+ 29.0f'),('wrong-random-bound','% 201U','% 200U'),('wrong-signed-random','(u32)func_150ADA20() % 201U + 500U','func_150ADA20() % 201 + 500'),('wrong-count','packet.count = 15;','packet.count = 14;'),('wrong-common-scale','packet.scale = D_800A2438;','packet.scale = D_800A243C;'),('wrong-final-context','func_15136C3C(source, 1, 1, 1, 0, 0, channel, context);','func_15136C3C(source, 1, 1, 1, 0, 0, channel, context ^ 1);')]:
        assert selected.count(old)==1,(name,old);variants.append((name,selected.replace(old,new),'-O2',False))
    harness=r'''
void func_15108120(struct127 *,u8,s32);
int run(void){u32 i,j;u8 *bytes=(u8 *)&actor;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  current=&cases[i];for(j=0;j<sizeof(actor);j++)bytes[j]=0;
  actor.x_position=floating(0x3F800001);actor.y_position=floating(current->y);actor.z_position=floating(0xC0400001);
  point.unk0=actor.x_position;point.unk4=actor.y_position;point.unk8=actor.z_position;
  D_800A2430=226;D_800A2434=floating(0x3F800000);D_800A2438=floating(0x3E9C28F6);D_800A243C=floating(0xBF4CCCCD);D_800A2440=floating(0x3EB020C5);D_800A2444=floating(0x41D349BB);
  stage=error=0;func_15108120(&actor,current->channel,(s32)current->context);if(error)return error;if(stage!=4)return 5;
 }
 return 0;
}
'''
    results=[]
    for name,text,opt,valid in variants:
        src=r.O/('replay-native-'+name+'.c');exe=src.with_suffix('');src.write_text(header+'\n'+text+'\n'+harness+'\n'+START)
        command=native_command(opt)+['-fstrict-aliasing','-fno-inline','-fno-builtin','-Wno-unused-variable','-o',str(exe),str(src)];p=subprocess.run(command,cwd=r.R,capture_output=True,text=True);(r.O/('replay-native-'+name+'.compile.log')).write_text(p.stdout+p.stderr);assert p.returncode==0 and not(p.stdout or p.stderr),(name,p.stderr)
        q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert(q.returncode==0)==valid,(name,q.returncode,q.stderr);results.append(dict(name=name,optimization=opt,valid=valid,exit=q.returncode))
    count=sum(c.y&0x7F800000!=0x7F800000 for c in g.cases());q=dict(cases_per_profile=count,profiles=3,executions=count*3,effective_source_controls=7,SDK32_declared_actor_position_and_packet_objects=True,all60_packet_bytes_and_all_call_arguments_qualified=True,strict_aliasing_no_inline_UBSan_traps=True,domain='Finite native positions; wider nonfinite guest patterns do not establish FCSR parity',actual_body_SHA256=hashlib.sha256(selected.encode()).hexdigest(),results=results,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
