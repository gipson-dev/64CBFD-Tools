"""Typed overlapping byte buffers, disjoint counter, native32 UBSan and 3-TU ABI."""
import json,struct
from tools.experiments import game_byte_choice_filter_1507ec38_match as p
from tools.tests import game_byte_choice_filter_1507ec38_guest as g
from tools.tests import game_byte_choice_filter_1507ec38_sdk as sdk
from tools.tests.test_game_projected_packet_draw import native_command
ARENA=0x300;ROW_SIZE=24+2*ARENA
PROBE=sdk.PROTO+'''s32 invoke_choice(u8 *input,s32 n,u8 *output,s32 *count,u8 *keys){return func_1507EC38(input,n,output,count,keys);}\n'''
DRIVER=r'''
extern const u8 fixture_data[],fixture_end[];
s32 invoke_choice(u8*,s32,u8*,s32*,u8*);
static u32 be32(const u8 *p){return ((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|(u32)p[3];}
static s32 failure(u32 row,u32 reason){u32 info[2];info[0]=row;info[1]=reason;__asm__ volatile("int $0x80"::"a"(4),"b"(2),"c"(info),"d"(8):"memory");return (s32)reason;}
s32 run_cases(void){
 const u8 *row=fixture_data;u32 start=(u32)fixture_data,end=(u32)fixture_end,index=0,i;
 u8 arena[768];s32 count,result;
 if(end<start||(end-start)%1560)return 4;
 while((u32)row<end){
  for(i=0;i<768;i++)arena[i]=row[24+i];
  count=0x11223344;
  result=invoke_choice(arena+be32(row),(s32)be32(row+4),arena+be32(row+8),&count,arena+be32(row+12));
  if((u32)result!=be32(row+16))return failure(index,1);
  if((u32)count!=be32(row+20))return failure(index,2);
  for(i=0;i<768;i++)if(arena[i]!=row[24+768+i])return failure(index,3);
  row+=1560;index++;
 }
 return 0;
}
'''
def corpus():return [c for c in g.corpus() if c.alias<10 and c.phase==0]
def fixture_rows():
 cases=corpus();chunks=[]
 for c in cases:
  initial=g.fixture(c);expected,result,_,_=g.reference(initial,c);a,b,k,n=g.addresses(c);assert n==g.COUNT
  assert all(0<=v-g.BASE<ARENA for v in (a,b,k))
  row=struct.pack('>6I',a-g.BASE,g.U(c.length),b-g.BASE,k-g.BASE,result,g.read(expected,n,4))+bytes(initial[g.BASE+i] for i in range(ARENA))+bytes(expected[g.BASE+i] for i in range(ARENA));assert len(row)==ROW_SIZE;chunks.append(row)
 data=b''.join(chunks);path=p.O/'native-fixtures.bin'
 if path.exists():assert path.read_bytes()==data
 else:path.write_bytes(data)
 (p.O/'native-case-map.json').write_bytes((json.dumps([vars(c) for c in cases],indent=2)+'\n').encode());return path,cases
def assembly(path,label,offset=None):
 source=p.O/(label+'.S');inc='.incbin "'+path.relative_to(p.R).as_posix()+'"'+('' if offset is None else ', '+str(offset)+', '+str(ROW_SIZE))
 source.write_bytes(('.section .rodata\n.balign 4\n.globl fixture_data\nfixture_data:\n'+inc+'\n.globl fixture_end\nfixture_end:\n.text\n.globl _start\n_start:\n andl $-16,%esp\n call run_cases\n movl %eax,%ebx\n movl $1,%eax\n int $0x80\n.section .note.GNU-stack,"",@progbits\n').encode());return source
def command(profile):return native_command(profile)+['-fstrict-aliasing','-fno-builtin']
def execute(label,text,asm,profile='-O2',extras=(),must_fail=False,cases=1):
 src=p.O/(label+'.c');binary=p.O/label;src.write_bytes(text.encode());q=p.subprocess.run(command(profile)+list(extras)+[str(src),str(asm),'-o',str(binary)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,(label,q.stderr[-3000:])
 run=p.subprocess.run([str(binary)],cwd=p.R,capture_output=True);(p.O/(label+'-run.bin')).write_bytes(run.stdout+run.stderr)
 assert run.returncode!=0 if must_fail else run.returncode==0,(label,run.returncode,run.stdout,run.stderr)
 return dict(label=label,cases=cases,exit_code=run.returncode)
def main():
 data,cases=fixture_rows();asm=assembly(data,'native-rows');body=sdk.body();text=sdk.HEADER+body+PROBE+DRIVER
 rows=[execute('native-'+opt[1:],text,asm,opt,cases=len(cases)) for opt in ('-O0','-O2','-O3')]
 modules=[]
 for name,source in [('target',sdk.HEADER+body),('probe',sdk.HEADER+PROBE),('driver',sdk.HEADER+DRIVER)]:
  path=p.O/('native-lto-'+name+'.c');path.write_bytes(source.encode());modules.append(str(path))
 q=p.subprocess.run(command('-O3')+['-flto',*modules,str(asm),'-o',str(p.O/'native-lto')],cwd=p.R,capture_output=True,text=True);(p.O/'native-lto-compile.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,q.stderr
 q=p.subprocess.run([str(p.O/'native-lto')],cwd=p.R,capture_output=True);(p.O/'native-lto-run.bin').write_bytes(q.stdout+q.stderr);assert q.returncode==0,(q.returncode,q.stderr)
 controls=[]
 specs=[('fifth_key','scan != 5','scan != 4',g.Case(4,1,5)),('zero_default_return','s32 result = 0;','s32 result = 1;',g.Case(0,0,0)),('half_count','fallback_count >> 1','fallback_count >> 2',g.Case(4,1,5)),('reverse_key','fallback[fallback_count - 1]','fallback[0]',g.Case(4,1,5)),('duplicate_filter','output[scan] == input[index]','output[scan] != input[index]',g.Case(6,0,7))]
 for label,old,new,c in specs:
  assert body.count(old)==1;index=cases.index(c);single=assembly(data,'native-control-'+label,index*ROW_SIZE);controls.append(execute('native-control-'+label,sdk.HEADER+body.replace(old,new)+PROBE+DRIVER,single,must_fail=True))
 wrong=p.O/'native-wrong-arity.c';wrong.write_bytes((sdk.HEADER+sdk.PROTO+'typedef s32(*Wrong)(u8*,s32,u8*,s32*);\nWrong incompatible = func_1507EC38;\n').encode());q=p.subprocess.run(command('-O2')+['-c',str(wrong),'-o',str(wrong.with_suffix('.o'))],cwd=p.R,capture_output=True,text=True);(p.O/'native-wrong-arity-compile.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode!=0 and 'incompatible' in q.stderr
 report=dict(function=p.FN,cases_per_profile=len(cases),native_executions=3*len(cases),separate_TU_LTO_cases=len(cases),strict_aliasing_and_trapping_UBSan=True,typed_byte_buffer_aliases=True,counter_disjoint_and_guest_only_counter_aliases=True,explicit_BE_counter_and_header_normalization=True,source_five_word_signature_and_three_TU_call=True,wrong_arity_rejected=True,semantic_runtime_controls=controls,results=rows,fixture_bytes=data.stat().st_size,source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
