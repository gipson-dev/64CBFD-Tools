"""SDK32 complete packet layouts, exact prototypes and original caller contracts."""
from tools.tests.game_actor_burst_150aeeb0_match_native import *
import ast
def gpr_decoder():
    text=(B/'tools/tests/game_actor_effect_dispatch_151c9ba0_match_interfaces.py').read_text()
    node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=='gpr_effects');scope={}
    exec(compile(ast.get_source_segment(text,node),'<frozen-GPR-operands>','exec'),scope)
    return scope['gpr_effects']

def main():
    dest=O/'interfaces-v24.json';assert not dest.exists();inv=json.loads((O/'inventory-v7.json').read_bytes())
    assert [v['function']for v in inv['actual_direct_callers']]==['func_1506F17C','func_15171BF4']
    assert not inv['unowned_literal_JALs']and not inv['exact_word_pointer_literals']
    caller=(B/'conker/src/game/generated_19E040.c').read_text();assert 'void func_150AEEB0(u8 *actor, u8 flags);'in caller and 'func_150AEEB0(actor, flags);'in caller
    root,_,_=prepare();opening=root.index('void '+FN+'(u8 *actor');header=root[:opening];signature=root[opening:root.index('{',opening)].strip()
    pins=['sizeof(void*)==4','sizeof(f32)==4','sizeof(s32)==4','sizeof(u8)==1','sizeof(ActorBurstRequest150AEEB0)==28','sizeof(ActorBurstPayload150AEEB0)==32','sizeof(ActorBurstRender150AEEB0)==32']
    for typ,fields in (
        ('ActorBurstRequest150AEEB0',dict(position=0,lifetime=12,field0E=14,active=16,reserved14=20,count=21,reserved16=22)),
        ('ActorBurstPayload150AEEB0',dict(field00=0,velocity=4,field10=16,field14=20,field18=24,kind=25,alpha=26,field1B=27,reserved1C=28)),
        ('ActorBurstRender150AEEB0',dict(field00=0,field04=4,field08=8,field0C=12,field10=16,field14=20,field18=24,field1C=28,field1D=29,reserved1E=30))):
        pins.extend('((u32)&((%s*)0)->%s)==%d'%(typ,name,offset)for name,offset in fields.items())
    positive=header+'void(*volatile root)(u8*,u8)=func_150AEEB0;\nu8*(*volatile submit)(void*,void*,s32,s32,s32,s32,s32,s32,s32,s32,s32,void*,s32,u8,s32)=func_15147DA0;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    checks=dict(positive=positive,
        bad_layout=positive.replace('sizeof(ActorBurstRequest150AEEB0)==28','sizeof(ActorBurstRequest150AEEB0)==24'),
        bad_root_return=header+signature.replace('void '+FN,'s32 '+FN,1)+'{return 0;}\n',
        bad_root_flags=header+signature.replace('u8 flags','f64 flags',1)+'{}\n',
        bad_root_arity=header+'void probe(void){func_150AEEB0(0);}\n',
        bad_sine_return=header+'s32 func_151423D8(u8);\n',
        bad_factory_flags=header+'u8 *func_15147DA0(void*,void*,s32,s32,s32,s32,s32,s32,s32,s32,s32,void*,s32,f64,s32);\n',
        bad_integer_return=header+'f32 func_150ADA20(void);\n')
    command=json.loads((O/'baseline-v2-commands.json').read_bytes())['executed_raw_stages'][0];cc=command[:command.index('-o')];compiles=[]
    for compiler,flags,cwd in(('ido',cc,C),('native',native_command('-O2')+['-c'],R)):
        for name,text in checks.items():
            p=O/('abi-v24-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
            q=subprocess.run(flags+['-o',obj.relative_to(cwd).as_posix(),p.relative_to(cwd).as_posix()],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)if name=='positive'else(q.returncode!=0),(compiler,name,q.stderr)
            if compiler=='native'and name=='positive':assert not(q.stdout or q.stderr),q.stderr
            compiles.append(dict(compiler=compiler,case=name,exit=q.returncode))
    words=struct.unpack('>196I',(O/'original-target.bin').read_bytes());effects=gpr_decoder();first_call=61
    assert not[i for i,w in enumerate(words[:first_call])if 6 in effects(w)[0]or 7 in effects(w)[0]]
    assert words[18]==0xafa50124
    flag_loads=[i for i,w in enumerate(words)if w>>26==36 and w>>21&31==29 and w&65535==295];assert flag_loads==[144]
    callers={}
    for name,site,length in(('func_1506F17C',5,11),('func_15171BF4',20,43)):
        ws=struct.unpack('>'+str(length)+'I',(O/'inventory-v7'/(name+'.bin')).read_bytes());assert ws[site]>>26==3
        start=site+2 if length==11 else 29
        for w in ws[start:]if length==11 else ws[start:31]:assert 2 not in effects(w)[0]and w>>26 not in(17,49,53,57,61)
        callers[name]=dict(words=length,call_index=site,root_return_not_consumed=True)
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_rejects=14,compiles=compiles,root_minimum_API='void(u8*,u8)',incoming_A2_A3_not_used=True,
        flags_byte_home_and_single_loop_load_checked=True,callers=callers,original_callers_captured_static_not_executed_by_this_suite=True,
        legacy_caller_implicit_declaration_requires_local_forward_declaration_qualification=True,
        factory_15_lane_O32_API_and_32_byte_payload_render_copy_contract=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
