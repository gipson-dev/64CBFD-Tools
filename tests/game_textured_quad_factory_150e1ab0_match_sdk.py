from tools.experiments.game_textured_quad_factory_150e1ab0_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os
ROOT_TYPES=['s32']+['f32']*10+['s16','u16','s8','s16','s16','void *','u8','u8','s32','u8','u8']+['f32']*6
WRAP0_TYPES=['void *','u8','s16','s32']+['f32']*6+['s16','s16','u16','u8']
WRAP1_TYPES=['void *','u8','s16','s32']+['f32']*6+['s16','s16','u16','f32','f32','u8','f32']
def preamble(text):
    a=text.index('typedef struct {');b=text.index('/* Create two texture-sized',a)
    return '#include <ultra64.h>\n#include "structs.h"\n'+text[a:b]
def declaration(fn,types,result='void'):return result+' '+fn+'('+','.join(types)+');\n'
def main():
    dest=O/'owner-sdk-v17.json';assert not dest.exists()and json.loads((O/'selection-v16.json').read_bytes())['passed']
    text=(O/'candidate-v16.c').read_text();prefix=preamble(text);assert len(ROOT_TYPES)==28 and len(WRAP0_TYPES)==14 and len(WRAP1_TYPES)==17
    common=prefix+definition(text,FN)+'\n'+(B/'conker/src/game/translation_units/10EF60_wrappers.c').read_text()
    common+='\ntypedef void(*RootABI)('+','.join(ROOT_TYPES)+');\ntypedef void(*FirstABI)('+','.join(WRAP0_TYPES)+');\ntypedef void(*SecondABI)('+','.join(WRAP1_TYPES)+');\nvoid bind(void){RootABI r=func_150E1AB0;FirstABI a=func_150E2DB4;SecondABI b=func_150E2EA4;(void)r;(void)a;(void)b;}\n'
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(f32)==4','sizeof(f64)==8','sizeof(u8)==1','sizeof(s8)==1','sizeof(s16)==2','sizeof(u16)==2','sizeof(Vtx)==16','sizeof(QuadFactoryRecordE1AB0)==256','sizeof(QuadTextureE1AB0)==10','((s8)255)==-1','((s16)65535)==-1','((u16)-1)==65535','((s32)0xFFFFFFFF)==-1']
    fields={'QuadFactoryRecordE1AB0':dict(header=0,vertices=16,lifetime=0x90,retained92=0x92,x=0x94,y=0x98,z=0x9c,pitch=0xa0,yaw=0xa4,parameterA8=0xa8,parameterAC=0xac,targetX=0xb0,targetY=0xb4,targetZ=0xb8,radiusBC=0xbc,radiusC0=0xc0,zeroC4=0xc4,zeroC8=0xc8,zeroCC=0xcc,mode=0xd0,retainedD1=0xd1,countD2=0xd2,countD4=0xd4,countD6=0xd6,textureIndex=0xd8,styleDA=0xda,phaseDB=0xdb,owner=0xdc,countE0=0xe0,styleE2=0xe2,zeroE3=0xe3,valuesE4=0xe4,flagFC=0xfc,zeroFD=0xfd,flagFE=0xfe,retainedFF=0xff),'QuadTextureE1AB0':dict(retained0=0,width=6,height=8),'Vtx':{'v.flag':6,'v.tc[0]':8,'v.tc[1]':10}}
    pins+=['((u32)&((%s*)0)->%s)==%d'%(kind,field,at)for kind,items in fields.items()for field,at in items.items()]
    checks='\nvoid pins(void){'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    cases={'positive':common+checks,'bad_root_return':common+declaration(FN,ROOT_TYPES,'s32'),'bad_first_return':common+declaration('func_150E2DB4',WRAP0_TYPES,'s32'),'bad_second_return':common+declaration('func_150E2EA4',WRAP1_TYPES,'s32'),'bad_allocator_return':common+'\ns32 func_15167A68(s32,s32,s32,s32,u8,u8);\n','bad_allocator_context':common+'\nvoid*func_15167A68(s32,s32,s32,s32,u8,s32);\n','bad_delete_pointer':common+'\nvoid func_1516979C(QuadFactoryRecordE1AB0*);\n','bad_angle_return':common+'\nf64 func_150484A0(f32,f32);\n','bad_angle_parameter':common+'\nf32 func_150484A0(f32,f64);\n','bad_texture_table':common+'\nextern u32 D_8008CA4C[];\n'}
    for fn,types in((FN,ROOT_TYPES),('func_150E2DB4',WRAP0_TYPES),('func_150E2EA4',WRAP1_TYPES)):
        for i,kind in enumerate(types):
            changed=list(types);changed[i]='f64'if kind=='f32'else's32'if kind!='s32'else'f32';cases['bad_'+fn+'_'+str(i)]=common+declaration(fn,changed)
    for i,p in enumerate(pins):cases['bad_pin_%02d'%i]=common+checks.replace(p,'('+p+')==0',1)
    cc=json.loads((O/'candidate-v16-commands.json').read_bytes())['executed_raw_stages'][0];results=[]
    for label,flags,cwd in(('ido',cc[:cc.index('-o')],C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=2','-fno-diagnostics-show-caret','-c'],R)):
        for name,body in cases.items():
            p=O/('abi-v17-'+label+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(body);rel=lambda path:Path(os.path.relpath(path,cwd)).as_posix()
            q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(label,name,(q.stdout+q.stderr)[-3000:])
            if name=='positive':assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3000:]
            results.append(dict(compiler=label,case=name,exit=q.returncode))
    row=dict(passed=True,SDK_pins=len(pins),effective_incompatible_IDO_native_rejects=2*(len(cases)-1),root_arguments=28,wrapper_arguments=[14,17],actual_allocator_void_pointer_return_and_two_byte_tags_qualified=True,actual_struct102_delete_API_qualified=True,actual_two_float_angle_API_qualified=True,record_bytes=256,vertex_bytes=16,texture_header_bytes=10,dimension_locals_u16=True,all_record_and_vertex_field_offsets_pinned=True,prefix_SHA256=hashlib.sha256(prefix.encode()).hexdigest(),source_SHA256=sha(O/'candidate-v16.c'),source_installed=False,new_matching_credit=0,compiles=results,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
