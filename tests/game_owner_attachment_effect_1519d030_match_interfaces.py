from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import *
import tools.tests.game_owner_attachment_effect_1519d030_match_inventory as inventory
inventory.SELECTED=O/'candidate-v44.c'
SELECTED=inventory.SELECTED
from tools.tests.test_game_projected_packet_draw import native_command
def main():
    dest=O/'interfaces-v46.json';assert not dest.exists();inv=json.loads((O/'inventory-v35.json').read_bytes());assert inv['passed']
    text=SELECTED.read_text();h=prefix()+'\ntypedef struct GameListNode GameListNode;\n'+definition(text,FN).split('{',1)[0]+';\n'+definition(text,CB).split('{',1)[0]+';\n'+'\n'.join(v+';'for v in inv['source_callees'].values())+'\n'
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(f32)==4','sizeof(s16)==2','sizeof(u8)==1','((u8)-1)>0','((s16)-1)<0','sizeof(OwnerEffectPoint1519D030)==12','sizeof(((OwnerEffectPoint1519D030*)0)->v)==12','sizeof(MatrixPointBinding)==20','sizeof(OwnerEffectPreset1519D030)==64','sizeof(OwnerEffectPayload1519D030)==96','sizeof(OwnerEffectRequest1519D030)==28','sizeof(struct255)==580']
    fields={
      'MatrixPointBinding':dict(owner=0,ownerIdentity=4,matrixIndex=5,flags=6,reserved7=7,point=8),
      'OwnerEffectPreset1519D030':dict(firstScale=0,secondScale=4,field08=8,count=12,matrixIndex=16,point=20,field20=32,field22=34,field24=36,field28=40,field2C=44,field30=48,field34=52,field38=56,field3A=58,color=60),
      'OwnerEffectPayload1519D030':dict(binding=0,position=20,field20=32,firstScale=36,secondScale=40,field2C=44,field30=48,field34=52,field38=56,field3C=60,field40=64,field42=66,field44=68,field46=70,field48=72,field4A=74,presetIndex=76,ownerPosition=80,color=92),
      'OwnerEffectRequest1519D030':dict(point=0,duration=12,flags=14,kind=16,count=21),
      'OwnerEffectRecord1519E464':dict(context=1,slot=12,flags=13,duration=14,payload=40),
      'struct127':dict(interaction_state=0,x_position=20,y_position=24,z_position=28,unique_id=59,unk1D4=468)}
    for typename,values in fields.items():pins+=['((u32)&(('+typename+'*)0)->'+name+')=='+str(at)for name,at in values.items()]
    positive=h+'void pins(void){\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    checks=dict(positive=positive,bad_payload=positive.replace('sizeof(OwnerEffectPayload1519D030)==96','sizeof(OwnerEffectPayload1519D030)==92'),bad_request=positive.replace('sizeof(OwnerEffectRequest1519D030)==28','sizeof(OwnerEffectRequest1519D030)==24'),bad_preset=positive.replace('sizeof(OwnerEffectPreset1519D030)==64','sizeof(OwnerEffectPreset1519D030)==60'),bad_point_array=positive.replace('->v)==12','->v)==16'),bad_matrix_stride_is_struct_size=positive.replace('sizeof(struct255)==580','sizeof(struct255)==64'),bad_request_count=positive.replace(')->count)==21',' )->count)==20'),bad_root_return=h+'s32 func_1519D030(u8*,s32,s16,u8,u8,s32);\n',bad_root_duration=h+'u8*func_1519D030(u8*,s32,s32,u8,u8,s32);\n',bad_root_flag=h+'u8*func_1519D030(u8*,s32,s16,s32,u8,s32);\n',bad_root_channel=h+'u8*func_1519D030(u8*,s32,s16,u8,u32,s32);\n',bad_root_arity=h+'u8*func_1519D030(u8*,s32,s16,u8,u8);\n',bad_member_key_pointer=h+'s32 func_1514ED3C(GameListNode*,u8*,GameListNode**);\n',bad_attach_fourth_argument=h+'s32 func_1514EC1C(s32,s32,s16,s32);\n',bad_callback_return=h+'s32 func_1519E464(OwnerEffectRecord1519E464*);\n')
    copy_body=definition((B/'conker/src/libultra/libc/string.c').read_text(),'memcpy')
    checks['positive'] += '\n' + copy_body + '\n'
    checks['bad_memcpy_legacy_u32']=h+'void *memcpy(void *, const void *, u32);\n'
    checks['bad_memcpy_const']=h+'void *memcpy(void *, void *, size_t);\n'
    cc=next(row for row in json.loads((O/'candidate-v44-commands.json').read_bytes())['executed_raw_stages']if row[0].endswith('/cc'));flags=cc[:cc.index('-o')];rows=[]
    for compiler,args,cwd in(('ido',flags,C),('native',native_command('-O2')+['-fmax-errors=3','-fno-diagnostics-show-caret','-c'],R)):
        for name,content in checks.items():
            assert name=='positive'or content!=positive,(name,'Ineffective negative control');p=O/('abi-v46-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(content)
            rel=lambda v:Path(__import__('os').path.relpath(v,cwd)).as_posix();q=subprocess.run(args+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert(q.returncode==0)==(name=='positive'),(compiler,name,q.stdout+q.stderr)
            if name=='positive'and compiler=='native':assert not(q.stdout or q.stderr),q.stdout+q.stderr
            rows.append(dict(compiler=compiler,case=name,exit=q.returncode))
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_rejects=2*(len(checks)-1),compiles=rows,actual_definition_signatures_for_four_providers_compiled_against_selected_declarations=True,all_shared_points_contain_f32_array=True,SDK_owner_matrix_type_struct255_and_fixed64byte_stride_distinguished=True,canonical_o32_compiler_CWD=True,no_shared_header_edits=True,actual_SDK_memcpy_size_t_definition_compiled=True,legacy_u32_memcpy_and_mutable_source_rejected_both_compilers=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
