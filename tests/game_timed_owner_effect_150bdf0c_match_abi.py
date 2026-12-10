"""Canonical SDK callback adapter, recovered wire layout and dead GP scratches."""
from tools.tests.game_timed_owner_effect_150bdf0c_match_native import *
from collections import deque

def main():
    dest=O/'abi-v17.json';assert not dest.exists()
    root,services,harness,count=prepare();header=root[:root.index('void '+FN+'(')]
    pins=['sizeof(void*)==4','sizeof(f32)==4','sizeof(s32)==4','sizeof(struct260)==36',
          'sizeof(TimedEffectConfig88)==88','sizeof(TimedEffectPayload88)==88','sizeof(GeneratedEB340Owner)==8',
          '(u32)&((GeneratedEB340Owner*)0)->state==4','(u32)&((TimedEffectConfig88*)0)->owner44==68',
          '(u32)&((TimedEffectPayload88*)0)->rate==16','(u32)&((struct260*)0)->unk11==17']
    base=header+'\nvoid func_150BDF0C(u8*);\n'
    positive=base+'void (*leaf)(u8*)=func_150BDF0C;\nvoid adapter(struct260*r){leaf((u8*)r);}\nvoid (*callback)(struct260*)=adapter;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    cases={'positive':positive,'bad-layout':positive.replace('sizeof(TimedEffectPayload88)==88','sizeof(TimedEffectPayload88)==84'),
           'bad-return':base+'s32 func_150BDF0C(u8*r){return 0;}\n',
           'bad-parameter':base+'void func_150BDF0C(struct260*r){}\n',
           'bad-arity':base+'void probe(u8*r){func_150BDF0C(r,0);}\n'}
    cc=json.loads((O/'baseline-v2-commands.json').read_bytes())['executed_raw_stages'][0];cc=cc[:cc.index('-o')]
    rows=[]
    for compiler,cmd,cwd in(('ido',cc,C),('native',native_command('-O2')+['-c'],R)):
        for label,text in cases.items():
            p=O/('abi-v17-'+compiler+'-'+label+'.c');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
            q=subprocess.run(cmd+['-o',obj.relative_to(cwd).as_posix(),p.relative_to(cwd).as_posix()],cwd=cwd,capture_output=True,text=True)
            (p.with_suffix('.log')).write_text(q.stdout+q.stderr)
            assert(q.returncode==0)if label=='positive'else(q.returncode!=0),(compiler,label,q.stderr)
            if compiler=='native'and label=='positive':assert not(q.stdout or q.stderr),q.stderr
            rows.append(dict(compiler=compiler,case=label,exit=q.returncode))
    # Import only the previously qualified fail-closed decoder; parameterize its
    # live set without weakening opcode or CFG handling.
    old=(B/'tools/tests/game_actor_effect_dispatch_151c9ba0_match_interfaces.py').read_text()
    for name in('gpr_effects','dead_results'):
        node=next(n for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)and n.name==name)
        text=ast.get_source_segment(old,node)
        if name=='dead_results':text=text.replace('frozenset((2,3))','frozenset((2,3,8))')
        exec(compile(text,'<qualified-dead-GP-decoder>','exec'),globals())
    words=struct.unpack('>45I',(O/'func_15149264-original-v12.bin').read_bytes())
    assert words[19]&63==9
    liveness=dead_results(words,19,PARENT)
    result=dict(passed=True,SDK_layout_pins=len(pins),compiles=rows,effective_type_layout_rejects=8,
        canonical_struct260_callback_adapter=True,no_incompatible_function_pointer_call=True,
        parent_post_update_V0_V1_T0_liveness=liveness,shared_headers_unchanged=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
