"""SDK32 full-width wrapper forwarding and output-pointer contract, without FP."""
from tools.experiments.game_entity_point_scan_150a64c8_match import *
from tools.tests.test_game_projected_packet_draw import native_command

def harness():
    text=(O/'selected-source-v6.c').read_text();a=text.index('s32 func_150A64C8(');z=text.index('\n}',a)+2;body=text[a:z]
    values=(0,1,0xffffffff,32767,32768,0xffff8000,0xffff7fff,0x7fffffff,0x80000000,0x12345678,0xfedcba98)
    rows=[(x,z,y)for x in values for z in values for y in values]
    return r'''#include <ultra64.h>
static u32 seen[8],calls;static s32 *seenPointer;
s32 __attribute__((noinline)) func_150A6568(s32 x,s32 z,s32 *out,s32 selector,s32 xEnd,s32 zEnd,s32 yMin,s32 yMax) {
    seen[0]=x;seen[1]=z;seen[2]=(u32)out;seen[3]=selector;seen[4]=xEnd;seen[5]=zEnd;seen[6]=yMin;seen[7]=yMax;
    seenPointer=out;calls++;*out=(s32)((u32)x^(u32)z^(u32)yMax^0x13579bdfu);
    return (s32)((u32)yMax^0x2468ace0u);
}
BODY
static const u32 cases[][3]={ROWS};
static int run(void) {
    u32 i,j,result,want[8];s32 count;
    for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++) {
        const u32 *c=cases[i];count=(s32)0xdeadbeefu;calls=0;
        for(j=0;j<8;j++)seen[j]=0xa5a5a5a5u;
        result=(u32)func_150A64C8((s32)c[0],(s32)c[1],&count,(s32)c[2]);
        want[0]=c[0];want[1]=c[1];want[2]=(u32)&count;want[3]=0;want[4]=c[0];want[5]=c[1];want[6]=(u32)-10000;want[7]=c[2];
        if(calls!=1||seenPointer!=&count||result!=(c[2]^0x2468ace0u))return 10;
        for(j=0;j<8;j++)if(seen[j]!=want[j])return 11;
        if((u32)count!=(c[0]^c[1]^c[2]^0x13579bdfu))return 12;
    }
    return 0;
}
void _start(void){int r=run();__asm__ volatile("int $0x80"::"a"(1),"b"(r));__builtin_unreachable();}
'''.replace('BODY',body).replace('ROWS',',\n'.join('{'+','.join('0x%08Xu'%n for n in row)+'}'for row in rows)),len(rows)

def main():
    assert not(O/'native-progress-v8.json').exists();text,n=harness();profiles=[]
    def build_run(text,label,opt):
        source=O/(label+'.c');exe=O/label;assert not source.exists()and not exe.exists();source.write_text(text)
        command=native_command(opt)+['-fstrict-aliasing',str(source),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        q=subprocess.run([str(exe)],capture_output=True,timeout=30);row=dict(command=command,returncode=q.returncode,stdout=q.stdout.decode(),stderr=q.stderr.decode());(O/(label+'-result.json')).write_text(json.dumps(row,indent=2)+'\n');return row
    for opt in('-O0','-O2','-O3'):
        row=build_run(text,'native-v8-'+opt[1:],opt);assert(row['returncode'],row['stdout'],row['stderr'])==(0,'',''),row;profiles.append(dict(profile=opt,cases=n))
    controls=[]
    for label,a,b in(('upper-bound','-10000, yMax','-10000, x'),('unwanted-XZ-narrowing','func_150A6568(x, z, secondaryCount','func_150A6568((s16)x, (s16)z, secondaryCount')):
        assert text.count(a)==1;row=build_run(text.replace(a,b),'native-control-v8-'+label,'-O2');assert row['returncode']in(10,11,12),row;controls.append(label)
    row=dict(passed=True,SDK32_profiles=profiles,executions=3*n,UBSan_and_strict_aliasing=True,full_32_bit_XZ_and_upper_bound_preserved=True,eight_helper_arguments_and_single_call_pointer_write_and_return_checked=True,effective_controls=controls,full_scanner_native_C_claimed=False,source_installed=False,matching_credit=0)
    (O/'native-progress-v8.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
