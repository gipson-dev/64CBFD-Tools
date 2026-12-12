"""Compile the root, all typed providers and the actual variadic caller in both ABIs."""
from tools.experiments.game_script_query_1509e3dc_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os
ROOT_TYPES=['s32','s32','s32 *']
PROVIDERS={'func_150CF040':('f32',['s32','s32']),'func_1508CA88':('s32',[]),'func_1508C9CC':('s32',[]),'func_1508C5B8':('s32',['s32','s32']),'func_15089F9C':('s32',['s32']),'func_1508E6D0':('s32',['s32']),'func_150881CC':('s32',['s32']),'func_15088218':('s32',['s32']),'func_15088270':('s32',['s32']),'func_150882B0':('s32',['s32']),'func_150882E4':('u32',['u32','u32']),'func_150887F8':('s32',[]),'func_1508B194':('s32',['s32']),'func_15083E90':('struct127 *',['s32'])}
def declaration(name,types,result='s32'):return result+' '+name+'('+(','.join(types)if types else'void')+');\n'
def preamble(text):
    head=text[:text.index('void func_1509DF20')];decls=text[text.index('f32 func_150CF040'):text.index('/* Evaluate one script query')]
    return head+decls
def caller_body():return definition((B/'conker/src/game_C8950.c').read_text(),'func_1509BE40')
def main():
    dest=O/'owner-sdk-v17.json';assert not dest.exists()and json.loads((O/'selection-v13.json').read_bytes())['passed'];text=(O/'candidate-v13.c').read_text();prefix=preamble(text)
    common=prefix+'\n#include <stdarg.h>\nextern s32 D_800D2F60[];\nextern s32 (*D_80088498[])(s32,s32,s32*);\n'+definition(text,FN)+'\n'+caller_body()+'\n'
    common+='typedef s32(*RootABI)('+','.join(ROOT_TYPES)+');\ntypedef s32(*CallerABI)(s32,...);\nvoid bind(void){RootABI p='+FN+';CallerABI q=func_1509BE40;(void)p;(void)q;}\n'
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(f32)==4','sizeof(u8)==1','sizeof(s8)==1','sizeof(s16)==2','sizeof(u16)==2','sizeof(s32[6])==24','sizeof(f32[4])==16','((s32)0xFFFFFFFF)==-1','((u32)-1)==0xFFFFFFFF','((u8)0x123456AB)==0xAB','((u8)-1)==255','((s8)255)==-1','((s16)0x1234FEDC)==-292','sizeof(struct127)>=32']
    pins+=['((u32)&((struct127*)0)->%s)==%d'%(name,at)for name,at in (('x_position',20),('y_position',24),('z_position',28))]
    checks='void pins(void){'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    cases={'positive':common+checks,'bad_root_return':common+declaration(FN,ROOT_TYPES,'void'),'bad_signed_global':common+'extern u8 D_800E0BD0;\n','bad_flag_width':common+'extern u8 D_8008FDBC;\n','bad_channel_type':common+'extern s32 D_800D2FD8[];\n','bad_caller_return':common+'void func_1509BE40(s32,...);\n','bad_caller_first_lane':common+'s32 func_1509BE40(f32,...);\n'}
    for i,kind in enumerate(ROOT_TYPES):
        ts=list(ROOT_TYPES);ts[i]='f32'if kind=='s32'else's32';cases['bad_root_lane_'+str(i)]=common+declaration(FN,ts)
    for name,(result,types)in PROVIDERS.items():
        cases['bad_'+name+'_return']=common+declaration(name,types,'s32'if result!='s32'else'void')
        if not types:cases['bad_'+name+'_extra_lane']=common+declaration(name,['s32'],result)
        for i,kind in enumerate(types):
            ts=list(types);ts[i]='f32'if kind in('s32','u32')else's32';cases['bad_'+name+'_lane_'+str(i)]=common+declaration(name,ts,result)
    for i,p in enumerate(pins):cases['bad_pin_%02d'%i]=common+checks.replace(p,'('+p+')==0',1)
    cc=json.loads((O/'candidate-v13-commands.json').read_bytes())['executed_raw_stages'][0];rows=[]
    for label,flags,cwd in(('ido',cc[:cc.index('-o')],C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=2','-fno-diagnostics-show-caret','-c'],R)):
        for name,body in cases.items():
            p=O/('abi-v17-'+label+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(body);rel=lambda p:Path(os.path.relpath(p,cwd)).as_posix();q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(label,name,(q.stdout+q.stderr)[-3000:])
            if name=='positive':assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3000:]
            rows.append(dict(compiler=label,case=name,exit=q.returncode))
    row=dict(passed=True,SDK_pins=len(pins),effective_IDO_native_rejects=2*(len(cases)-1),root_arguments=3,proper_root_API='s32(s32,s32,s32*)',typed_provider_APIs=len(PROVIDERS),actual_variadic_caller_body_and_callback_table_API_compiled=True,actual_struct127_XYZ_offsets_pinned=True,numeric_low_byte_and_signed_global_views_pinned=True,source_SHA256=sha(O/'candidate-v13.c'),prefix_SHA256=hashlib.sha256(prefix.encode()).hexdigest(),caller_body_SHA256=hashlib.sha256(caller_body().encode()).hexdigest(),compiles=rows,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
