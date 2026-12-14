"""Fail-closed switch mutations and hard SDK32 type/layout rejections."""
from tools.tests.game_display_list_interpreter_15040a78_match_qualify import *
from tools.check_display_list_interpreter_15040a78_pool import verify
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.game_display_list_interpreter_15040a78_match_native import HEADER

def main():
    dest=O/'contracts-v16.json';assert not dest.exists();assert verify(RAW)['verified']
    data=RAW.read_bytes();h=pg.ELF_HEADER.unpack_from(data);hs=[pg.SECTION_HEADER.unpack_from(data,h[6]+i*h[11])for i in range(h[12])];sh=hs[h[13]];strings=data[sh[4]:sh[4]+sh[5]];named={pg.read_c_string(strings,s[0]):(i,s)for i,s in enumerate(hs)}
    index,pool=named['.rodata'];fs=parse_object(RAW)[1];text=named['.text'][1];rt=named['.rel.text'][1];rp=named['.rel.rodata'][1]
    mutants={'switch-target':(pool[4],1),'alignment':(pool[4]+31,1),'writable':(h[6]+index*h[11]+11,1),'target-body':(text[4]+fs[FN]['value']+4,1),'neighbor-body':(text[4]+fs['func_15040350']['value']+4,1),'text-relocation':(rt[4]+7,1),'pool-relocation':(rp[4]+7,1)}
    effective=[]
    for n,(at,mask)in mutants.items():
        bad=bytearray(data);bad[at]^=mask;p=O/('pool-negative-v16-'+n+'.o');assert not p.exists();p.write_bytes(bad)
        try:verify(p)
        except ValueError:effective.append(n)
        else:raise AssertionError(('Pool control did not reject',n))
    whole=(O/'selected-v12.c').read_text();a,b=function_span(whole,FN);body=HEADER+whole[whole.index('#if defined(__BYTE_ORDER__)'):b]+'\n#undef DISPLAY_LIST_OPCODE_6D800\n'
    pins='''
typedef void InterpreterAPI(Gfx*,Gfx*,Gfx*);
typedef void HandlerAPI(s32);
typedef char target_type[__builtin_types_compatible_p(__typeof__(func_15040A78),InterpreterAPI)?1:-1];
typedef char handler_type[__builtin_types_compatible_p(__typeof__(*D_800844B0[0]),HandlerAPI)?1:-1];
typedef char packet_size[sizeof(Gfx)==8?1:-1];
typedef char packet_offset[__builtin_offsetof(Gfx,words.w1)==4?1:-1];
'''
    negatives={'old-no-args':pins.replace('InterpreterAPI(Gfx*,Gfx*,Gfx*)','InterpreterAPI(void)'),'integer-ABI':pins.replace('InterpreterAPI(Gfx*,Gfx*,Gfx*)','InterpreterAPI(s32,s32,s32)'),'return-ABI':pins.replace('typedef void InterpreterAPI','typedef s32 InterpreterAPI'),'handler-return':pins.replace('typedef void HandlerAPI','typedef s32 HandlerAPI'),'Gfx-size':pins.replace('==8','==12'),'word-offset':pins.replace('==4','==0')}
    good=[];bad=[]
    for opt in('-O0','-O2'):
        for name,pin in[('positive',pins),*negatives.items()]:
            label=opt[1:]+'-'+name;p=O/('SDK-v16-'+label+'.c');ob=p.with_suffix('.o');assert not p.exists();p.write_text(body+pin)
            q=subprocess.run(native_command(opt)+['-c',str(p),'-o',str(ob)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            if name=='positive':assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr);good.append(label)
            else:assert q.returncode!=0 and q.stderr,(label,'Type control ineffective');bad.append(label)
    row=dict(passed=True,pool_positive=True,effective_pool_controls=effective,recovered_function_quiet_compiles=good,effective_wrong_layout_or_API_rejects=bad,unchanged_shared_headers=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
