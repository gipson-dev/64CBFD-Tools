"""Check the real registered callback and the actual factory's array layout."""
from tools.tests.game_attachment_ring_update_1519d240_match_inventory import *
from tools.tests.test_game_projected_packet_draw import native_command
def main():
    dest=O/'interfaces-v13.json';assert not dest.exists()and json.loads((O/'inventory-v12.json').read_bytes())['passed']
    source=SELECTED.read_text();provider=(B/'conker/src/game/generated_174BF0.c').read_text();a=provider.index('typedef struct { s32 words[9]; } EffectOptional15147A80;');b=provider.index('void *func_15167A68(',a)
    h=prefix()+'\n'+provider[a:b]+definition(source,FN).split('{',1)[0]+';\nextern s32 (*D_8008A200[])(u8*);\nvoid *func_15167A68(s32,s32,s32,s32,u8,u8);u8 *func_1515D480(s32);u8 *func_1515D440(void);extern s32 D_80082FA0;\n'
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(AttachmentParticle1519D240)==36','sizeof(OwnerEffectPayload1519D030)==96','sizeof(OwnerEffectPoint1519D030)==12','sizeof(EffectCore15147A80)==160','sizeof(((EffectCore15147A80*)0)->position)==12','sizeof(((AttachmentParticle1519D240*)0)->position.v)==12','((u8)-1)>0','((s8)-1)<0']
    fields={'AttachmentParticle1519D240':dict(position=0,velocity=12,scale=24,remaining=28,delay=30,opacity=32),'EffectCore15147A80':dict(flags=44,position=84,end=148,payload=152),'OwnerEffectPayload1519D030':dict(firstScale=36,field30=48,field34=52,field46=70),'MatrixPointBinding':dict(flags=6)}
    for typename,values in fields.items():pins+=['((u32)&(('+typename+'*)0)->'+name+')=='+str(at)for name,at in values.items()]
    positive=h+'\n'+definition(provider,'func_15147A80')+'\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'D_8008A200[3]=func_1519D240;}\n'
    checks=dict(positive=positive,bad_particle_size=positive.replace('==36','==32',1),bad_position_offset=positive.replace(')->position)==84',' )->position)==80'),bad_end_pointer=positive.replace(')->end)==148',' )->end)==144'),bad_payload_pointer=positive.replace(')->payload)==152',' )->payload)==156'),bad_velocity=positive.replace(')->velocity)==12',' )->velocity)==16'),bad_remaining=positive.replace(')->remaining)==28',' )->remaining)==30'),bad_delay=positive.replace(')->delay)==30',' )->delay)==28'),bad_factory_vector_view=positive.replace('f32 position[3];','OwnerEffectPoint1519D030 position;'),bad_root_return=h+'void func_1519D240(u8*);\n',bad_root_pointer_return=h+'u8*func_1519D240(u8*);\n',bad_root_arg=h+'s32 func_1519D240(struct260*);\n',bad_root_arity=h+'s32 func_1519D240(void);\n')
    cc=next(row for row in json.loads((O/'candidate-v9-commands.json').read_bytes())['executed_raw_stages']if row[0].endswith('/cc'));flags=cc[:cc.index('-o')];rows=[]
    for compiler,args,cwd in(('ido',flags,C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=3','-fno-diagnostics-show-caret','-c'],R)):
        for name,content in checks.items():
            assert name=='positive'or content!=positive,(name,'ineffective control');p=O/('abi-v13-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(content)
            relative=lambda v:Path(__import__('os').path.relpath(v,cwd)).as_posix()
            q=subprocess.run(args+['-o',relative(obj),relative(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(compiler,name,q.stdout+q.stderr)
            if compiler=='native'and name=='positive':assert not(q.stdout or q.stderr),q.stdout+q.stderr
            rows.append(dict(compiler=compiler,case=name,exit=q.returncode))
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_and_layout_rejects=2*(len(checks)-1),actual_s32_u8_pointer_registry_assignment_compiled=True,actual115word_factory_C_body_compiled=True,incompatible_factory_array_to_point_change_rejected=True,shared_headers_unchanged=True,compiles=rows,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
