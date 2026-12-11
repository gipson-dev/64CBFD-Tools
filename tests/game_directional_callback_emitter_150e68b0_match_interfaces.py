"""Check real SDK types, the seven callback signatures and the caller declaration."""
from tools.tests.game_directional_callback_emitter_150e68b0_match_objects import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os,re

def prefix():
    text=SELECTED.read_text();return text[:text.index('/* Build one directional effect')]

def root():return definition(SELECTED.read_text(),FN)

def main():
    dest=O/'interfaces-v19.json';assert not dest.exists()and json.loads((O/'objects-v17.json').read_bytes())['passed']
    source=SELECTED.read_text();helpers=['func_150E6E34','func_150E6ED8','func_150E6F18','func_150E6FAC','func_150E70CC','func_150E70EC','func_150E71E4']
    declarations='\n'.join(definition(source,n).split('{',1)[0].strip()+';'for n in helpers)
    factory=definition((B/'conker/src/game/done/game_1765E0.c').read_text(),'func_151491F4').split('{',1)[0].strip()+';'
    caller=(O/'candidate-v4-caller.c').read_text();expected='void func_150E68B0(struct127 *, s32, void *, u8);';assert caller.count(expected)==1
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(f32)==4','sizeof(u8)==1','sizeof(s8)==1','sizeof(s16)==2','((s8)-1)<0','((s16)-1)<0','((s32)-1)<0','((u8)-1)==255','sizeof(EffectPoint113D60)==12','sizeof(DirectionalEffectDescriptor113D60)==16','sizeof(DirectionalEffectPayload113D60)==68','sizeof(D_800A1190)==64','sizeof(D_80088A20)==12','sizeof(D_80088A2C)==8','sizeof(D_80088A34)==8']
    for typ,fields in [('DirectionalEffectDescriptor113D60',dict(probability=0,origin=4,target=5,basis=6,size0=8,size1=10,kind=12)),('DirectionalEffectPayload113D60',dict(basis=0,parameters=32,position=44,scale=56,size0=60,size1=62,kind=64,reserved41=65)),('WorldPosition113D60',dict(x=0,y=4,z=8)),('EffectPoint113D60',dict(position=0,coordinates=0))]:
        pins+=['((u32)&((%s*)0)->%s)==%d'%(typ,k,v)for k,v in fields.items()]
    checks='\nvoid pins(DirectionalEffectDescriptor113D60*d,DirectionalEffectPayload113D60*p){s8*a=&d->origin;s8*b=&d->target;s8*c=&d->basis;s16*x=&p->size0;s16*y=&p->size1;u8*k=&p->kind;(void)a;(void)b;(void)c;(void)x;(void)y;(void)k;\n'+''.join('switch(0){case 0:case (('+pin+')?1:0):break;}\n'for pin in pins)+'}\n'
    install='''
void(*typed_root(void))(struct127*,s32,void*,u8){return func_150E68B0;}
void typed_tables(void){
 D_80088A20[0]=func_150E6E34;D_80088A20[1]=func_150E6ED8;D_80088A20[2]=func_150E6F18;
 D_80088A2C[0]=func_150E6FAC;D_80088A2C[1]=func_150E70CC;
 D_80088A34[0]=func_150E70EC;D_80088A34[1]=func_150E71E4;
}
'''
    common=prefix()+'\n'+root()+'\n'+declarations+'\n'+factory+'\n'+expected+'\n'
    positive=common+checks+install
    cases={'positive':positive}
    for name,pin in [('payload','sizeof(DirectionalEffectPayload113D60)==68'),('descriptor','sizeof(DirectionalEffectDescriptor113D60)==16'),('point','sizeof(EffectPoint113D60)==12'),('size0','((u32)&((DirectionalEffectPayload113D60*)0)->size0)==60'),('kind','((u32)&((DirectionalEffectDescriptor113D60*)0)->kind)==12')]:
        assert positive.count(pin)==1;cases['bad_'+name]=positive.replace(pin,'('+pin+')==0')
    bad={
      'root_return':'s32 func_150E68B0(struct127*,s32,void*,u8);',
      'root_signed_index':'void func_150E68B0(struct127*,s32,void*,s8);',
      'root_word_index':'void func_150E68B0(struct127*,s32,void*,s32);',
      'root_int_selector':'void func_150E68B0(struct127*,int,void*,u8);',
      'factory_return':'void*func_151491F4(s16,s8,s8,u8,u8,s32,u8,s32);',
      'factory_word_count':'struct260*func_151491F4(s32,s8,s8,u8,u8,s32,u8,s32);',
      'factory_int_size':'struct260*func_151491F4(s16,s8,s8,u8,u8,int,u8,s32);',
      'target_table_actor':'extern void(*D_80088A2C[2])(f32*,struct127*);',
      'origin_extra_arg':'extern void(*D_80088A20[3])(f32*,u8*);',
      'origin_stale_byte_view':'void func_150E6ED8(u8*);',
      'basis_pointer_slots':'extern void(*D_80088A34[2])(f32*,f32*,f32*,f32*);',
      'basis_int_slots':'extern void(*D_80088A34[2])(int,int,f32*,f32*);',
      'rng_return_double':'double func_150ADA68(void);',
      'threshold_scalar':'extern f32 D_800A1190;',
      'flag_word':'extern u32 D_800C35E8;',
    }
    for name,declaration in bad.items():cases['bad_'+name]=common+declaration+'\n'
    recipe=json.loads((O/'candidate-v16-commands.json').read_bytes())['executed_raw_stages'];cc=next(r for r in recipe if r[0].endswith('/cc'));ido=cc[:cc.index('-o')];results=[]
    for compiler,flags,cwd in [('ido',ido,C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=3','-fno-diagnostics-show-caret','-c'],R)]:
        for name,code in cases.items():
            p=O/('abi-v19-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(code)
            rel=lambda q:Path(os.path.relpath(q,cwd)).as_posix()
            q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(compiler,name,(q.stdout+q.stderr)[-3500:])
            if name=='positive':assert not(q.stdout or q.stderr),(compiler,q.stdout+q.stderr)
            results.append(dict(compiler=compiler,case=name,exit=q.returncode))
    result=dict(passed=True,SDK_pins=len(pins),effective_ABI_rejects=2*(len(cases)-1),all_seven_actual_C_callback_signatures_installed_without_casts=True,origin_forwarder_parameter_refined_to_f32_point=True,actual_factory_struct260_return_type=True,caller_root_return_and_unused_pointer_declaration_consistent=True,SDK_long32_not_int=True,basis_first_two_unused_s32_slots_receive_explicit_O32_pointer_words=True,no_shared_header_edits=True,source_SHA256=sha(SELECTED),compiles=results,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)

if __name__=='__main__':main()
