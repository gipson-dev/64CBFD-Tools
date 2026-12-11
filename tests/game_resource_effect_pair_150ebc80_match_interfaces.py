from tools.tests.game_resource_effect_pair_150ebc80_match_objects import *
from tools.tests.test_game_projected_packet_draw import native_command
import os

def main():
    dest=O/'interfaces-v10.json';assert not dest.exists() and json.loads((O/'inventory-v11.json').read_bytes())['passed']
    s=SELECTED.read_text();head=s[:s.index('s32 func_150EB484(f32 *,')]
    a=s.index('typedef struct {\n    u8 flags, reserved1;');z=s.index('/* Snapshot the resource',a);head+='\n'+s[a:z]
    root=definition(s,FN)
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(struct17)==12','sizeof(GeneratedCDE80Record)==52','sizeof(TimedLevelRequest1188E0)==8','((u8)-1)>0','((s16)-1)<0','((s32)-1)<0']
    for typ,fields in (('GeneratedCDE80Record',dict(origin0=0,origin1=2,origin2=4,radius=6,heightOffset=8,parameter10=16,disabled=20,flags=21,field18=24,field1C=28,field20=32,coefficient0=36,scale=40,coefficient1=44,coefficient2=48)),('struct17',dict(unk0=0,unk4=4,unk8=8)),('TimedLevelRequest1188E0',dict(flags=0,reserved1=1,duration=2,level=4,players=5,callback=6,reserved7=7))):
        pins+=['((u32)&((%s*)0)->%s)==%d'%(typ,n,v)for n,v in fields.items()]
    assertions='\nvoid layout_pins(GeneratedCDE80Record*r,struct17*p,TimedLevelRequest1188E0*h){s16*x=&r->origin0;s16*y=&r->heightOffset;f32*z=&p->unk4;s16*d=&h->duration;s8*c=&h->callback;(void)x;(void)y;(void)z;(void)d;(void)c;\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    positive=head+'\n'+root+assertions+'void (*typed_entry(void))(GeneratedCDE80Record*,u8,s32){return func_150EBC80;}\n'
    checks={'positive':positive}
    for name,pin in (('record_size','sizeof(GeneratedCDE80Record)==52'),('position_size','sizeof(struct17)==12'),('header_size','sizeof(TimedLevelRequest1188E0)==8'),('height_field','((u32)&((GeneratedCDE80Record*)0)->heightOffset)==8'),('duration_field','((u32)&((TimedLevelRequest1188E0*)0)->duration)==2'),('callback_field','((u32)&((TimedLevelRequest1188E0*)0)->callback)==6')):
        assert positive.count(pin)==1;checks['bad_'+name]=positive.replace(pin,'('+pin+')==0')
    for name,decl in (('root_return','s32 func_150EBC80(GeneratedCDE80Record*,u8,s32);'),('root_byte_pointer','void func_150EBC80(u8*,u8,s32);'),('root_effect_word','void func_150EBC80(GeneratedCDE80Record*,s32,s32);'),('root_context_int','void func_150EBC80(GeneratedCDE80Record*,u8,int);'),('rng_unsigned','u32 func_150ADA20(void);'),('rng_int','int func_150ADA20(void);'),('float_rng_double','double func_150ADA68(void);'),('duration_word','void func_150E83AC(struct17*,s32,u8,s32);'),('header_typed','u8*func_151D8868(TimedLevelRequest1188E0*,s32,u8,s32);'),('header_return_void','void func_151D8868(u8*,s32,u8,s32);'),('sound_context_byte','void func_15164F0C(u8,u8,s32,u8,u8);'),('burst_double','u8*func_151541B8(struct17*,double,f32,f32,f32,u8,s32);'),('burst_no_context','u8*func_151541B8(struct17*,f32,f32,f32,f32,u8);')):
        checks['bad_'+name]=head+'\n'+root+'\n'+decl+'\n'
    cc=json.loads((O/'candidate-v5-commands.json').read_bytes())['executed_raw_stages'][0];flags=cc[:cc.index('-o')];rows=[]
    for compiler,args,cwd in (('ido',flags,C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=3','-fno-diagnostics-show-caret','-c'],R)):
        for name,text in checks.items():
            p=O/('abi-v10-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(text)
            rel=lambda v:Path(os.path.relpath(v,cwd)).as_posix();q=subprocess.run(args+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(compiler,name,q.stdout+q.stderr)
            if name=='positive':assert not(q.stdout or q.stderr),q.stdout+q.stderr
            rows.append(dict(compiler=compiler,case=name,exit=q.returncode))
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_layout_rejects=2*(len(checks)-1),actual_SDK_body_compiled=True,API='void(GeneratedCDE80Record*,u8,s32)',SDK_long32_not_int=True,complete_52byte_record_layout=True,actual_struct17=True,header_reserved_bytes_unspecified=True,shared_headers_unchanged=True,source_SHA256=sha(SELECTED),compiles=rows,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
