"""SDK layouts, correct memcpy declaration and complete original caller contract."""
from tools.tests.game_directed_model_150b0094_match_native import *
import ast
def gpr_decoder():
    s=(B/'tools/tests/game_actor_effect_dispatch_151c9ba0_match_interfaces.py').read_text();node=next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)and n.name=='gpr_effects');scope={}
    exec(compile(ast.get_source_segment(s,node),'<frozen-GPR-operands>','exec'),scope);return scope['gpr_effects']
def main():
    dest=O/'interfaces-v16.json';assert not dest.exists();inv=json.loads((O/'inventory-v3.json').read_bytes())
    assert len(inv['actual_direct_callers'])==1 and inv['actual_direct_callers'][0]['function']=='func_150265CC'and inv['actual_direct_callers'][0]['call_index']==517
    assert not inv['unowned_literal_JALs']and not inv['exact_word_pointer_literals']
    root,_,_=prepare();at=root.index('void '+FN+'(const struct17 *start');header=root[:at];signature=root[at:root.index('{',at)].strip()
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(f32)==4','sizeof(u8)==1','sizeof(size_t)==4','sizeof(struct17)==12','sizeof(DirectedModelDescriptor150B0094)==124','sizeof(DirectedModelPayload150B0094)==8']
    fields=dict(field00=0,field04=4,field08=8,field0C=12,rotation=16,scale=28,position=40,velocity=52,angularVelocity=64,field4C=76,flags=80,duration=84,resource=86,field58=88,retained59=89,spatialLeaf=92,field60=96,field61=97,field62=98,field63=99,field64=100,field65=101,field66=102,field67=103,field68=104,retained69=105,field6A=106,retained6B=107,field6C=108,field70=112,retained71=113,field72=114,field74=116,retained76=118,field78=120)
    pins.extend('((u32)&((DirectedModelDescriptor150B0094*)0)->%s)==%d'%(n,v)for n,v in fields.items())
    pins.extend('((u32)&((struct17*)0)->%s)==%d'%(n,v)for n,v in(('unk0',0),('unk4',4),('unk8',8)))
    pins.extend(('((u32)&((DirectedModelPayload150B0094*)0)->owner)==0','((u32)&((DirectedModelPayload150B0094*)0)->zero)==4'))
    positive=header+'void(*volatile root)(const struct17*,const struct17*,u8,s32)=func_150B0094;\ns32(*volatile normalize)(struct17*,struct17*,f32*,f32*)=func_15145128;\nvoid*(*volatile copy)(void*,const void*,size_t)=memcpy;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    checks=dict(positive=positive,bad_descriptor=positive.replace('sizeof(DirectedModelDescriptor150B0094)==124','sizeof(DirectedModelDescriptor150B0094)==120'),
        bad_payload=positive.replace('sizeof(DirectedModelPayload150B0094)==8','sizeof(DirectedModelPayload150B0094)==4'),
        bad_root_return=header+signature.replace('void '+FN,'s32 '+FN,1)+'{return 0;}\n',
        bad_root_flags=header+signature.replace('u8 priority','f64 priority',1)+'{}\n',
        bad_root_arity=header+'void probe(void){func_150B0094(0,0,0);}\n',
        bad_norm_output=header+'s32 func_15145128(struct17*,struct17*,f64*,f32*);\n',
        bad_orientation_return=header+'s32 func_15145974(struct17*,f32*,f32*);\n',
        bad_model_flags=header+'void*func_1513264C(u8*,s32,s32,void*,s32,f64,s32);\n',
        bad_callback_return=header+'s32 func_151B7328(const void*,u8,s32,u8,s32);\n',
        bad_copy_return=header+'s32 memcpy(void*,const void*,size_t);\n')
    command=json.loads((O/'baseline-v2-commands.json').read_bytes())['executed_raw_stages'][1];cc=command[:command.index('-o')];compiles=[]
    for compiler,flags,cwd in(('ido',cc,C),('native',native_command('-O2')+['-c'],R)):
        for name,text in checks.items():
            p=O/('abi-v16-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
            q=subprocess.run(flags+['-o',obj.relative_to(cwd).as_posix(),p.relative_to(cwd).as_posix()],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)if name=='positive'else(q.returncode!=0),(compiler,name,q.stderr)
            if name=='positive'and compiler=='native':assert not(q.stdout or q.stderr),q.stderr
            compiles.append(dict(compiler=compiler,case=name,exit=q.returncode))
    ws=struct.unpack('>139I',(O/'original-target.bin').read_bytes());assert [ws[i]for i in(1,4,5,6)]==[0xafa400d0,0xafa500d4,0xafa600d8,0xafa700dc]
    flags=[i for i,w in enumerate(ws)if w>>26==36 and w>>21&31==29 and w&65535==219];assert flags==[81,129],flags
    caller=struct.unpack('>3451I',(O/'inventory-v3/func_150265CC.bin').read_bytes());assert caller[517]>>26==3 and caller[518]==0xe7a406b8
    assert caller[519]==0x10000b6e and caller[520]==0x24020001
    entry=0x150265cc;target=entry+4*519+4+4*(caller[519]&65535);assert target==0x15029ba4
    effects=gpr_decoder();assert all(2 not in effects(w)[0]and w>>26 not in(17,49,53,57,61)for w in caller[519:521])
    expected={0x15026d64:0x27a406bc,0x15026d68:0x27a506b0,0x15026d70:0x93a60773,0x15026d74:0x24070001}
    for pc,w in expected.items():assert caller[(pc-entry)//4]==w
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_rejects=(len(checks)-1)*2,compiles=compiles,root_minimum_API='void(const struct17*,const struct17*,u8,s32)',
        all4_incoming_homes_and_both_low_byte_flag_reloads_checked=True,correct_SDK_memcpy_size_t_pointer_return_declaration=True,
        original3451_word_caller_single_site517_and_six_float_stack_inputs_qualified=True,caller_root_return_ignored_and_parent_status_forced1=True,
        caller_context1_and_byte_flag_at_SP773_observed=True,full_caller_and_unmatched256_word_model_factory_remain_unqualified_uncredited=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
