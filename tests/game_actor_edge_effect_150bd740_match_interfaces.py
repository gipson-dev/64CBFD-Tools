"""Existing caller contract, SDK32 layouts and minimum mixed-float prototypes."""
from tools.tests.game_actor_edge_effect_150bd740_match_native import *
import ast
def gpr_decoder():
    text=(B/'tools/tests/game_actor_effect_dispatch_151c9ba0_match_interfaces.py').read_text()
    node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=='gpr_effects');scope={}
    exec(compile(ast.get_source_segment(text,node),'<frozen-GPR-operands>','exec'),scope)
    return scope['gpr_effects']
def main():
    dest=O/'interfaces-v21.json';assert not dest.exists();inv=json.loads((O/'inventory-v7.json').read_bytes())
    assert len(inv['actual_direct_callers'])==1 and inv['actual_direct_callers'][0]['function']=='func_15171BF4'
    assert not inv['unowned_literal_JALs']and not inv['exact_word_pointer_literals']
    caller_source=(B/'conker/src/game/generated_19E040.c').read_text()
    assert 'void func_150BD740(u8 *actor, u8 flags, s32 mode);'in caller_source
    assert 'func_150BD740(actor, flags, 1);'in caller_source
    root,harness,count=prepare();opening=root.index('void '+FN+'(u8 *actor');header=root[:opening];signature=root[opening:root.index('{',opening)].strip()
    pins=('sizeof(void*)==4','sizeof(f32)==4','sizeof(s32)==4','sizeof(u8)==1','sizeof(EdgeEffectPoint150BD740)==12',
        'sizeof(D_8009FF40)==48','sizeof(D_8009FF70)==48','sizeof(D_8009FFA0)==48')
    positive=header+'''void(*volatile root)(u8*,u8,s32)=func_150BD740;
void(*volatile transform)(f32*,f32*,u8*)=func_15143134;
void(*volatile submit)(f32,f32,f32,f32,f32,f32,f32,s32,s32,f32,void*,u8)=func_1514C470;
void pins(void){
'''+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    checks={
        'positive':positive,
        'bad-layout':positive.replace('sizeof(EdgeEffectPoint150BD740)==12','sizeof(EdgeEffectPoint150BD740)==16'),
        'bad-root-return':header+signature.replace('void '+FN,'s32 '+FN,1)+'{return 0;}\n',
        'bad-root-flags':header+signature.replace('u8 flags','f64 flags',1)+'{}\n',
        'bad-root-arity':header+'void probe(void){func_150BD740(0,0);}\n',
        'bad-line-count':header+'void func_1514C470(f32,f32,f32,f32,f32,f32,s32,s32,s32,f32,void*,u8);\n',
        'bad-transform-pointer':header+'void func_15143134(f32*,f64*,u8*);\n'}
    command=json.loads((O/'baseline-v2-commands.json').read_bytes())['executed_raw_stages'][0];cc=command[:command.index('-o')];compiles=[]
    for compiler,flags,cwd in (('ido',cc,C),('native',native_command('-O2')+['-c'],R)):
        for name,text in checks.items():
            p=O/('abi-v21-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
            q=subprocess.run(flags+['-o',obj.relative_to(cwd).as_posix(),p.relative_to(cwd).as_posix()],cwd=cwd,capture_output=True,text=True)
            p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)if name=='positive'else(q.returncode!=0),(compiler,name,q.stderr)
            if compiler=='native'and name=='positive':assert not(q.stdout or q.stderr),q.stderr
            compiles.append(dict(compiler=compiler,case=name,exit=q.returncode))
    words=struct.unpack('>133I',(O/'original-target.bin').read_bytes());effects=gpr_decoder()
    first_call=next(i for i,w in enumerate(words)if w>>26==3)
    incoming_A2_reads=[i for i,w in enumerate(words[:first_call])if 6 in effects(w)[0]]
    assert incoming_A2_reads==[12]and words[12]==0xafa60140
    assert words[11]==0xafa5013c and words[30]==0x8ec601d4
    flag_loads=[i for i,w in enumerate(words)if w>>26==36 and w>>21&31==29 and w&65535==312+7]
    assert flag_loads==[66,104],flag_loads
    caller=struct.unpack('>43I',(O/'providers-v16/func_15171BF4.bin').read_bytes());site=inv['actual_direct_callers'][0]['call_index']
    assert site==31 and caller[site+1]==0x24060001
    # All words following this case's call are the shared integer epilogue.
    for w in caller[site+2:]:assert 2 not in effects(w)[0]and w>>26 not in (17,49,53,57,61)
    constructor=struct.unpack('>122I',(O/'providers-v16/func_150BD954.bin').read_bytes())
    frame=65536-(constructor[0]&65535);assert frame==176
    context_loads=[dict(index=i,register=w>>16&31)for i,w in enumerate(constructor)if w>>26==35 and w>>21&31==29 and w&65535==frame+52]
    assert len(context_loads)==1,context_loads
    at=context_loads[0]['index'];reg=context_loads[0]['register']
    stop=next(i for i,w in enumerate(constructor)if i>at and w>>26==3)
    fields=[dict(index=i,offset=w&65535)for i,w in enumerate(constructor)if at<i<stop and w>>26==49 and w>>21&31==reg]
    assert len(fields)==3 and {row['offset']for row in fields}=={0,4,8},fields
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_rejects=12,compiles=compiles,
        existing_original43_word_caller_and_current_typed_declaration_agree=True,actual_root_call_index=site,caller_delay_sets_unused_mode1=True,
        caller_epilogue_does_not_consume_V0_or_F0=True,root_minimum_API='void(u8*,u8,s32)',incoming_A2_only_saved_then_overwritten=True,
        source_unused_third_argument_preserved=True,flags_low_byte_loaded_at_both_line_calls=True,transform_call_lanes=3,line_call_lanes=12,callback_lanes=15,
        callback_table28_index13_constructor122_and_direction_argument13_observed=True,constructor_direction_pointer_loads=context_loads,constructor_direction_field_loads=fields,
        original_constructor_resource_factory_subtree_not_executed_here=True,original_parent_execution_not_claimed_by_this_static_suite=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
