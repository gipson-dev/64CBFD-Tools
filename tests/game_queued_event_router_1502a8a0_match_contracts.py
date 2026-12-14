"""Compile the actual recovered definitions with hard SDK32 API/layout controls."""
from tools.experiments.game_queued_event_router_1502a8a0_match import *
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.game_queued_event_router_1502a8a0_match_native import HEADER

ROOT_PINS='''
typedef void RootAPI(s32,s32,s32,s32,s32);
typedef s32 HandlerAPI(s32,s32,s32,s32,s32,u8*,u8*,u8*,s32);
typedef s32 FinalAPI(s32,s32,s32,s32,s32,u8*,u8*,u8*,s32,s32);
typedef u8*LookupAPI(u8);
typedef char root_type[__builtin_types_compatible_p(__typeof__(func_1502A8A0),RootAPI)?1:-1];
typedef char first_type[__builtin_types_compatible_p(__typeof__(func_1502460C),HandlerAPI)?1:-1];
typedef char middle_type[__builtin_types_compatible_p(__typeof__(func_150265CC),HandlerAPI)?1:-1];
typedef char final_type[__builtin_types_compatible_p(__typeof__(func_15029BB8),FinalAPI)?1:-1];
typedef char primary_type[__builtin_types_compatible_p(__typeof__(func_15083E90),LookupAPI)?1:-1];
typedef char secondary_type[__builtin_types_compatible_p(__typeof__(func_151149AC),LookupAPI)?1:-1];
typedef char kind_type[__builtin_types_compatible_p(__typeof__(((SequenceDispatchDescriptor50D80*)0)->kind),u16)?1:-1];
typedef char reference_type[__builtin_types_compatible_p(__typeof__(((SequenceDispatchDescriptor50D80*)0)->reference),u8)?1:-1];
typedef char meta_size[sizeof(SequenceDispatchDescriptor50D80)==8?1:-1];
typedef char meta_reference[__builtin_offsetof(SequenceDispatchDescriptor50D80,reference)==2?1:-1];
typedef char meta_alignment[__alignof__(SequenceDispatchDescriptor50D80)==2?1:-1];
'''
CALLER_PINS='''
typedef void ParentAPI(s32,s32);
typedef char parent_type[__builtin_types_compatible_p(__typeof__(func_15024130),ParentAPI)?1:-1];
typedef char queue_size[sizeof(Struct15024130)==12?1:-1];
typedef char queue_value[__builtin_offsetof(Struct15024130,unk0)==0?1:-1];
typedef char queue_priority[__builtin_offsetof(Struct15024130,unk4)==4?1:-1];
typedef char queue_channel[__builtin_offsetof(Struct15024130,unk8)==8?1:-1];
typedef char queue_parameter[__builtin_offsetof(Struct15024130,unkA)==10?1:-1];
typedef char channel_type[__builtin_types_compatible_p(__typeof__(((Struct15024130*)0)->unk8),u8)?1:-1];
typedef char parameter_type[__builtin_types_compatible_p(__typeof__(((Struct15024130*)0)->unkA),u16)?1:-1];
typedef char priority_type[__builtin_types_compatible_p(__typeof__(((Struct15024130*)0)->unk4),s32)?1:-1];
'''
def main():
    dest=O/'contracts-v15.json';assert not dest.exists();whole=(O/'selected-v8.c').read_text();a,b=function_span(whole,FN);root=whole[a:b];a,b=function_span(whole,'func_15024130');caller=whole[a:b]
    negatives={
      'return':ROOT_PINS.replace('typedef void RootAPI','typedef s32 RootAPI'),
      'narrow-channel':ROOT_PINS.replace('RootAPI(s32,s32,s32,s32,s32)','RootAPI(s32,u8,s32,s32,s32)'),
      'narrow-parameter':ROOT_PINS.replace('RootAPI(s32,s32,s32,s32,s32)','RootAPI(s32,s32,u16,s32,s32)'),
      'first-arity':ROOT_PINS.replace('HandlerAPI(s32,s32,s32,s32,s32,u8*,u8*,u8*,s32)','HandlerAPI(s32,s32,s32,s32,s32,u8*,u8*,u8*)'),
      'final-arity':ROOT_PINS.replace('FinalAPI(s32,s32,s32,s32,s32,u8*,u8*,u8*,s32,s32)','FinalAPI(s32,s32,s32,s32,s32,u8*,u8*,u8*,s32)'),
      'lookup-wide':ROOT_PINS.replace('LookupAPI(u8)','LookupAPI(s32)'),
      'kind-signed':ROOT_PINS.replace(')->kind),u16',' )->kind),s16'),
      'reference-signed':ROOT_PINS.replace(')->reference),u8',' )->reference),s8'),
      'descriptor-size':ROOT_PINS.replace('==8','==12'),
      'reference-offset':ROOT_PINS.replace('reference)==2','reference)==3'),
      'descriptor-alignment':ROOT_PINS.replace('50D80)==2','50D80)==4')}
    caller_bad={'return':CALLER_PINS.replace('typedef void ParentAPI','typedef s32 ParentAPI'),'count-width':CALLER_PINS.replace('ParentAPI(s32,s32)','ParentAPI(s16,s32)'),'size':CALLER_PINS.replace('==12','==16'),'channel-signed':CALLER_PINS.replace(')->unk8),u8',' )->unk8),s8'),'parameter-width':CALLER_PINS.replace(')->unkA),u16',' )->unkA),u32'),'priority-signedness':CALLER_PINS.replace(')->unk4),s32',' )->unk4),u32')}
    good=[];bad=[]
    for owner,body,pins,controls in(('root',root,ROOT_PINS,negatives),('caller',caller,CALLER_PINS,caller_bad)):
        for opt in('-O0','-O2'):
            for name,checks in [('positive',pins),*controls.items()]:
                p=O/('SDK-v15-'+owner+'-'+opt[1:]+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(HEADER+'\n'+body+'\n'+checks)
                q=subprocess.run(native_command(opt)+['-c',str(p),'-o',str(obj)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
                if name=='positive':assert q.returncode==0 and not(q.stdout or q.stderr),(p.name,q.stderr);good.append(p.name)
                else:assert checks!=pins and q.returncode!=0 and q.stderr,('Ineffective type gate',p.name);bad.append(p.name)
    row=dict(passed=True,recovered_function_quiet_compiles=good,effective_wrong_layout_or_API_rejects=bad,root_definition_and_actual_caller_definition_checked=True,all_five_root_words_nine_ten_handler_words_and_byte_lookup_API=True,descriptor8_alignment2_kind16_reference8_and_queue12_proven=True,shared_headers_unchanged=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
