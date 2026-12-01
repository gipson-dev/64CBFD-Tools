"""Execute the actual C constructor with independent original-ISA-checked rows."""
import hashlib,json,resource,subprocess
from tools.experiments import game_paired_packet_constructor_151568f8_compile as r
from tools.experiments import game_paired_packet_constructor_151568f8_packet as target_packet
from tools.tests import game_paired_packet_constructor_151568f8_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

HEADER='''#include <ultra64.h>
#include "structs.h"
typedef struct {f32 x,y,z;} ResourceMotionVector;
'''
PROVIDERS=r'''
typedef char ABI[(sizeof(void*)==4&&sizeof(PointEffectDescriptor15156D24)==144&&sizeof(WidePacket151568F8)==72&&sizeof(RadialPacket151568F8)==112&&__builtin_offsetof(RadialPacket151568F8,position)==48&&__builtin_offsetof(RadialPacket151568F8,direction)==72&&__builtin_offsetof(RadialPacket151568F8,flags)==88)?1:-1];
typedef struct {u32 slot,mode,answer;u8 initial[144],changed[144],wide[72],radial[112];} Row;
static const Row *item;
static PointEffectDescriptor15156D24 input;
static u32 error,stage;
static int equal(const void*a,const void*b,u32 n){const u8*x=a,*y=b;u32 i;for(i=0;i<n;i++)if(x[i]!=y[i])return 0;return 1;}
void func_151539B4(WidePacket151568F8*p,u8 slot){u32 i;
 if(stage++!=0||slot!=(item->slot&255))error=1;
 for(i=0;i<sizeof(wide_initialized)/sizeof(wide_initialized[0]);i++){u32 j=wide_initialized[i];if(((const u8*)p)[j]!=item->wide[j])error=2;}
 __builtin_memcpy(&input,item->changed,144);
}
void *func_15130374(void*p,u8 mode,s32 zero,u8 slot,s32 final){u32 i;
 if(stage++!=1||mode!=item->mode||zero||slot!=(item->slot&255)||final)error=3;
 for(i=0;i<sizeof(radial_initialized)/sizeof(radial_initialized[0]);i++){u32 j=radial_initialized[i];if(((const u8*)p)[j]!=item->radial[j])error=4;}
 return(void*)item->answer;
}
'''
HARNESS=r'''
int run(void){u32 k;void *answer;
 for(k=0;k<sizeof(rows)/sizeof(rows[0]);k++){
  item=&rows[k];__builtin_memcpy(&input,item->initial,144);stage=error=0;
  answer=func_151568F8(&input,(u8)item->slot);
  if(error||stage!=2||answer!=(void*)item->answer)return 1;
  if(!equal(&input,item->changed,144))return 2;
 }
 return 0;
}
'''
INPUT_WORDS=(0,4,8,0x18,0x1C,0x20,0x24,0x38,0x3C,0x4C,0x50,0x58,0x5C,0x6C,0x70,0x7C,0x80)
INPUT_HALVES=(0xC,0xE,0x10,0x12,0x14,0x16,0x32,0x34,0x36,0x42,0x44,0x48,0x54,0x74,0x76,0x78)
WIDE_WORDS=(4,8,12,0x18,0x1C,0x20,0x24,0x38,0x3C)
WIDE_HALVES=(0,2,0x10,0x12,0x14,0x16,0x32,0x34,0x36,0x42,0x44)
RADIAL_WORDS=(0,4,0xC,0x10,0x24,0x28,0x2C,0x30,0x34,0x38,0x48,0x4C,0x50,0x54,0x58)
RADIAL_HALVES=(8,0xA,0x1E,0x20,0x22)
def native_bytes(raw,words,halves):
    result=bytearray(raw)
    for n,fields in((4,words),(2,halves)):
        for off in fields:result[off:off+n]=result[off:off+n][::-1]
    return result
def main():
    target_packet.prepare()
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();at=text.index('void *func_151568F8(PointEffectDescriptor15156D24 *input, u8 slot) {')
    end=text.index('\n}',at)+2;body=text[at:end]
    start=text.index('typedef struct {\n    ResourceMotionVector position;');declarations=text[start:at]
    rows=[]
    for c in g.corpus():
        initial=g.fixture(c);wanted,calls,answer=g.reference(initial,c)
        actual=g.Oracle(g.truth(),initial,c).run();assert actual.observed==calls and actual.r[2]==answer
        arrays=[native_bytes(g.data(initial,g.pointer(c),144),INPUT_WORDS,INPUT_HALVES),
            native_bytes(g.data(wanted,g.pointer(c),144),INPUT_WORDS,INPUT_HALVES),
            native_bytes(calls[0][2],WIDE_WORDS,WIDE_HALVES),native_bytes(calls[1][2],RADIAL_WORDS,RADIAL_HALVES)]
        row='{'+','.join('0x%Xu'%v for v in(g.u32(c.slot),calls[1][1][1],answer))+','
        row+=','.join('{'+','.join(map(str,a))+'}'for a in arrays)+'}';rows.append(row)
    table='static const Row rows[]={\n'+',\n'.join(rows)+'\n};\n'
    masks='\n'.join('static const u32 '+name+'[]={'+','.join(map(str,values))+'};'for name,values in(('wide_initialized',g.WIDE_INITIALIZED),('radial_initialized',g.RADIAL_INITIALIZED)))+'\n'
    variants=[('selected-'+opt[1:],body,opt,True)for opt in('-O0','-O2','-O3')]
    for label,old,new in(
        ('wrong-wide-count','wide.countBase = input->countBase;','wide.countBase = input->countRange;'),
        ('wrong-radial-kind','radial.kind = input->radialKind;','radial.kind = input->wideKind;'),
        ('wrong-slot','input->mode, 0, slot, 0','input->mode, 0, slot + 1, 0'),
        ('wrong-mode','input->mode, 0, slot, 0','0, 0, slot, 0'),
        ('wrong-zero54','radial.zero54 = 0.0f','radial.zero54 = 1.0f'),
        ('wrong-value-pair','&input->value6C','&input->value70'),
        ('wrong-return','return func_15130374(&radial, input->mode, 0, slot, 0);','func_15130374(&radial, input->mode, 0, slot, 0); return NULL;')):
        assert old in body,label;variants.append((label,body.replace(old,new),'-O2',False))
    assignment='    radial.kind = input->radialKind;'
    assert body.count(assignment)==1
    early=body.replace(assignment,'').replace('    func_151539B4(&wide, slot);',assignment+'\n    func_151539B4(&wide, slot);')
    variants.append(('kind-copied-before-provider',early,'-O2',False));results=[]
    for label,b,opt,valid in variants:
        path=r.O/('replay-native-'+label+'.c');exe=path.with_suffix('')
        path.write_text(HEADER+'\n'+declarations+'\n'+masks+'\n'+PROVIDERS+'\n'+b+'\n'+table+'\n'+HARNESS+'\n'+START)
        q=subprocess.run(native_command(opt)+['-mstackrealign','-fstrict-aliasing','-fno-inline','-fno-builtin','-o',str(exe),str(path)],cwd=r.R,capture_output=True,text=True)
        (r.O/('replay-native-'+label+'.compile.log')).write_text(q.stdout+q.stderr)
        assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr[-2500:])
        def disable_core():resource.setrlimit(resource.RLIMIT_CORE,(0,0))
        q=subprocess.run([str(exe)],cwd=r.R,capture_output=True,timeout=10,preexec_fn=disable_core)
        assert(q.returncode==0)==valid,(label,q.returncode,q.stderr)
        results.append(dict(name=label,profile=opt,expected_pass=valid,exit=q.returncode))
    report=dict(function=r.FN,cases_per_profile=len(rows),profiles=3,executions=3*len(rows),effective_source_controls=8,
        actual_C_body_SHA256=hashlib.sha256(body.encode()).hexdigest(),SDK32_sizes_and_offsets_checked=True,
        all70_initialized_wide_and84_initialized_radial_bytes_checked=True,retained_native_padding_not_read=True,
        all144_public_input_bytes_checked=True,all_native_expectations_rechecked_against_original_ISA=True,
        typed_provider_boundaries_and_pointer_return=True,post_wide_provider_mutation=True,
        UBSan_strict_aliasing_no_inline=True,results=results,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
