"""SDK32 actual-C execution against original-ISA-checked descriptor rows."""
import hashlib,json,math,resource,subprocess
from tools.experiments import game_point_effect_descriptor_15156d24_compile as r
from tools.experiments import game_point_effect_descriptor_15156d24_packet as target_packet
from tools.tests import game_point_effect_descriptor_15156d24_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
HEADER=r'''#include <ultra64.h>
#include "structs.h"
#include <string.h>
typedef struct {f32 x,y,z;} ResourceMotionVector;
typedef struct {f32 x,y,z;u32 retained0C;} ResourceEffectPoint15156B54;
static u32 copies;
void *memcpy(void*d,const void*s,size_t n){u8*a=d;const u8*b=s;size_t i;for(i=0;i<n;i++)a[i]=b[i];if(n==12)copies++;return d;}
'''
PROVIDERS=r'''
static f32 constants[7];static ResourceEffectPoint15156B54 position;
#define D_800A6040 constants[0]
#define D_800A6044 constants[1]
#define D_800A6048 constants[2]
#define D_800A604C constants[3]
#define D_800A6050 constants[4]
typedef char ABI[(sizeof(void*)==4&&sizeof(ResourceMotionVector)==12&&sizeof(ResourceEffectPoint15156B54)==16&&sizeof(PointEffectDescriptor15156D24)==144&&__builtin_offsetof(PointEffectDescriptor15156D24,field8C)==140&&__builtin_offsetof(PointEffectDescriptor15156D24,flags)==128)?1:-1];
typedef struct {u32 integers[4],sample,slot,alias,mutation,seed,initialPoint[4],initialConstants[7],wantedPoint[4],wantedConstants[7];u8 packet[144];} Row;
static const Row*item;static u32 ordinal,error,submits,mark;
static u8 *origin(void){return item->alias==0?(u8*)&position:(u8*)&constants[item->alias==1?0:2];}
static void putword(void*p,u32 n){__builtin_memcpy(p,&n,4);}
static f32 real(u32 n){f32 f;__builtin_memcpy(&f,&n,4);return f;}
static void effect(u32 which,u32 index){u32 i;
 if(which==0&&index==0&&(item->mutation&1)){for(i=0;i<5;i++)constants[i]=11.0f+i;for(i=0;i<3;i++){f32 f=40.0f+i;__builtin_memcpy(origin()+4*i,&f,4);}}
 if(which==1&&(item->mutation&2)){for(i=0;i<5;i++)constants[i]=-1.0f-i;for(i=0;i<3;i++){f32 f=-20.0f-i;__builtin_memcpy(origin()+4*i,&f,4);}}
}
s32 func_150ADA20(void){u32 n;if(ordinal>=4){error=1;return 0;}effect(0,ordinal);n=item->integers[ordinal++];return(s32)n;}
f32 func_150ADA68(void){if(ordinal!=2)error=2;effect(1,0);return real(item->sample);}
s32 func_151568F8(PointEffectDescriptor15156D24*p,s32 slot){const u8*bytes=(const u8*)p;u32 i,j,retained;
 if(slot!=(s32)(item->slot&255)||ordinal!=4||copies!=1)error=3;
 for(i=0;i<144;i++){retained=0;for(j=0;j<sizeof(padding)/sizeof(padding[0]);j++)if(i==padding[j])retained=1;if(!retained&&bytes[i]!=item->packet[i])error=4;}
 submits++;mark=0x13579BDF;return(s32)0xDEADBEEFu;
}
'''
HARNESS=r'''
static int equal(const void*a,const void*b,u32 n){const u8*x=a,*y=b;u32 i;for(i=0;i<n;i++)if(x[i]!=y[i])return 0;return 1;}
int run(void){u32 k,i;
 for(k=0;k<sizeof(rows)/sizeof(rows[0]);k++){
  item=&rows[k];for(i=0;i<4;i++)putword((u8*)&position+4*i,item->initialPoint[i]);for(i=0;i<7;i++)putword(&constants[i],item->initialConstants[i]);
  ordinal=error=submits=mark=copies=0;
  func_15156D24((ResourceEffectPoint15156B54*)origin(),(u8)item->slot);
  if(error||ordinal!=4||copies!=1||submits!=1||mark!=0x13579BDF)return 1;
  if(!equal(&position,item->wantedPoint,16)||!equal(constants,item->wantedConstants,28))return 2;
 }
 return 0;
}
'''
def main():
    target_packet.prepare()
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();body=text[text.index('void func_15156D24(ResourceEffectPoint15156B54 *point, u8 slot) {'):];body=body[:body.index('\n}')+2]
    rows=[];count=0
    for c in g.corpus():
        if c.fcsr or not math.isfinite(g.flt(c.sample)):continue
        initial=g.fixture(c);expected,calls,packet,status=g.reference(initial,c)
        original=g.Oracle(g.truth(),initial,c).run();assert original.observed==calls and g.public(original.memory)==g.public(expected)
        encoded=bytearray(packet)
        for off in g.WORDS:encoded[off:off+4]=encoded[off:off+4][::-1]
        for off in g.HALVES:encoded[off:off+2]=encoded[off:off+2][::-1]
        arrays=[c.integers,[c.sample,c.slot,c.alias,c.mutation,c.seed],
                [g.get(initial,g.POINT+4*i)for i in range(4)],[g.get(initial,g.GLOBALS[0]+4*i)for i in range(7)],
                [g.get(expected,g.POINT+4*i)for i in range(4)],[g.get(expected,g.GLOBALS[0]+4*i)for i in range(7)]]
        row='{'+','.join('{'+','.join('0x%Xu'%g.u32(v)for v in a)+'}'if i!=1 else','.join('0x%Xu'%g.u32(v)for v in a)for i,a in enumerate(arrays))
        row+=',{'+','.join(map(str,encoded))+'}}';rows.append(row);count+=1
    table='static const Row rows[]={\n'+',\n'.join(rows)+'\n};\n'
    padding='static const u32 padding[]={'+','.join(map(str,g.PADDING))+'};\n'
    variants=[('selected-'+opt[1:],body,opt,True)for opt in('-O0','-O2','-O3')]
    for label,old,new in(
        ('wrong-duration-modulus','% 3 + 7','% 4 + 7'),('signed-random-duration','(u32)func_150ADA20() % 3','func_150ADA20() % 3'),
        ('wrong-first-float','descriptor.secondValueBase = descriptor.secondValueRange = D_800A6040;','descriptor.secondValueBase = descriptor.secondValueRange = D_800A6044;'),
        ('wrong-trailing-byte','descriptor.field8C = 255;','descriptor.field8C = 254;'),('wrong-first-flag','descriptor.flags |= 0x40','descriptor.flags |= 0x80'),
        ('wrong-float-scale','* 150.0f','* 151.0f'),('wrong-float-base','+ 196.0f','+ 195.0f'),
        ('signed-slot','*point, u8 slot)','*point, s8 slot)')):
        assert old in body,label;variants.append((label,body.replace(old,new),'-O2',False))
    discarded='    func_150ADA20();';assert body.count(discarded)==1
    variants.append(('missing-discarded-draw',body.replace(discarded,''),'-O2',False))
    copy='    memcpy(&descriptor.position, point, sizeof(descriptor.position));';assert body.count(copy)==1
    late=body.replace(copy,'').replace('    descriptor.duration = (u32)func_150ADA20() % 3 + 7;',
        '    descriptor.duration = (u32)func_150ADA20() % 3 + 7;\n'+copy)
    variants.append(('point-copied-after-RNG',late,'-O2',False));results=[]
    for label,b,opt,valid in variants:
        path=r.O/('replay-native-'+label+'.c');exe=path.with_suffix('');path.write_text(HEADER+'\n'+r.DECL+'\n'+padding+'\n'+PROVIDERS+'\n'+b+'\n'+table+'\n'+HARNESS+'\n'+START)
        q=subprocess.run(native_command(opt)+['-mstackrealign','-fstrict-aliasing','-fno-inline','-fno-builtin','-o',str(exe),str(path)],cwd=r.R,capture_output=True,text=True)
        (r.O/('replay-native-'+label+'.compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr[-2500:])
        def disable_core():resource.setrlimit(resource.RLIMIT_CORE,(0,0))
        q=subprocess.run([str(exe)],cwd=r.R,capture_output=True,timeout=10,preexec_fn=disable_core)
        assert(q.returncode==0)==valid,(label,q.returncode,q.stderr);results.append(dict(name=label,profile=opt,expected_pass=valid,exit=q.returncode))
    report=dict(function=r.FN,cases_per_profile=count,profiles=3,executions=3*count,effective_source_controls=10,
        SDK32_descriptor_size144_and_field_offsets_checked=True,actual_C_body_SHA256=hashlib.sha256(body.encode()).hexdigest(),
        all131_initialized_descriptor_bytes_checked=True,retained_native_padding_not_read=True,
        all_public_point_and_constant_bytes_checked=True,all_native_expectations_rechecked_against_original_ISA=True,
        typed_memcpy_and_RNG_and_constructor_boundaries=True,UBSan_strict_aliasing_no_inline=True,results=results,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
