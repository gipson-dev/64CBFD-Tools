"""Compile the actual SDK, callback descriptor and all three provider APIs."""
from tools.experiments.game_double_bank_quad_renderer_1510e120_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os
ROOT_TYPES=['Gfx *','void *','s16']
PROVIDERS={'func_150A7D00':('void',['volatile s16 *','f32','f32','f32']),'func_1510D0EC':('u32',['s32','s32 *','s32','s32']),'func_1506196C':('s32',['u8 *','s32'])}
def declaration(name,types,result):return result+' '+name+'('+','.join(types)+');\n'
def preamble(text):return '#include <ultra64.h>\n'+text[text.index('extern u8 D_800BE9C0;'):text.index('/* Draw a double-buffered quad')]
def descriptor():
    source=(B/'conker/src/game_1944C0.c').read_text();a=source.index('typedef struct {\n    u8 unidentified00[8];');b=source.index('} ListRenderDescriptor;',a)+len('} ListRenderDescriptor;');return source[a:b]
def main():
    dest=O/'owner-sdk-v24.json';assert not dest.exists()and json.loads((O/'selection-v14.json').read_bytes())['passed']
    text=(O/'candidate-v13.c').read_text();prefix=preamble(text)
    common=prefix+'\n'+descriptor()+'\n'+definition(text,FN)+'\n'
    common+='void bind(void){ListRenderDescriptor d;Gfx*(*p)(Gfx*,void*,s16)='+FN+';d.draw=p;(void)d.draw;}\n'
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(f32)==4','sizeof(u8)==1','sizeof(s16)==2','sizeof(Gfx)==8','sizeof(Mtx)==64','sizeof(Vtx)==16','sizeof(ListRenderDescriptor)==52','((s16)0xFEDC)==-292','((s16)0xFFFF)==-1','((u32)(s32)-1)==0xFFFFFFFF']
    pins+=['((u32)&((Gfx*)0)->words.%s)==%d'%(n,i)for n,i in [('w0',0),('w1',4)]]
    pins+=['((u32)&((Vtx*)0)->v.%s)==%d'%(n,i)for n,i in [('flag',6),('tc',8),('cn',12)]]
    pins+=['((u32)&((ListRenderDescriptor*)0)->%s)==%d'%(n,i)for n,i in [('draw',8),('beforeList',16),('before',20),('after',32),('afterList',36),('mode',48)]]
    checks='void pins(void){'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    cases={'positive':common+checks,'bad_root_return':common+declaration(FN,ROOT_TYPES,'void'),'bad_bank_width':common+'extern s32 D_800BE9C0;\n','bad_resource_cache_width':common+'extern s16 D_800DD1B4;\n','bad_alpha_cache_width':common+'extern s32 D_800DD1C6;\n','bad_resource_table_type':common+'extern f32 D_80091770[];\n'}
    for i,t in enumerate(ROOT_TYPES):
        ts=list(ROOT_TYPES);ts[i]='f32'if t=='s16'else's32';cases['bad_root_lane_'+str(i)]=common+declaration(FN,ts,'Gfx *')
    cases['bad_root_untruncated_index']=common+declaration(FN,['Gfx *','void *','s32'],'Gfx *')
    for name,(result,types)in PROVIDERS.items():
        cases['bad_'+name+'_return']=common+declaration(name,types,'s32'if result!='s32'else'void')
        for i,t in enumerate(types):
            ts=list(types);ts[i]='f32'if t in('s32','u32')else's32';cases['bad_'+name+'_lane_'+str(i)]=common+declaration(name,ts,result)
    for i,p in enumerate(pins):cases['bad_pin_%02d'%i]=common+checks.replace(p,'('+p+')==0',1)
    cc=json.loads((O/'candidate-v13-commands.json').read_bytes())['executed_raw_stages'][0];results=[]
    for label,flags,cwd in [('ido',cc[:cc.index('-o')],C),('native',native_command('-O2')+['-Wno-error=maybe-uninitialized','-fno-builtin','-fmax-errors=2','-fno-diagnostics-show-caret','-c'],R)]:
        for name,body in cases.items():
            p=O/('abi-v24-'+label+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_bytes(body.encode());rel=lambda p:Path(os.path.relpath(p,cwd)).as_posix()
            q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(label,name,(q.stdout+q.stderr)[-2500:])
            if name=='positive':
                if label=='ido':assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-2500:]
                else:
                    warnings=[line for line in q.stderr.splitlines()if 'warning:'in line]
                    assert not q.stdout and len(warnings)==1 and 'alpha'in warnings[0]and 'may be used uninitialized'in warnings[0]and 'error:'not in q.stderr,q.stdout+q.stderr
            results.append(dict(compiler=label,case=name,exit=q.returncode))
    row=dict(passed=True,SDK_pins=len(pins),effective_IDO_native_rejects=2*(len(cases)-1),proper_root_API='Gfx*(Gfx*,void*,s16)',typed_provider_APIs=3,actual52_byte_descriptor_and_draw_callback_compiled=True,actual_Gfx_Mtx_Vtx_layout_pinned=True,actual_full_caller_qualification_still_pending=True,only_expected_native_alpha_domain_warning_allowed=True,active_record_kind0_or1_contract_qualification_pending=True,source_SHA256=sha(O/'candidate-v13.c'),prefix_SHA256=hashlib.sha256(prefix.encode()).hexdigest(),descriptor_SHA256=hashlib.sha256(descriptor().encode()).hexdigest(),compiles=results,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
