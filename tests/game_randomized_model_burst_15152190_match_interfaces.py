"""Check real SDK32 layout and the eight-lane root/four service interfaces."""
from tools.tests.game_randomized_model_burst_15152190_match_native import *

def main():
    dest=O/'interfaces-v15.json';assert not dest.exists()
    h=header();root=body((O/'candidate-v10.c').read_text(),FN);sig=root[:root.index('{')].strip()
    fields={
      'BurstConfiguration15152190':dict(count=0,countRange=4,position=8,angle=20,angleRange=22,pitch=24,pitchRange=26,speed=28,speedRange=32,vertical=36,verticalRange=40,lifetime=44,lifetimeRange=46,scale=48,scaleRange=52,spread=56),
      'BurstModelDescriptor15152190':dict(field00=0,field04=4,field08=8,field0C=12,rotation=16,scale=28,position=40,velocity=52,field40=64,field4C=76,flags=80,duration=84,resource=86,field58=88,retained59=89,spatialLeaf=92,field60=96,field61=97,field62=98,field63=99,field64=100,field65=101,field66=102,field67=103,field68=104,retained69=105,field6A=106,retained6B=107,field6C=108,field70=112,retained71=113,field72=114,field74=116,retained76=118,retained78=120)}
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(f32)==4','sizeof(s16)==2','sizeof(u8)==1','sizeof(BurstConfiguration15152190)==60','sizeof(BurstModelDescriptor15152190)==124']
    pins+=['((u32)&(('+typ+'*)0)->'+name+')=='+str(off)for typ,fs in fields.items()for name,off in fs.items()]
    positive=h+'void(*volatile root)(BurstConfiguration15152190*,s32*,f32*,s32,f32,u8,u8,s32)=func_15152190;\nvoid(*volatile heading)(s16,s16,f32,f32*)=func_15143794;\nvoid*(*volatile factory)(void*,s32,s32,s32,u8,s32)=func_15132A4C;\ns32(*volatile integerRng)(void)=func_150ADA20;\nf32(*volatile floatRng)(void)=func_150ADA68;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    checks=dict(positive=positive,
      bad_input_extent=positive.replace('15152190)==60','15152190)==56'),
      bad_descriptor_extent=positive.replace('15152190)==124','15152190)==120'),
      bad_retained_tail=positive.replace(')->retained78)==120',')->retained78)==116'),
      bad_resource_offset=positive.replace(')->resource)==86',')->resource)==84'),
      bad_return=h+sig.replace('void '+FN,'s32 '+FN,1)+'{return 0;}\n',
      bad_resource_width=h+sig.replace('s32 *resources','s16 *resources')+'{}\n',
      bad_radius_width=h+sig.replace('f32 radius','f64 radius')+'{}\n',
      bad_priority_width=h+sig.replace('u8 priority','f64 priority')+'{}\n',
      bad_context_width=h+sig.replace('s32 context','f32 context')+'{}\n',
      bad_arity=h+'void probe(void){func_15152190(0,0,0,0,0,0,0);}\n',
      bad_heading=h+'void func_15143794(s16,s16,f64,f32*);\n',
      bad_model_priority=h+'void*func_15132A4C(void*,s32,s32,s32,f64,s32);\n',
      bad_rng_return=h+'f32 func_150ADA20(void);\n')
    assert all(v!=positive for k,v in checks.items()if k!='positive')
    cmd=json.loads((O/'baseline-v2-commands.json').read_bytes())['executed_raw_stages'][1];cc=cmd[:cmd.index('-o')];rows=[]
    for compiler,flags,cwd in(('ido',cc,C),('native',native_command('-O2')+['-fmax-errors=3','-fno-diagnostics-show-caret','-c'],R)):
      for name,text in checks.items():
        p=O/('abi-v15-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(text)
        q=subprocess.run(flags+['-o',obj.relative_to(cwd).as_posix(),p.relative_to(cwd).as_posix()],cwd=cwd,capture_output=True,text=True)
        p.with_suffix('.log').write_text(q.stdout+q.stderr);assert(q.returncode==0)==(name=='positive'),(compiler,name,q.stdout+q.stderr)
        if name=='positive'and compiler=='native':assert not(q.stdout or q.stderr)
        rows.append(dict(compiler=compiler,case=name,exit=q.returncode))
    inv=json.loads((O/'inventory-v3.json').read_bytes())
    assert not inv['unowned_literal_JALs']and not inv['exact_word_pointer_literals']
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_rejects=(len(checks)-1)*2,compiles=rows,
      root_API='void(configuration60*,s32*,f32*,s32,f32,u8,u8,s32)',complete_124_byte_descriptor_includes_factory_copy_tail=True,
      four_service_signatures_checked=True,actual_caller_sites=len(inv['actual_direct_callers']),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
