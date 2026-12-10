"""Pin the actual registry, float payload and shared canonical submit ABI."""
from tools.tests.game_color_phase_callback_151621b8_match_native import *
import os
def main():
    dest=O/'interfaces-v24.json';assert not dest.exists();mirror=ARTIFACTS/'compiler-context-v26';ccroot=mirror/'conker'
    assert (ccroot/'include/functions.h').read_bytes()==(ARTIFACTS/'functions-v4.h').read_bytes()
    h='#include <ultra64.h>\n#include "functions.h"\n#include "variables.h"\nvoid func_151621B8(struct260*);void func_15149264(struct260*);f32 sinf(f32);\n'
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(f32)==4','sizeof(u8)==1','((u8)-1)>0','sizeof(s16)==2','((s8)-1)<0','sizeof(struct235)==32','sizeof(struct260)==36','sizeof(struct236)==72','((u32)&((struct236*)0)->unk28)==40']
    pins+=['((u32)&((struct260*)0)->'+name+')=='+str(offset)for name,offset in(('unkD',13),('unkE',14),('unk10',16),('unk11',17))]
    pins+=['((u32)&((struct235*)0)->'+name+')=='+str(i*4)for i,name in enumerate(('unk0','unk4','unk8','unkC','unk10','unk14','unk18','unk1C'))]
    positive=h+'void(*volatile callback)(struct260*)=func_151621B8;void(**volatile table)(struct260*)=D_8008A4E8;void(*volatile submit)(s32,s32,s32,u8)=func_1515D4D4;f32(*volatile sine)(f32)=sinf;f32(*volatile wrap)(f32)=func_15144B68;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    checks=dict(positive=positive,bad_payload_extent=positive.replace('sizeof(struct235)==32','sizeof(struct235)==28'),bad_generic_header_extent=positive.replace('sizeof(struct260)==36','sizeof(struct260)==40'),bad_payload_offset=positive.replace(')->unk28)==40',')->unk28)==36'),bad_flags_offset=positive.replace(')->unkD)==13',')->unkD)==14'),bad_root_return=h+'s32 func_151621B8(struct260*);\n',bad_root_word_arg=h+'void func_151621B8(s32);\n',bad_root_other_record=h+'void func_151621B8(struct236*);\n',bad_root_arity=h+'void func_151621B8(struct260*,s32);\n',bad_submit_channels=h+'void func_1515D4D4(u8,u8,u8,u8);\n',bad_submit_priority=h+'void func_1515D4D4(s32,s32,s32,s32);\n',bad_sine_double_arg=h+'f32 sinf(f64);\n',bad_wrap_return=h+'s32 func_15144B68(f32);\n')
    cc=next(row for row in json.loads((ARTIFACTS/'candidate-v17-commands.json').read_bytes())['executed_raw_stages']if row[0].endswith('/cc'));flags=cc[:cc.index('-o')];rows=[]
    for compiler,args,cwd in(('ido',flags,ccroot),('native',native_command('-O2')+['-fno-builtin-sinf','-fmax-errors=3','-fno-diagnostics-show-caret','-c'],mirror)):
        for name,text in checks.items():
            assert name=='positive'or text!=positive
            p=O/('abi-v24-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(text)
            q=subprocess.run(args+['-o',Path(os.path.relpath(obj,cwd)).as_posix(),Path(os.path.relpath(p,cwd)).as_posix()],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(compiler,name,q.stdout+q.stderr)
            if name=='positive'and compiler=='native':assert not(q.stdout or q.stderr)
            rows.append(dict(compiler=compiler,case=name,exit=q.returncode))
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_rejects=2*(len(checks)-1),compiles=rows,actual_void_struct260_registry_and_callback_compatible=True,canonical_shared_submit_s32_s32_s32_u8_API_verified_by_both_compilers=True,actual_Make_mirror_headers_used=True,generic_struct260_size36_not_used_as_payload_offset40=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
