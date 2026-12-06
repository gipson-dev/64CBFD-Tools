"""SDK32 C checks cover initialized wave and both inactive return paths only."""
from tools.tests.game_timed_palette_overlay_1517f564_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command

def harness():
    text=(O/'selected-source-v8.c').read_text();a=text.index('Gfx *func_1517F564(');z=text.index('\n}\n',a)+3;body=text[a:z]
    cases=[c for c in corpus()if c.mode or not c.gate or not c.alpha];rows=[]
    for c in cases:
        m=fixture(c);args,csr=expected(c,m);args=(CURSOR,0,0,0,0,0)if args is None else args
        rgb=[m[0x8008d010+6*c.palette+i]for i in range(6)]
        rows.append('{%d,%d,%d,%d,%d,0x%Xu,{%s},{%s},%d,%d}'%(c.gate,c.alpha,c.mode,c.angle,c.palette,sine(c.angle),','.join(map(str,rgb)),','.join(str(v)+'u'for v in args[1:5]),c.csr&3,32 if csr&4 else 0))
    return r'''#include <ultra64.h>
u16 D_800DDE08;
u8 D_800DDD8A,D_800DDD8B,D_800DDD8C,D_800DDD89;
u8 D_8008D010[256][6];
static Gfx output[8];
static u32 sineWord,observed[4],draws,lookups;
f32 __attribute__((noinline)) func_15048A40(u8 phase) {
    union {u32 bits;f32 value;} v;
    if (phase!=D_800DDD89) __builtin_trap();
    lookups++;v.bits=sineWord;return v.value;
}
Gfx *__attribute__((noinline)) func_1517F08C(Gfx *p,s32 a,s32 r,s32 g,s32 b,s32 ch) {
    if(p!=output||ch) __builtin_trap();
    observed[0]=a;observed[1]=r;observed[2]=g;observed[3]=b;draws++;return p+5;
}
BODY
struct Case {u32 gate,alpha,mode,angle,palette,sine;u8 colors[6];u32 want[4],rm,flags;};
static const struct Case cases[]={ROWS};
static int run(void) {
    u32 i,j,csr,status;Gfx *end;static const u32 rounding[4]={0,3,2,1};
    for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++) {
        const struct Case *c=&cases[i];D_800DDE08=c->gate;D_800DDD8B=c->alpha;
        D_800DDD8C=c->mode;D_800DDD89=c->angle;D_800DDD8A=c->palette;sineWord=c->sine;
        for(j=0;j<6;j++)D_8008D010[c->palette][j]=c->colors[j];
        draws=lookups=0;csr=0x1f80u|(rounding[c->rm]<<13);
        __asm__ volatile("ldmxcsr %0"::"m"(csr):"memory");
        end=func_1517F564(output);
        __asm__ volatile("stmxcsr %0":"=m"(status)::"memory");
        if(c->gate&&c->alpha) {
            if(!c->mode)return 9; /* Excluded indeterminate C path. */
            if(end!=output+5||draws!=1||lookups!=1)return 10;
            for(j=0;j<4;j++)if(observed[j]!=c->want[j])return 11;
            if((status&63)!=c->flags)return 12;
        } else if(end!=output||draws||lookups)return 13;
    }
    return 0;
}
void _start(void){int r=run();__asm__ volatile("int $0x80"::"a"(1),"b"(r));__builtin_unreachable();}
'''.replace('BODY',body).replace('ROWS',',\n'.join(rows)),len(cases)

def main():
    assert not(O/'native-progress-v12.json').exists();text,n=harness();profiles=[]
    def build_run(text,label,opt):
        source=O/(label+'.c');exe=O/label;assert not source.exists()and not exe.exists();source.write_text(text)
        command=native_command(opt)+['-frounding-math','-fno-fast-math','-fstrict-aliasing','-Wno-error=uninitialized','-Wno-error=maybe-uninitialized',str(source),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(label+'-compile.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        q=subprocess.run([str(exe)],capture_output=True,timeout=60);row=dict(command=command,returncode=q.returncode,stdout=q.stdout.decode(),stderr=q.stderr.decode());(O/(label+'-result.json')).write_text(json.dumps(row,indent=2)+'\n');return row
    for opt in('-O0','-O2','-O3'):
        row=build_run(text,'native-v12-'+opt[1:],opt);assert(row['returncode'],row['stdout'],row['stderr'])==(0,'',''),row;profiles.append(dict(profile=opt,cases=n))
    controls=[]
    for label,a,b in(('wrong-opacity-scale',' * 0.5f',' * 1.0f'),('wrong-blue-start','(f32)(u32)colors[2] + blend','(f32)(u32)colors[1] + blend')):
        assert text.count(a)==1;row=build_run(text.replace(a,b),'control-v12-'+label,'-O2');assert row['returncode']in(10,11,12),row;controls.append(label)
    row=dict(passed=True,SDK32_profiles=profiles,executions=3*n,UBSan_and_strict_aliasing=True,all_rounding_modes=True,exact_draw_args_return_and_masked_FP_sticky_flags=True,portable_C_indeterminate_branch_executed=False,early_mode_zero_paths_only_when_inactive=True,effective_controls=controls,source_installed=False,matching_credit=0)
    (O/'native-progress-v12.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
