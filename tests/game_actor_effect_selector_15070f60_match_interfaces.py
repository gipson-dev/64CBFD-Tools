"""Actual SDK/root/wrapper/C-provider type and layout checks, without shared edits."""
from tools.tests.game_actor_effect_selector_15070f60_match_inventory import *
from tools.tests.test_game_projected_packet_draw import native_command
import os,re


def prefix():
    s=SELECTED.read_text();head=s[:s.index('void func_150B3AB0')]
    m=re.search(r'^void func_15143134\([^;]+;',s,re.M);assert m;return head+'\n'+m[0]+'\n'


def main():
    dest=O/'interfaces-v19.json';assert not dest.exists()and json.loads((O/'inventory-v18.json').read_bytes())['passed']
    source=SELECTED.read_text();root=definition(source,FN);wrappers='\n'.join(definition(source,n)for n in('func_15071230','func_15071254'));head=prefix()
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(u8)==1','sizeof(struct17)==12','sizeof(ActorEffectPoint15070D24)==12','sizeof(((ActorEffectPoint15070D24*)0)->coordinates)==12','sizeof(Header)==6','sizeof(Header2)==12','sizeof(D_80099BA0)==12','sizeof(D_80099BAC)==12','((s8)-1)<0','((s16)-1)<0','((s32)-1)<0','((u8)-1)==255']
    for typ,fields in(('struct17',dict(unk0=0,unk4=4,unk8=8)),('ActorEffectPoint15070D24',dict(point=0,coordinates=0)),('Header',dict(unk0=0,unk1=1,unk2=2,unk4=4,pad5=5)),('Header2',dict(unk0=0,unk4=4,unk8=8)),('struct127',dict(unk74=116,unk1D4=468))):pins+=['((u32)&((%s*)0)->%s)==%d'%(typ,n,v)for n,v in fields.items()]
    assertions='\nvoid layout_pins(Header*h,Header2*p,struct127*a,ActorEffectPoint15070D24*v){s8*k=&h->unk0;s8*c=&h->unk1;s16*d=&h->unk2;s32*x=&p->unk0;u8*f=&a->unk74;struct255**m=&a->unk1D4;f32*out=v->coordinates;(void)k;(void)c;(void)d;(void)x;(void)f;(void)m;(void)out;\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    transform=definition((B/'conker/src/game_16EE20.c').read_text(),'func_15143134').split('{',1)[0].strip()+';\n';factory=definition((B/'conker/src/game_18D770.c').read_text(),'func_151602C0').split('{',1)[0].strip()+';\n'
    common=head+'\n'+root+'\n'+wrappers+'\n'+transform+factory
    positive=common+assertions+'\nvoid(*typed_root(void))(volatile u8){return func_15070F60;}\nvoid install_typed_wrappers(void){D_80086150[77]=func_15071230;D_80086150[78]=func_15071254;}\n'
    checks={'positive':positive}
    for name,pin in(('point_union','sizeof(ActorEffectPoint15070D24)==12'),('Header','sizeof(Header)==6'),('Header2','sizeof(Header2)==12'),('first_vector','sizeof(D_80099BA0)==12'),('second_vector','sizeof(D_80099BAC)==12'),('matrix_field','((u32)&((struct127*)0)->unk1D4)==468'),('flags_field','((u32)&((struct127*)0)->unk74)==116'),('Header_timer','((u32)&((Header*)0)->unk2)==2')):
        assert positive.count(pin)==1;checks['bad_'+name]=positive.replace(pin,'('+pin+')==0')
    declarations={
        'root_return_s32':'s32 func_15070F60(volatile u8);',
        'root_signed_byte':'void func_15070F60(volatile s8);',
        'root_signed_word':'void func_15070F60(volatile s32);',
        'root_unsigned_word':'void func_15070F60(volatile u32);',
        'root_halfword':'void func_15070F60(volatile u16);',
        'root_no_argument':'void func_15070F60(void);',
        'wrapper_byte_arg':'void func_15071230(u8);',
        'wrapper_return_s32':'s32 func_15071254(s32);',
        'table_byte_arg':'extern void(*D_80086150[171])(u8);',
        'transform_stale':'void func_15143134(f32*,struct17*,s32);',
        'transform_struct_output':'void func_15143134(f32*,struct17*,u8*);',
        'transform_integer_matrix':'void func_15143134(f32*,f32*,s32);',
        'factory_wrong_return':'void func_151602C0(Header*,Header2*,s32,s32,s32,s32,u8,u8,s32,u8,s32);',
        'factory_short_header':'struct225*func_151602C0(u8*,Header2*,s32,s32,s32,s32,u8,u8,s32,u8,s32);',
        'factory_float_position':'struct225*func_151602C0(Header*,f32*,s32,s32,s32,s32,u8,u8,s32,u8,s32);',
        'integer_rng_int':'int func_150ADA20(void);',
        'integer_rng_unsigned':'u32 func_150ADA20(void);',
        'float_rng_double':'double func_150ADA68(void);',
        'first_vector_scalar':'extern f32 D_80099BA0;',
        'second_vector_scalar':'extern f32 D_80099BAC;',
        'point_effect_wrong_float':'void func_151D5404(struct17*,double,f32,f32,s32,s32,s32,s32);',
        'point_effect_int_not_long':'void func_151D5334(struct17*,f32,f32,f32,int,s32,s32);',
        'burst_wrong_count_word':'void*func_15102B38(struct127*,u8,struct17*,struct17*,f32*,s32,u8,f32,struct17*,u8,s32,s16,u8,s32);',
    }
    for name,declaration in declarations.items():checks['bad_'+name]=common+declaration+'\n'
    recipe=json.loads((O/'candidate-v6-commands.json').read_bytes())['executed_raw_stages'];cc=next(row for row in recipe if row[0].endswith('/cc'));flags=cc[:cc.index('-o')];rows=[]
    for compiler,args,cwd in(('ido',flags,C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=3','-fno-diagnostics-show-caret','-c'],R)):
        profile_checks=dict(checks,qualifier_rule=common+'void func_15070F60(u8);\n')
        for name,text in profile_checks.items():
            p=O/('abi-v19-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(text);relative=lambda v:Path(os.path.relpath(v,cwd)).as_posix();q=subprocess.run(args+['-o',relative(obj),relative(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            want=name=='positive'or(name=='qualifier_rule'and compiler=='native');assert(q.returncode==0)==want,(compiler,name,(q.stdout+q.stderr)[-3000:])
            if want and compiler=='native':assert not(q.stdout or q.stderr),q.stdout+q.stderr
            rows.append(dict(compiler=compiler,case=name,exit=q.returncode))
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_layout_rejects=2*(len(checks)-1),additional_legacy_IDO_forward_qualifier_rejects=1,native_standard_parameter_top_level_qualifier_compatibility_positive=True,actual_SDK_root_and_both_typed_table_wrappers_compiled=True,actual_C_transform_and_factory_definition_signatures_compatible=True,existing_SDK_word_views_for_fixed_domain_assembly_point_consumers=True,SDK_long32_not_int=True,actual_Header6_Header2_12_and_point_array_union=True,Header_pad5_unspecified=True,source_SHA256=sha(SELECTED),compiles=rows,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)


if __name__=='__main__':main()
