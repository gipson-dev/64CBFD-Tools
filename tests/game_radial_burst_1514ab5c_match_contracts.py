"""Fail-closed pool controls and actual owner SDK/type compilation gates."""
from tools.tests.game_radial_burst_1514ab5c_match_qualify import *
from tools.check_radial_burst_1514ab5c_pool import verify
from tools.tests.test_game_projected_packet_draw import native_command
def main():
    dest=O/'contracts-v19b.json';assert not dest.exists();assert verify(RAW)['verified']
    data=RAW.read_bytes();h=pg.ELF_HEADER.unpack_from(data);hs=[pg.SECTION_HEADER.unpack_from(data,h[6]+i*h[11])for i in range(h[12])];sh=hs[h[13]];names=data[sh[4]:sh[4]+sh[5]]
    named={pg.read_c_string(names,s[0]):(i,s)for i,s in enumerate(hs)}
    poolindex,pool=named['.rodata'];f=parse_object(RAW)[1];text=named['.text'][1];rel=named['.rel.text'][1]
    mutants={'literal':(pool[4],1),'alignment':(pool[4]+31,1),'pool-writable':(h[6]+poolindex*h[11]+11,1),'target-word':(text[4]+f[FN]['value']+4,1),'neighbor-word':(text[4]+f['func_1514AF74']['value']+4,1),'relocation-kind':(rel[4]+7,1)}
    controls=[]
    for n,(at,mask)in mutants.items():
        b=bytearray(data);b[at]^=mask;p=O/('pool-control-v19b-'+n+'.o');assert not p.exists();p.write_bytes(b)
        try:verify(p)
        except ValueError:controls.append(n)
        else:raise AssertionError(('ineffective pool control',n))
    from tools.tests.game_radial_burst_1514ab5c_match_native import HEADER
    target_source=(O/'selected-v11.c').read_text();a,b=function_span(target_source,FN);target=HEADER+target_source[a:b]
    parent_source=(O/'caller-float-API-v8b.c').read_text();a,b=function_span(parent_source,CALLER)
    extra=re.search(r'typedef struct \{[^}]+\} BurstExtra1D43B0;',parent_source).group(0)
    caller='#include <ultra64.h>\n'+extra+'\ns32 func_150ADA20(void);void func_1516972C(u32);void func_1514AB5C(f32,f32,f32,f32,s16,f32,f32,f32,f32,s16,s16,u8);\n'+parent_source[a:b]
    tp='''\ntypedef void BurstAPI(f32,f32,f32,f32,s16,f32,f32,f32,f32,s16,s16,u8);
typedef char burst_type[__builtin_types_compatible_p(__typeof__(func_1514AB5C),BurstAPI)?1:-1];
typedef char burst_size[sizeof(RadialBurstParams1514AB5C)==72?1:-1];
typedef char burst_variant[__builtin_offsetof(RadialBurstParams1514AB5C,variant)==0x2F?1:-1];
typedef char burst_phase[__builtin_offsetof(RadialBurstParams1514AB5C,retainedPhase)==0x3C?1:-1];
typedef char burst_coef[__builtin_offsetof(RadialBurstParams1514AB5C,coefficient0)==0x40?1:-1];
'''
    cp='''\ntypedef s32 ParentAPI(u8*,f32,s32,f32,f32);
typedef void BurstAPI(f32,f32,f32,f32,s16,f32,f32,f32,f32,s16,s16,u8);
typedef char parent_type[__builtin_types_compatible_p(__typeof__(func_151A743C),ParentAPI)?1:-1];
typedef char child_type[__builtin_types_compatible_p(__typeof__(func_1514AB5C),BurstAPI)?1:-1];
'''
    jobs=[('target',target,tp,{'size':tp.replace('==72','==76'),'variant-offset':tp.replace('==0x2F','==0x30'),'phase-offset':tp.replace('==0x3C','==0x38'),'coefficient-offset':tp.replace('==0x40','==0x44'),'third-argument':tp.replace('f32,f32,f32,f32,s16','f32,f32,s32,f32,s16'),'count-argument':tp.replace('f32,f32,f32,f32,s16','f32,f32,f32,f32,s32')}),('caller',caller,cp,{'old-parent-ABI':cp.replace('u8*,f32,s32,f32,f32','u8*,f32,s32,s32,f32'),'old-child-ABI':cp.replace('f32,f32,f32,f32,s16','f32,f32,s32,f32,s32')})]
    good=[];bad=[]
    for owner,body,pins,negatives in jobs:
        for opt in('-O0','-O2'):
            for name,pin in [('positive',pins),*negatives.items()]:
                label=owner+'-'+opt[1:]+'-'+name;p=O/('sdk-v19b-'+label+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(body+pin)
                q=subprocess.run(native_command(opt)+['-c',str(p),'-o',str(obj)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
                if name=='positive':assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr);good.append(label)
                else:assert q.returncode!=0 and q.stderr,(label,'ineffective hard rejection');bad.append(label)
    row=dict(passed=True,pool_positive=True,effective_pool_controls=controls,recovered_function_quiet_compiles=good,effective_wrong_layout_or_API_rejects=bad,both_recovered_function_definitions_SDK32_checked=True,unchanged_shared_headers=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
