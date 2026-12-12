"""Compile actual SDK layouts and every recovered root/provider lane in both ABIs."""
from tools.experiments.game_visibility_collector_1518652c_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os
ROOT_TYPES=['s32','s32','s32','ClipVertex *','f32 [4][4]','ClipVertex *']
PROVIDERS={'func_1510F800':('void',['s32']),'func_1510F720':('s32',['s32','s32','s32','u8 **']),'bzero':('void',['void *','int']),'func_150A5B90':('ClipVertex *',['u32 *','ClipVertex *','f32 [4][4]','ClipVertex *'])}
def declaration(name,types,result='s32'):return result+' '+name+'('+','.join(types)+');\n'
def preamble(text):
    end=text.index('} ClipVertex;')+len('} ClipVertex;');start=text.rfind('typedef struct {',0,end);begin=text.index('extern u8 D_800DE041;');stop=text.index('/* Decode nearby leaf visibility',begin)
    return '#include <ultra64.h>\n'+text[start:end]+'\n'+text[begin:stop]
def main():
    dest=O/'owner-sdk-v29.json';assert not dest.exists()and json.loads((O/'selection-v28.json').read_bytes())['passed']
    text=(O/'candidate-v28.c').read_text();prefix=preamble(text);common=prefix+definition(text,FN)+'\n'
    common+='typedef s32(*RootABI)('+','.join(ROOT_TYPES)+');\nvoid bind(void){RootABI p='+FN+';(void)p;}\n'
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(f32)==4','sizeof(u8)==1','sizeof(s16)==2','sizeof(ClipVertex)==20','sizeof(u8*[16])==64','sizeof(u32[187])==748','sizeof(f32[4][4])==64','((s32)0xFFFFFFFF)==-1','((u32)-1)==0xFFFFFFFF','((u8)255)==255']
    fields=dict(x=0,y=4,z=8,first=12,second=14,third=16,retained=18)
    pins+=['((u32)&((ClipVertex*)0)->%s)==%d'%(name,offset)for name,offset in fields.items()]
    common+='struct VertexAlignment{u8 leading;ClipVertex v;};\n';pins+=['((u32)&((struct VertexAlignment*)0)->v)==4','187*32==0x1760']
    checks='void pins(void){'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    cases={'positive':common+checks,'bad_root_return':common+declaration(FN,ROOT_TYPES,'void'),'bad_filter_pointer':common+'extern s32 *D_800D3668;\n','bad_bitset_end_pointer':common+'extern u8 *D_800D3694;\n'}
    for i,kind in enumerate(ROOT_TYPES):
        changed=list(ROOT_TYPES);changed[i]='f32'if kind=='s32'else's32';cases['bad_root_lane_'+str(i)]=common+declaration(FN,changed)
    for name,(result,types)in PROVIDERS.items():
        cases['bad_'+name+'_return']=common+declaration(name,types,'s32'if result!='s32'else'void')
        for i,kind in enumerate(types):
            changed=list(types);changed[i]='f32'if kind in('s32','int')else's32';cases['bad_'+name+'_lane_'+str(i)]=common+declaration(name,changed,result)
    for i,p in enumerate(pins):cases['bad_pin_%02d'%i]=common+checks.replace(p,'('+p+')==0',1)
    cc=json.loads((O/'candidate-v28-commands.json').read_bytes())['executed_raw_stages'][0];rows=[]
    for label,flags,cwd in(('ido',cc[:cc.index('-o')],C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=2','-fno-diagnostics-show-caret','-c'],R)):
        for name,body in cases.items():
            p=O/('abi-v29-'+label+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(body);rel=lambda path:Path(os.path.relpath(path,cwd)).as_posix()
            q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(label,name,(q.stdout+q.stderr)[-2500:])
            if name=='positive':assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-2500:]
            rows.append(dict(compiler=label,case=name,exit=q.returncode))
    result=dict(passed=True,SDK_pins=len(pins),effective_IDO_native_rejects=2*(len(cases)-1),root_arguments=6,actual_context_collection_SDK_bzero_and_handwritten_output_signatures=True,vertex_size20_and_alignment4=True,all7_vertex_fields_pinned=True,leaf_pointer_array_bytes=64,bitset_bytes=748,matrix_bytes=64,prefix_SHA256=hashlib.sha256(prefix.encode()).hexdigest(),source_SHA256=sha(O/'candidate-v28.c'),compiles=rows,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
