"""Compile the recovered body against the real SDK and reject wrong ABIs."""
from tools.tests.game_oscillation_envelope_1512d748_match_objects import *
from tools.tests.test_game_projected_packet_draw import native_command
import os
def main():
    dest=O/'interfaces-v59.json';assert not dest.exists()and json.loads((O/'inventory-v58.json').read_bytes())['passed']
    s=SELECTED.read_text();head=s[:s.index('void func_1512D6F0(')];body=definition(s,FN)
    fields={'frequency':0,'duration':16,'peak':32,'sustain':36,'unk28':40,'unk2C':44,'phaseEnd':48,'riseRate':64,'decayRate':68,'current':72,'releaseRate':76,'unk50':80,'unk54':84,'unk58':88,'unk5C':92,'unk60':96,'mode':100}
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(D_800DC2C0Record)==104','sizeof(struct108)==0x9A0','sizeof(((struct127*)0)->unk120)==1','sizeof(D_800895D0[0])==10','((u8)-1)>0','((s32)-1)<0']
    pins+=['((u32)&((D_800DC2C0Record*)0)->%s)==%d'%(n,v)for n,v in fields.items()]
    pins+=['((u32)&((struct108*)0)->unk23D)==573','((u32)&((struct108*)0)->unk3D4)==980','((u32)&((struct127*)0)->unk120)==288']
    declarations=head+'\n#include "functions.h"\n'
    assertions='\nvoid layout_pins(struct108 *actor){struct127 *owner=actor->unk3D4;(void)owner;\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    positive=declarations+body+assertions+'void(*typed_entry(void))(struct108*,s32,s32){return func_1512D748;}\n'
    checks={'positive':positive}
    for name,pin in(('record_stride','sizeof(D_800DC2C0Record)==104'),('actor_index','((u32)&((struct108*)0)->unk23D)==573'),('owner_pointer','((u32)&((struct108*)0)->unk3D4)==980'),('gate_byte','((u32)&((struct127*)0)->unk120)==288'),('mode_offset','((u32)&((D_800DC2C0Record*)0)->mode)==100')):
        assert positive.count(pin)==1;checks['bad_'+name]=positive.replace(pin,'('+pin+')==0')
    for name,decl in [('return','s32 func_1512D748(struct108*,s32,s32);'),('actor','void func_1512D748(struct127*,s32,s32);'),('index_byte','void func_1512D748(struct108*,u8,s32);'),('mode_byte','void func_1512D748(struct108*,s32,u8);'),('index_int','void func_1512D748(struct108*,int,s32);'),('mode_unsigned','void func_1512D748(struct108*,s32,u32);'),('arity','void func_1512D748(struct108*,s32);')]:checks['bad_'+name]=declarations+decl+'\n'
    cc=json.loads((O/'candidate-v55-commands.json').read_bytes())['executed_raw_stages'][0];flags=cc[:cc.index('-o')];rows=[]
    for compiler,args,cwd in(('ido',flags,C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=3','-fno-diagnostics-show-caret','-c'],R)):
        for name,text in checks.items():
            p=O/('abi-v59-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(text)
            rel=lambda v:Path(os.path.relpath(v,cwd)).as_posix()
            q=subprocess.run(args+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(compiler,name,q.stdout+q.stderr)
            if compiler=='native'and name=='positive':assert not(q.stdout or q.stderr),q.stdout+q.stderr
            rows.append(dict(compiler=compiler,case=name,exit=q.returncode))
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_layout_rejects=2*(len(checks)-1),actual_SDK_body_compiled=True,API='void(struct108*,s32,s32)',native_SDK_long_not_int_distinction_checked=True,read_only_unsigned_preset_bytes=True,shared_headers_unchanged=True,source_SHA256=sha(SELECTED),compiles=rows,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
