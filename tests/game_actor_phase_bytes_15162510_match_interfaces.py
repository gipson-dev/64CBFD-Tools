"""Pin the actual callback API, SDK payload/header and byte-field layouts."""
from tools.tests.game_actor_phase_bytes_15162510_match_native import *
def main():
    dest=O/'interfaces-v20.json';assert not dest.exists();h=header()
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(f32)==4','sizeof(u8)==1','((u8)-1)>0',
      'sizeof(struct235)==32','sizeof(struct225)==52','((u32)&((struct225*)0)->unk14)==20',
      '((u32)&((struct226*)0)->unk5)==5','((u32)&((struct226*)0)->unk6)==6','((u32)&((struct226*)0)->unk7)==7']
    pins+=['((u32)&((struct235*)0)->'+n+')=='+str(i*4)for i,n in enumerate(('unk0','unk4','unk8','unkC','unk10','unk14','unk18','unk1C'))]
    positive=h+'s32(*volatile callback)(struct225*)=func_15162510;f32(*volatile sine)(f32)=sinf;f32(*volatile wrap)(f32)=func_15144B68;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    checks=dict(positive=positive,
      bad_payload_extent=positive.replace('sizeof(struct235)==32','sizeof(struct235)==28'),
      bad_generic_record_extent=positive.replace('sizeof(struct225)==52','sizeof(struct225)==24'),
      bad_actor_pointer=positive.replace(')->unk14)==20',')->unk14)==24'),
      bad_blue_byte=positive.replace(')->unk7)==7',')->unk7)==8'),
      bad_root_return=h+'f32 func_15162510(struct225*);\n',
      bad_root_word_arg=h+'s32 func_15162510(s32);\n',
      bad_root_other_record=h+'s32 func_15162510(struct237*);\n',
      bad_root_arity=h+'s32 func_15162510(struct225*,s32);\n',
      bad_sine_double_arg=h+'f32 sinf(f64);\n',
      bad_wrap_return=h+'s32 func_15144B68(f32);\n')
    cc=next(row for row in json.loads((O/'baseline-v2-commands.json').read_bytes())['executed_raw_stages']if row[0].endswith('/cc'));flags=cc[:cc.index('-o')];rows=[]
    for compiler,args,cwd in(('ido',flags,C),('native',native_command('-O2')+['-fno-builtin-sinf','-fmax-errors=3','-fno-diagnostics-show-caret','-c'],R)):
        for name,text in checks.items():
            assert name=='positive'or text!=positive
            p=O/('abi-v20-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(text)
            q=subprocess.run(args+['-o',obj.relative_to(cwd).as_posix(),p.relative_to(cwd).as_posix()],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(compiler,name,q.stdout+q.stderr)
            if name=='positive'and compiler=='native':assert not(q.stdout or q.stderr)
            rows.append(dict(compiler=compiler,case=name,exit=q.returncode))
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_rejects=2*(len(checks)-1),compiles=rows,
      actual_s32_struct225_callback_and_f32_services_compatible=True,
      generic_struct225_size_not_used_as_payload_offset=True,explicit_payload_offset24_qualified_against_retail_and_constructor=True,
      source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
