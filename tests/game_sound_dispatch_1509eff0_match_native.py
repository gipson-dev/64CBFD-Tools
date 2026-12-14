"""SDK32 four-TU root and real handle wrappers with effective source controls."""
from tools.tests.game_sound_dispatch_1509eff0_match_model import *
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START
import re
def definition(text,name):
    try:return function_span(text,name)
    except ValueError:
        hits=list(re.finditer(r'^(?:u32|s32|u16|void) '+name+r'\([^\n]*\)\n',text,re.M));assert len(hits)==1,name
        start=hits[0].start();opening=text.index('{',hits[0].end());depth=0
        for i in range(opening,len(text)):
            if text[i]=='{':depth+=1
            elif text[i]=='}':
                depth-=1
                if not depth:return start,i+1
        raise AssertionError('Unclosed K&R definition')
ALIGNED_START=r'''
__asm__(".text\n.globl _start\n_start:\nand $-16,%esp\ncall run\nmov %eax,%ebx\nmov $1,%eax\nint $0x80\n");
'''
H='''#include <ultra64.h>
extern s32 D_800D3840;extern s32 records[16];extern u32 mark,step,rngCalls;
extern const u32 *row;extern const u32 vectors[][35];extern const u32 vectorCount;
u32 func_1509EFF0(s32,s32*);u16 func_10010F30();s32 func_1000F568(s32,u32);
void fail(void);u32 observe(u32,u32,u32,u32,u32,u32,u32,u32);
typedef char widths[(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(s16)==2&&sizeof(u8)==1)?1:-1];
'''
P=r'''#include "native-v12c.h"
u32 observe(u32 target,u32 a,u32 b,u32 c,u32 d,u32 e,u32 f,u32 g){
 u32 i,v[7];v[0]=a;v[1]=b;v[2]=c;v[3]=d;v[4]=e;v[5]=f;v[6]=g;
 if(step++||target!=row[13])fail();for(i=0;i<row[14];i++)if(v[i]!=row[15+i])fail();
 mark^=target^row[2];if(row[4]&1){for(i=0;i<8;i++){u32 x=0xC5000000+i+row[2];__builtin_memcpy(records+i,&x,4);}i=0x80000000^row[2];__builtin_memcpy(&D_800D3840,&i,4);}
 return row[3];
}
s32 func_1000F568(s32 first,u32 span){if(row[13]!=0x1509F5A8||rngCalls++||(u32)first!=row[15]||span!=((row[16]-row[15]+1)&255))fail();return (s32)row[34];}
u16 func_10010F30(sound,volume,pan,pitch,flags)
s32 sound;u16 volume;u8 pan; s16 pitch;u8 flags;
{u32 a,b,c,d;
 if(flags)fail();
 if(row[13]==0x1509F6B0){a=row[15];b=row[16];c=row[18];d=row[17];if(rngCalls)fail();}
 else if(row[13]==0x1509F5A8){a=row[34];b=row[17];c=64;d=0;if(rngCalls!=1)fail();}
 else{fail();a=b=c=d=0;}
 if((u32)sound!=a||volume!=b||pan!=c||(u32)(s32)pitch!=d)fail();
 observe(row[13],row[15],row[16],row[17],row[18],0,0,0);return (u16)row[3];
}
'''
D=r'''#include "native-v12c.h"
s32 D_800D3840; s32 records[16];u32 mark,step,rngCalls;const u32*row;
void fail(void){__asm__ volatile("int $0x80"::"a"(1),"b"(1));__builtin_unreachable();}
typedef u32(*Root)(s32,s32*);static Root volatile indirect=func_1509EFF0;
static int run(void){u32 n,route,i,result,mode;
 for(n=0;n<vectorCount;n++){row=vectors[n];for(route=0;route<2;route++){
 __builtin_memcpy(&D_800D3840,row,4);for(i=0;i<8;i++)__builtin_memcpy(records+i,row+5+i,4);
 for(i=8;i<16;i++)records[i]=(s32)(0xABCD0000+i);mark=row[32];step=0;rngCalls=0;
 if(route)result=indirect((s32)row[1],records);else result=func_1509EFF0((s32)row[1],records);
 if(result!=row[22]||step!=(row[13]!=0))return 91;
 __builtin_memcpy(&mode,&D_800D3840,4);if(mode!=row[23]||mark!=row[33])return 92;
 for(i=0;i<8;i++){u32 v;__builtin_memcpy(&v,records+i,4);if(v!=row[24+i])return 93;}
 for(i=8;i<16;i++)if((u32)records[i]!=0xABCD0000+i)return 94;
 }}return 0;}
'''
NARROWS={0x1509F354:{5:16},0x1509F47C:{4:16},0x1509F4E8:{2:116},0x1509F5A8:{2:116},0x1509F5F4:{0:116,3:16},0x1509F6B0:{1:116,2:16,3:108},0x1509F6E8:{2:116}}
def logical(t,a):
    a=list(a)
    for i,n in NARROWS.get(t,{}).items():a[i]=U(((a[i]&65535)^32768)-32768)if n==16 else a[i]&((1<<(n-100))-1)
    return a
def main():
    dest=O/'native-v12c.json';assert not dest.exists();text=(O/'selected-v10.c').read_text();lo,hi=function_span(text,FN);root='#include <ultra64.h>\n'+text[text.index('extern s32 D_800D3840;'):text.index('/* These promoted')]+text[lo:hi]
    # Keep the original narrow K&R definitions in a distinct translation unit.
    wrappers='#include "native-v12c.h"\n';providers=P
    for name in ('func_1509F5A8','func_1509F6B0'):
        a,b=definition(text,name);wrappers+=text[a:b]+'\n'
    for name in ('func_1509F354','func_1509F47C','func_1509F4E8','func_1509F5F4','func_1509F6E8'):
        a,b=definition(text,name);signature=text[a:text.index('{',a)];params=signature[signature.index('(')+1:signature.index(')')].replace('\n','').split(',');args=[p.strip()for p in params]
        target=int(name[5:],16);call='observe(0x%X,%s)'%(target,','.join('(u32)'+p for p in args)+',0'*(7-len(args)))
        providers+=signature+'{'+('return '+call+';'if not signature.startswith('void')else call+';')+'}\n'
    providers+='void func_15103C14(a,b,c,d,e)\nu32 a;s32 b;u32 c;s32 d;s32 e;\n{observe(0x15103C14,a,b,c,d,e,0,0);}\n'
    (O/'native-v12c.h').write_text(H);(O/'native-v12c-root.c').write_text(root);(O/'native-v12c-wrappers.c').write_text(wrappers);(O/'native-v12c-providers.c').write_text(providers);(O/'native-v12c-driver.c').write_text(D.replace('static int run(void)','__attribute__((used,noinline)) static int run(void)')+ALIGNED_START)
    rows=[];ws=programs()
    for original in cases():
        if original.alias:continue
        c=replace(original,mutation=original.mutation&1);m=check(ws[1],c);expected,calls,result=reference(m.initial,c)
        t,a=calls[0]if calls else(0,());v=logical(t,a);values=[read(m.initial,MODE),arguments(c)[0],c.seed,response(c,t),c.mutation]+[read(m.initial,record(c)+4*i)for i in range(8)]+[t,len(a)]+v+[0]*(7-len(v))+[result,read(expected,MODE)]+[read(expected,record(c)+4*i)for i in range(8)]+[read(m.initial,MARK),read(expected,MARK),U(0x90000000+c.seed)]
        assert len(values)==35;rows.append(values)
    vectors='#include "native-v12c.h"\nconst u32 vectorCount=%d;\nconst u32 vectors[][35]={\n'%len(rows)+',\n'.join('{'+','.join('0x%Xu'%U(v)for v in row)+'}'for row in rows)+'\n};\n'
    (O/'native-v12c-vectors.c').write_text(vectors);results=[]
    controls={
      'wrong_tag':('result << 16','result << 15'),
      'wrong_mode':('D_800D3840 == 1','D_800D3840 == 2'),
      'swap_case_ordinals':('            case 1:','            case 6:'),
      'wrong_mode_threshold':('D_800D3840 >= 7','D_800D3840 >= 8'),
      'wrong_pitch':('pitch = 0;','pitch = 1;'),
      'wrong_mask':('record[5] & 0xFFF','record[5] & 0x7FF'),
      'wrong_fixed_result':('return 0x7000;','return 0x6000;'),
      'omit_handle':('result = func_1509F6B0(sound, 0x7FFF, 0, 0x40);','func_1509F6B0(sound, 0x7FFF, 0, 0x40); result = 0;')}
    for profile in ('-O0','-O2','-O3'):
        flags=native_command(profile);flags+=['-fstrict-aliasing','-Werror=lto-type-mismatch']+(['-flto']if profile!='-O0'else[])
        for label,changes in [('positive',None)]+list(controls.items()):
            selected=O/'native-v12c-root.c'
            if changes:
                a,b=changes;assert a in root,label;selected=O/('native-v12c-'+label+'.c');selected.write_text(root.replace(a,b))
            exe=O/('native-v12c-'+profile[1:]+'-'+label+'.exe');cmd=flags+[str(selected),str(O/'native-v12c-wrappers.c'),str(O/'native-v12c-providers.c'),str(O/'native-v12c-driver.c'),str(O/'native-v12c-vectors.c'),'-o',str(exe)]
            q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(exe.stem+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            p=subprocess.run([str(exe)],capture_output=True,timeout=20);assert (p.returncode==0)==(label=='positive'),(label,p.returncode);results.append(dict(profile=profile,label=label,exit_code=p.returncode))
    report=dict(passed=True,vectors=len(rows),native_positive_entries=len(rows)*6,profiles=['O0','O2-LTO','O3-LTO'],SDK32=True,translation_units=5,strict_aliasing_UBSan_LTO_type_checks=True,actual_two_handle_wrappers_executed=True,independent_guest_checked_vectors=True,source_negatives=len(controls),effective_control_runs=len(controls)*3,public_memory_and_canaries_checked=True,guest_only_home_mutations_and_global_alias_excluded=True,results=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='results'}),flush=True)
if __name__=='__main__':main()
