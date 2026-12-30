"""SDK32 typed source, complete object bytes and independent Python expectations."""
from pathlib import Path
from tools.experiments import game_resource_slot_initializer_1500ac14_packet as target_packet
import hashlib,json,re,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_resource_slot_initializer_1500ac14_reference as cases
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
def indexed_controls(body):
 """Mutate the indexed initializer while keeping the historical pointer tests below."""
 slot='D_800DDA90[index]'
 span='span = D_80095CE0[id].span;'
 load=slot+'.address = func_1502B020'
 stale=body.replace('    u32 span;', '    u32 span, priorSpan;')
 stale=stale.replace(load, 'priorSpan = D_80095CE0[id].span;\n            '+load)
 return {
  'lost-pending-clear':body.replace(slot+'.pending = NULL;', ''),
  'lost-state-clear':body.replace(slot+'.state = 0;', ''),
  'wrong-disabled-ID':body.replace('id != 255', 'id != 65535'),
  'lost-force-59':body.replace(' || D_800BE4A0[index].id == 59', ''),
  'round-down-size':body.replace('(size + 15U) & ~15U', 'size & ~15U'),
  'aligned-zero-test':body.replace('size == 0 ||', slot+'.alignedSize == 0 ||'),
  'signed-span':body.replace(span, 'span = (s16)D_80095CE0[id].span;'),
  'wrong-second-divisor':body.replace('<< 6) / 5', '<< 6) / 4'),
  'lost-halfword-bias':body.replace('<< 6) / 5) - 1;', '<< 6) / 5);'),
  'stale-descriptor':stale.replace(span, 'span = priorSpan;'),
 }


def main(source=None, O=O):
 if source is None:
  target_packet.prepare()
  source=(O/'selected-source.c').read_text()
  installed=target_packet.installed()
 else:
  installed=source==(R/'conker/src/game_36680.c').read_text()
 lo,hi=function_span(source,'func_1500AC14');body=source[lo:hi]
 channel=next(line for line in source.splitlines()if line.startswith('typedef struct { u8 flags, value;'))
 dimension=next(line for line in source.splitlines()if line.startswith('typedef struct { u16 first, second;'))
 header='#include <ultra64.h>\n#include <stdarg.h>\n#include "resource_slots.h"\n'+channel+'\n'+dimension+'''
extern ChannelPreset36680 D_80095CE0[65536];
extern ResourceDimensions36680 D_800DDB80[15];extern u16 D_800BE478[15];
u32 func_1502B020(u32 *,u32,...);void func_1500AC14(void);
typedef struct {
 u32 seed,mutation,n;
 u16 ids[15],enables[15];
 ResourceSlot slots[15];ResourcePreset finalPresets[15];u16 finalEnables[15];ResourceDimensions36680 output[15];
 u32 callIDs[15],callIndices[15];u16 spans[15];u8 divisors[15];
} Case;
void setup(const Case*);u32 finish(void);
'''
 (O/'native-gate.h').write_text(header)
 fmt=lambda vs:','.join(str(cases.U(v))+'u'for v in vs)
 rows=[]
 for c in cases.corpus():
  before=cases.fixture(c);state,calls,trap=cases.reference(c);assert not trap
  slot=lambda s:'{'+fmt(s[:2])+',((void*)'+str(s[2])+'u),'+str(s[3])+'u,{'+fmt(s[4])+'}}'
  pair=lambda p:'{'+fmt(p)+'}'
  pad=lambda vs:vs+[0]*(15-len(vs))
  rows.append('{'+fmt((c.seed,c.mutation,len(calls)))+',{'+fmt([p[0]for p in before['presets']])+'},{'+fmt(before['enables'])+'},{'+','.join(map(slot,state['slots']))+'},{'+','.join(map(pair,state['presets']))+'},{'+fmt(state['enables'])+'},{'+','.join(map(pair,state['output']))+'},{'+fmt(pad([a['identity']for a in calls]))+'},{'+fmt(pad([a['index']for a in calls]))+'},{'+fmt(pad([a['span']for a in calls]))+'},{'+fmt(pad([a['divisor']for a in calls]))+'}}')
 provider='''#include "native-gate.h"
typedef char Layout[(sizeof(void*)==4&&sizeof(u32)==4&&sizeof(ResourceSlot)==16&&sizeof(ResourcePreset)==4&&sizeof(ResourceDimensions36680)==4&&sizeof(ChannelPreset36680)==10&&__builtin_offsetof(ResourceSlot,pending)==8&&__builtin_offsetof(ResourceSlot,state)==12&&__builtin_offsetof(ChannelPreset36680,span)==2&&__builtin_offsetof(ChannelPreset36680,divisor)==8)?1:-1];
ResourceSlot D_800DDA90[15];ResourcePreset D_800BE4A0[15];ResourceDimensions36680 D_800DDB80[15];u16 D_800BE478[15];
ChannelPreset36680 D_80095CE0[65536];static ChannelPreset36680 wantedDescriptors[65536];
static const Case*c;static u32 ordinal,error;static u32*firstSize;
static u16 span(u32 id){return(id+c->seed)%5==0?0:(u16)((id*23+c->seed*3)^0xa55a);}
static u8 divisor(u32 id){return 1+(id*7+c->seed)%255;}
static u32 equal(const void*a,const void*b,u32 n){const u8*x=a,*y=b;u32 i;for(i=0;i<n;i++)if(x[i]!=y[i])return 0;return 1;}
__attribute__((noipa))void setup(const Case*next){u32 i;c=next;ordinal=error=0;firstSize=0;
 for(i=0;i<sizeof(D_800DDA90);i++)((u8*)D_800DDA90)[i]=(u8)(i*13+c->seed+0x5a);
 for(i=0;i<15;i++){D_800DDA90[i].address=0xc1000000u^c->seed^i*0x202u;D_800DDA90[i].alignedSize=0xd2000000u^c->seed^i*0x505u;D_800DDA90[i].pending=(void*)(0x11000000u|((c->seed+i*4)&0xfffffcu));D_800BE4A0[i].id=c->ids[i];D_800BE4A0[i].retained=c->seed+i*0x4444u+0x1379;D_800BE478[i]=c->enables[i];D_800DDB80[i].first=c->seed^0x5511u^i*0x1234u;D_800DDB80[i].second=c->seed^0x66aau^i*0x2233u;}
 for(i=0;i<sizeof(D_80095CE0);i++)((u8*)D_80095CE0)[i]=(u8)(i*13+c->seed+0xa5);
 for(i=0;i<65536;i++){D_80095CE0[i].span=span(i);D_80095CE0[i].divisor=divisor(i);}
 for(i=0;i<sizeof(D_80095CE0);i++)((u8*)wantedDescriptors)[i]=((u8*)D_80095CE0)[i];
 for(i=0;i<c->n;i++){wantedDescriptors[c->callIDs[i]].span=c->spans[i];wantedDescriptors[c->callIDs[i]].divisor=c->divisors[i];}}
__attribute__((noipa))u32 func_1502B020(u32*size,u32 depth,...){va_list path;u32 n=ordinal++,id,index,nxt;u32 amounts[9]={0,1,15,16,17,0x0fffffff,0xfffffff0,0xfffffff1,0xffffffff};
 va_start(path,depth);if(depth!=2||va_arg(path,s32)!=0)error=1;id=(u32)va_arg(path,s32);va_end(path);
 if(n>=c->n||n>=15){error=2;n%=15;}if(id!=c->callIDs[n]||id>=65536)error=3;id&=65535;
 if(!size||((u32)size&3))error=4;if(!firstSize)firstSize=size;else if(firstSize!=size)error=5;
 index=c->callIndices[n];nxt=(index+1)%15;
 if(c->mutation&1){D_80095CE0[id].span=(c->seed+n)%4==0?0:(u16)(0x8000u+c->seed+n*771u);D_80095CE0[id].divisor=1+(c->seed^(n*31337u))%255;}
 if(c->mutation&2){static const u16 ids[5]={255,59,0,65535,32768},flags[4]={0,1,0x8000,65535};D_800BE4A0[index].id^=0x8000;D_800BE4A0[nxt].id=ids[(c->seed+n)%5];D_800BE478[nxt]=flags[(c->seed+n+1)%4];}
 if(c->mutation&4){D_800DDA90[index].pending=(void*)(0x34000000u|((c->seed+n*64u)&0xfffffcu));D_800DDA90[index].state=c->seed+n+0xe0;D_800DDA90[index].retained0D[n%3]^=0x5a;D_800DDA90[nxt].address=0x56780000u^c->seed^n;D_800DDA90[nxt].pending=(void*)(0x45000000u|((c->seed+n*128u)&0xfffffcu));D_800DDA90[nxt].state=c->seed+n+0xb0;D_800DDA90[nxt].retained0D[(n+1)%3]^=0xa5;D_800DDB80[nxt].first^=0x3300;D_800DDB80[nxt].second=c->seed+n*31u;}
 *size=amounts[(c->seed+n)%9];return 0x12340000u^(c->seed*65537u)^(n*0x10101u);}
__attribute__((noipa))u32 finish(void){return error||ordinal!=c->n||!equal(D_800DDA90,c->slots,sizeof(D_800DDA90))||!equal(D_800BE4A0,c->finalPresets,sizeof(D_800BE4A0))||!equal(D_800BE478,c->finalEnables,sizeof(D_800BE478))||!equal(D_800DDB80,c->output,sizeof(D_800DDB80))||!equal(D_80095CE0,wantedDescriptors,sizeof(D_80095CE0));}
'''
 (O/'native-provider.c').write_text(provider)
 driver='#include "native-gate.h"\nstatic const Case rows[]={\n'+',\n'.join(rows)+'''};
__attribute__((force_align_arg_pointer,noreturn))void _start(void){u32 i,result=0;for(i=0;i<sizeof(rows)/sizeof(rows[0]);i++){setup(&rows[i]);func_1500AC14();if(finish()){result=42;break;}}__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
 (O/'native-driver.c').write_text(driver)
 def run(label,body,opt,expected):
  file=O/(label+'.c');file.write_text('#include "native-gate.h"\n'+body+'\n');binary=O/label
  flags=native_command(opt)+['-I',str(O/'typed-include'),'-fstrict-aliasing','-flto','-Werror=lto-type-mismatch']
  q=subprocess.run(flags+[str(file),str(O/'native-provider.c'),str(O/'native-driver.c'),'-o',str(binary)],cwd=R,capture_output=True,text=True);(O/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr)
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode==expected,(label,q.returncode,expected);print(json.dumps(dict(check=label,exit=q.returncode)),flush=True);return dict(name=label,exit=q.returncode)
 profiles=[run('native-'+opt[1:],body,opt,0)for opt in('-O0','-O2','-O3')]
 controls=indexed_controls(body) if "D_800DDA90[index].address" in body else {
 'lost-pending-clear':body.replace('slot->pending = NULL;',''),
 'lost-state-clear':body.replace('slot->state = 0;',''),
 'wrong-disabled-ID':body.replace('if (id == 255)','if (id == 65535)'),
 'lost-force-59':body.replace(' || (id == 59) != 0','').replace(' || id == 59',''),
 'round-down-size':body.replace('(divisor + 15U) & ~15U','divisor & ~15U'),
 'aligned-zero-test':body.replace('if (divisor == 0 || value == 0)','if (slot->alignedSize == 0 || value == 0)'),
 'signed-span':body.replace('value = D_80095CE0[id].span;','value = (s16)D_80095CE0[id].span;'),
 'wrong-second-divisor':body.replace('<< 6) / 5','<< 6) / 4'),
 'lost-halfword-bias':body.replace('dimensions->second = (((value / divisor) << 6) / 5) - 1;','dimensions->second = (((value / divisor) << 6) / 5);'),
 'stale-descriptor':body.replace('    u32 value;','    u32 value;\n    u32 priorSpan;').replace('            value = func_1502B020','            priorSpan = D_80095CE0[id].span;\n            value = func_1502B020').replace('value = D_80095CE0[id].span;','value = priorSpan;')}
 negatives=[]
 for label,changed in controls.items():assert changed!=body;negatives.append(run('control-'+label,changed,'-O2',42))
 q=dict(cases_per_profile=len(rows),profiles=profiles,effective_controls=negatives,SDK32_layout=True,strict_aliasing_trapping_UBSan_LTO_types=True,full_object_bytes=dict(slots=240,presets=60,enables=30,output=60,descriptors=655360),synthetic_descriptor_capacity=65536,retail_descriptor_capacity_claimed=False,provider_mutation_modes=8,provider_four_argument_words_checked=True,stable_aligned_size_out_pointer=True,actual_provider_definition_link_pending=True,native_zero_divisor_excluded=True,source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=installed,matching_credit=0,compiler_warnings=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
