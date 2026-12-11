"""Check actual SDK layouts, C-provider signatures and typed callback dispatchers."""
from tools.tests.game_callback_effect_pair_15070d24_match_inventory import *
from tools.tests.test_game_projected_packet_draw import native_command
import os,re

def prefix():
    s=SELECTED.read_text();head=s[:s.index('void func_150B3AB0')]
    for pattern in(r'^void func_15143134\([^;]+;',r'^extern f32 D_80099BBC[^;]+;'):
        m=re.search(pattern,s,re.M);assert m;head+='\n'+m[0]+'\n'
    return head

def main():
    dest=O/'interfaces-v18.json';assert not dest.exists()and json.loads((O/'inventory-v17.json').read_bytes())['passed']
    s=SELECTED.read_text();head=prefix();root=definition(s,FN);dispatch=definition(s,'func_15071D38');bridge=definition((B/'conker/src/game_A28B0.c').read_text(),'func_1507B884')
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(struct17)==12','sizeof(ActorEffectPoint15070D24)==12','sizeof(ActorEffectScratch15070D24)==12','sizeof(Header)==6','sizeof(Header2)==12','sizeof(D_800A5480)==12','sizeof(D_80099BBC)==12','sizeof(((ActorEffectPoint15070D24*)0)->coordinates)==12','sizeof(((ActorEffectScratch15070D24*)0)->randoms)==8','((s8)-1)<0','((s16)-1)<0','((s32)-1)<0']
    for typ,fields in(('struct17',dict(unk0=0,unk4=4,unk8=8)),('ActorEffectPoint15070D24',dict(point=0,coordinates=0)),('ActorEffectScratch15070D24',dict(position=0,randoms=0)),('Header',dict(unk0=0,unk1=1,unk2=2,unk4=4,pad5=5)),('Header2',dict(unk0=0,unk4=4,unk8=8)),('struct127',dict(unk74=116,unk1D4=468))):
        pins+=['((u32)&((%s*)0)->%s)==%d'%(typ,n,v)for n,v in fields.items()]
    assertions='\nvoid layout_pins(Header*h,Header2*p,struct127*a,ActorEffectPoint15070D24*v){s8*k=&h->unk0;s8*c=&h->unk1;s16*d=&h->unk2;s32*x=&p->unk0;u8*f=&a->unk74;struct255**m=&a->unk1D4;f32*out=v->coordinates;(void)k;(void)c;(void)d;(void)x;(void)f;(void)m;(void)out;\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    transform=definition((B/'conker/src/game_16EE20.c').read_text(),'func_15143134').split('{',1)[0].strip()+';\n';factory=definition((B/'conker/src/game_18D770.c').read_text(),'func_151602C0').split('{',1)[0].strip()+';\n'
    common=head+'\n'+root+'\n'+dispatch+'\n'+bridge+'\n'+transform+factory
    positive=common+assertions+'extern void(*D_80086150[171])(s32);\nvoid install_typed_callback(void){D_80086150[76]=func_15070D24;}\nvoid(*typed_entry(void))(s32){return func_15070D24;}\n'
    checks={'positive':positive}
    for name,pin in(('point_union','sizeof(ActorEffectPoint15070D24)==12'),('scratch_union','sizeof(ActorEffectScratch15070D24)==12'),('Header_size','sizeof(Header)==6'),('Header2_size','sizeof(Header2)==12'),('global_zero_vector','sizeof(D_800A5480)==12'),('global_actor_vector','sizeof(D_80099BBC)==12'),('matrix_field','((u32)&((struct127*)0)->unk1D4)==468'),('flags_field','((u32)&((struct127*)0)->unk74)==116'),('header_timer','((u32)&((Header*)0)->unk2)==2')):
        assert positive.count(pin)==1;checks['bad_'+name]=positive.replace(pin,'('+pin+')==0')
    for name,decl in(('return_s32','s32 func_15070D24(s32);'),('arg_int','void func_15070D24(int);'),('arg_u32','void func_15070D24(u32);'),('no_argument','void func_15070D24(void);'),('table_void','extern void(*D_80086150[171])(void);'),('transform_old_stale','void func_15143134(f32*,struct17*,s32);'),('transform_output_struct','void func_15143134(f32*,struct17*,u8*);'),('transform_matrix_integer','void func_15143134(f32*,f32*,s32);'),('factory_return_void','void func_151602C0(Header*,Header2*,s32,s32,s32,s32,u8,u8,s32,u8,s32);'),('factory_header_byte_array','struct225*func_151602C0(u8*,Header2*,s32,s32,s32,s32,u8,u8,s32,u8,s32);'),('factory_position_float_array','struct225*func_151602C0(Header*,f32*,s32,s32,s32,s32,u8,u8,s32,u8,s32);'),('integer_rng_int','int func_150ADA20(void);'),('integer_rng_unsigned','u32 func_150ADA20(void);'),('float_rng_double','double func_150ADA68(void);'),('burst_short_count_word','void*func_15102B38(struct127*,u8,struct17*,struct17*,f32*,s32,u8,f32,struct17*,u8,s32,s16,u8,s32);'),('burst_float_double','void*func_15102B38(struct127*,u8,struct17*,struct17*,f32*,s16,u8,double,struct17*,u8,s32,s16,u8,s32);')):
        checks['bad_'+name]=common+decl+'\n'
    recipe=json.loads((O/'candidate-v16-commands.json').read_bytes())['executed_raw_stages'];cc=next(row for row in recipe if row[0].endswith('/cc'));flags=cc[:cc.index('-o')];rows=[]
    for compiler,args,cwd in(('ido',flags,C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=3','-fno-diagnostics-show-caret','-c'],R)):
        for name,text in checks.items():
            p=O/('abi-v18-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(text);rel=lambda v:Path(os.path.relpath(v,cwd)).as_posix();q=subprocess.run(args+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(compiler,name,(q.stdout+q.stderr)[-3500:])
            if name=='positive'and compiler=='native':assert not(q.stdout or q.stderr),q.stdout+q.stderr
            rows.append(dict(compiler=compiler,case=name,exit=q.returncode))
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_layout_rejects=2*(len(checks)-1),actual_SDK_root_and_both_typed_dispatchers_compiled=True,actual_C_transform_and_factory_definition_signatures_redeclared_compatible=True,legacy_transform_prototype_rejected=True,SDK_long32_not_int=True,actual_Header6_and_Header2_12=True,Header_pad5_unspecified=True,real_point_array_and_scratch_union_lifetimes=True,actual171entry_callback_table_root_slot76=True,source_SHA256=sha(SELECTED),compiles=rows,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
