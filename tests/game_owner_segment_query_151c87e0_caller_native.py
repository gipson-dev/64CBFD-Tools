from tools.experiments import game_owner_segment_query_151c87e0_packet as target_packet
"""SDK32 caller proof using actual integer event storage and pointer conversion."""
import json,re,subprocess
from tools.experiments import game_owner_segment_query_151c87e0_compile as m
from tools.tests.test_game_projected_packet_draw import native_command

HARNESS=r'''
typedef struct {u8 before[0x138];s32 state;u8 middle[0x5A];u8 flags;} NativeOwner;
typedef struct {s32 addressWord; s32 stateWord;} NativeEvent;
static NativeOwner object;
static NativeEvent event;
static u8 actor[16],alternate[16];
static u32 queries,actions,queryAnswer,mutation,capturedActor,bad;
static u8 *capturedOwner;
_Static_assert(sizeof(void*)==4&&sizeof(s32)==4,"SDK32 event ABI");
_Static_assert(__builtin_offsetof(NativeOwner,state)==0x138&&__builtin_offsetof(NativeOwner,flags)==0x196,"event owner fields");
s32 func_151C87E0(u8 *a,u8 *b);
static void record_action(u32 a,u8*b){actions++;capturedActor=a;capturedOwner=b;}
#define func_151C899C(a,b) record_action((u32)(a),(u8*)(b))
CALLER
#undef func_151C899C
s32 __attribute__((noinline))func_151C87E0(u8*a,u8*b){queries++;if(a!=actor||b!=(u8*)&object)bad=1;if(mutation)event.addressWord=(s32)(u32)alternate;return(s32)queryAnswer;}
static int run(void){u32 code,flag,equal,selector,answer,change,count=0;static const u8 flags[]={0,2,0x10,255};static const u8 selectors[]={0,1,2,255};static const u32 answers[]={0,1,256,0xFFFFFFFFu};
for(code=0;code<256;code++)for(flag=0;flag<4;flag++)for(equal=0;equal<2;equal++)for(selector=0;selector<4;selector++)for(answer=0;answer<4;answer++)for(change=0;change<2;change++){
u32 expectedQueries=0,expectedActions=0,expectedActor=0;u8 expectedFlags=flags[flag];queries=actions=bad=capturedActor=0;capturedOwner=NULL;queryAnswer=answers[answer];mutation=change;object.flags=flags[flag];event.addressWord=(s32)(u32)actor;
if(code==0x3A){object.state=(s32)(u32)actor;if(!equal)object.state++;event.stateWord=selectors[selector];}
else{object.state=0x12345678;event.stateWord=equal?0x12345678:0x12345679;}
if(code==0x20&&equal&&(flags[flag]&0x10)){expectedQueries=1;if(queryAnswer){expectedActions=1;expectedActor=(u32)(change?alternate:actor);}}
if(code==0x3A&&equal){if(selectors[selector]==0)expectedFlags|=2;else if(selectors[selector]==1)expectedFlags&=0xFD;else if(selectors[selector]==2)expectedActions=1;}
func_151C86AC((u8*)&object,(u8*)&event,(u8)(0xABCD0000u|code));
if(bad||queries!=expectedQueries||actions!=expectedActions||object.flags!=expectedFlags)return 1;
if(actions&&(capturedActor!=expectedActor||capturedOwner!=(u8*)&object))return 2;
if((u32)event.addressWord!=(u32)(expectedQueries&&change?alternate:actor))return 3;
count++;}
return count==65536?0:4;}
void __attribute__((force_align_arg_pointer))_start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status));__builtin_unreachable();}
'''
def main():
    target_packet.prepare()
    source=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text() if target_packet.installed() else (m.O/'qualified-source.c').read_text()
    body=re.search(r'void func_151C86AC\([^;{]*\{\n.*?\n\}',source,re.S).group(0)
    assert 'func_151C87E0((u8 *)*(s32 *)event, *ownerHome)' in body
    text='#include <ultra64.h>\n'+HARNESS.replace('CALLER',body)
    out=m.O/'replay-caller-native';out.mkdir(exist_ok=True)
    for opt in ('-O0','-O2','-O3'):
        path=out/('caller'+opt+'.c');exe=path.with_suffix('');path.write_text(text)
        q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-fno-inline',str(path),'-o',str(exe)],cwd=m.R,capture_output=True,text=True)
        (out/('caller'+opt+'-compile.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        q=subprocess.run([str(exe)],capture_output=True,timeout=30);assert(q.returncode,q.stdout,q.stderr)==(0,b'',b''),(opt,q.returncode,q.stderr)
    q=dict(cases_per_profile=65536,executions=196608,profiles=['-O0','-O2','-O3'],
        actual_SDK32_event_caller_body=True,actual_declared_integer_event_words=True,
        integer_read_then_pointer_conversion=True,strict_aliasing_no_inline_UBSan=True,
        all256_event_codes_state_flag_selector_and_boolean_combinations=True,
        post_query_event_reload_and_action_arguments=True,action_boundary_macro_width_preserving=True,
        source_installed=target_packet.installed(),matching_credit=0)
    (m.O/'replay-caller-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
