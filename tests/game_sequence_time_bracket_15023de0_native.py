"""Typed native32 bracketing scan, endian conversion and separate twelve-word ABI."""
import json,struct
from tools.experiments import game_sequence_time_bracket_15023de0_match as p
from tools.tests import game_sequence_time_bracket_15023de0_semantics as g
from tools.tests import game_sequence_time_bracket_15023de0_sdk as sdk
from tools.tests.test_game_projected_packet_draw import native_command
SIZE=72+65*8
PROBE=sdk.PROTO+'''void invoke_bracket(SequenceSearchRecord50D80**a,SequenceSearchRecord50D80**b,s32*c,s32*d,s32 e,s32 f,s32 h,s32 i,s32 j,s32 k,s32 l,s32 m){func_15023DE0(a,b,c,d,e,f,h,i,j,k,l,m);}\n'''
DRIVER=r'''
SequenceSearchRecord50D80 *D_800C3688[2][30];u16 *D_800C35D8[2];s32 D_800C3640[2],D_800C35B0[2];
static SequenceSearchRecord50D80 records[65];static u16 counts[30];
extern const u8 fixture_data[],fixture_end[];
void invoke_bracket(SequenceSearchRecord50D80**,SequenceSearchRecord50D80**,s32*,s32*,s32,s32,s32,s32,s32,s32,s32,s32);
static u32 be32(const u8*p){return ((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static s16 half(const u8*p){return (s16)(((u16)p[0]<<8)|p[1]);}
static s32 fail(u32 index,u32 reason){u32 msg[2];msg[0]=index;msg[1]=reason;__asm__ volatile("int $0x80"::"a"(4),"b"(2),"c"(msg),"d"(8):"memory");return (s32)reason;}
static u32 normalize(SequenceSearchRecord50D80*p){if(!p)return 0xffffffffU;if(p==(void*)1)return 0xfffffffeU;return ((u32)p-(u32)records)/8;}
s32 run_cases(void){const u8*row=fixture_data;u32 n=0,i,slot,index,optional;SequenceSearchRecord50D80 *before,*after;s32 before_time,after_time;
 if(((u32)fixture_end-(u32)fixture_data)%592)return 9;
 while(row<fixture_end){slot=be32(row);index=be32(row+4);optional=be32(row+44);
  for(i=0;i<65;i++){const u8*r=row+72+i*8;records[i].tag=(s8)r[0];records[i].delta=r[1];records[i].value=half(r+2);records[i].filter4=(s8)r[4];records[i].filter5=(s8)r[5];records[i].mode=half(r+6);}
  for(i=0;i<30;i++){D_800C3688[0][i]=(void*)0;D_800C3688[1][i]=(void*)0;counts[i]=0;}
  D_800C35D8[0]=counts;D_800C35D8[1]=counts;D_800C3640[0]=-100;D_800C3640[1]=-12445;D_800C35B0[0]=(s32)be32(row+20);D_800C35B0[1]=(s32)be32(row+20);counts[index]=(u16)be32(row+8);
  D_800C3688[slot][index]=be32(row+48)?records:(void*)0;before=(void*)1;after=(void*)1;before_time=0x13579bdf;after_time=0x13579bdf;
  invoke_bracket((optional&1)?(void*)0:&before,&after,(optional&2)?(void*)0:&before_time,&after_time,(s32)index,(s32)be32(row+24),(s32)be32(row+28),(s32)be32(row+32),(s32)be32(row+36),(s32)be32(row+40),(s32)be32(row+16),(s32)slot);
  if(normalize(before)!=be32(row+52)||normalize(after)!=be32(row+56))return fail(n,1);
  if((u32)before_time!=be32(row+60)||(u32)after_time!=be32(row+64))return fail(n,2);
  for(i=0;i<65;i++){const u8*r=row+72+i*8;if(records[i].tag!=(s8)r[0]||records[i].delta!=r[1]||records[i].value!=half(r+2)||records[i].filter4!=(s8)r[4]||records[i].filter5!=(s8)r[5]||records[i].mode!=half(r+6))return fail(n,3);}
  if(counts[index]!=(u16)be32(row+8)||D_800C3640[0]!=-100||D_800C3640[1]!=-12445||D_800C35B0[0]!=(s32)be32(row+20)||D_800C35B0[1]!=(s32)be32(row+20)||D_800C3688[slot][index]!=(be32(row+48)?records:(void*)0))return fail(n,4);
  row+=592;n++;
 }return 0;
}
'''
def cases():
 seen=set()
 for c in g.cases():
  if c.alias:continue
  c=g.replace(c,phase=0)
  if c not in seen:seen.add(c);yield c
def fixture_rows():
 corpus=list(cases());chunks=[]
 for c in corpus:
  initial=g.fixture(c);expected,_,_=g.reference(initial,c)
  def normalized(at):
   value=g.read(expected,at);return 0xffffffff if value==0 else (value-g.DATA)//8
  fields=[c.slot,c.index,c.limit,c.pattern,c.time,c.global_time,c.tag,c.check,c.value,c.check4,c.value4,c.optional,c.root,0xfffffffe if c.optional&1 else normalized(g.OUTPUT),normalized(g.OUTPUT+4),0x13579bdf if c.optional&2 else g.read(expected,g.OUTPUT+8),g.read(expected,g.OUTPUT+12),c.seed]
  blob=struct.pack('>18I',*(g.U(x) for x in fields))+bytes(initial[g.DATA+i] for i in range(65*8));assert len(blob)==SIZE;chunks.append(blob)
 path=p.O/'native-fixtures.bin';data=b''.join(chunks)
 if path.exists():assert path.read_bytes()==data
 else:path.write_bytes(data)
 (p.O/'native-case-map.json').write_bytes((json.dumps([vars(c) for c in corpus],indent=2)+'\n').encode());return path,corpus
def assembly(data,label):
 path=p.O/(label+'.S');path.write_bytes(('.section .rodata\n.balign 4\n.globl fixture_data\nfixture_data:\n.incbin "'+data.relative_to(p.R).as_posix()+'"\n.globl fixture_end\nfixture_end:\n.text\n.globl _start\n_start:\n andl $-16,%esp\n call run_cases\n movl %eax,%ebx\n movl $1,%eax\n int $0x80\n.section .note.GNU-stack,"",@progbits\n').encode());return path
def command(opt):return native_command(opt)+['-fstrict-aliasing','-fno-builtin']
def execute(label,body,asm,opt='-O2',negative=False):
 src=p.O/(label+'.c');src.write_bytes((sdk.HEADER+body+PROBE+DRIVER).encode());binary=p.O/label
 q=p.subprocess.run(command(opt)+[str(src),str(asm),'-o',str(binary)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,(label,q.stderr[-3000:])
 q=p.subprocess.run([str(binary)],cwd=p.R,capture_output=True);(p.O/(label+'-run.bin')).write_bytes(q.stdout+q.stderr);assert q.returncode!=0 if negative else q.returncode==0,(label,q.returncode,q.stdout,q.stderr);return dict(label=label,exit=q.returncode)
def main():
 data,corpus=fixture_rows();asm=assembly(data,'native-rows');body=sdk.body();rows=[execute('native-'+opt[1:],body,asm,opt) for opt in ('-O0','-O2','-O3')]
 paths=[]
 for name,text in [('target',sdk.HEADER+body),('probe',sdk.HEADER+PROBE),('driver',sdk.HEADER+DRIVER)]:
  path=p.O/('native-lto-'+name+'.c');path.write_bytes(text.encode());paths.append(str(path))
 q=p.subprocess.run(command('-O3')+['-flto',*paths,str(asm),'-o',str(p.O/'native-lto')],cwd=p.R,capture_output=True,text=True);(p.O/'native-lto-compile.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,q.stderr[-3000:]
 q=p.subprocess.run([str(p.O/'native-lto')],cwd=p.R,capture_output=True);(p.O/'native-lto-run.bin').write_bytes(q.stdout+q.stderr);assert q.returncode==0,(q.returncode,q.stdout,q.stderr)
 controls=[]
 for label,old,new in [('inner_timestamp','inner_time = D_800C35B0[slot];','inner_time = current_time;'),('boundary','current_time >= time','current_time > time'),('flag_domain','check_value == 1','check_value == 2'),('signed_filter','current->filter4 == value4','(u8)current->filter4 == value4'),('timestamp_reset','time = current->value;','time = 0;'),('group_time','time += delta;','time -= delta;'),('initial_time','time = base->value;','time = 0;')]:
  assert old in body;controls.append(execute('native-control-'+label,body.replace(old,new),asm,negative=True))
 bad=p.O/'native-wrong-arity.c';wrong=sdk.ARGS.rsplit(',',1)[0];bad.write_bytes((sdk.HEADER+sdk.PROTO+'void(*wrong)('+wrong+')=func_15023DE0;\n').encode());q=p.subprocess.run(command('-O2')+['-c',str(bad),'-o',str(bad.with_suffix('.o'))],cwd=p.R,capture_output=True,text=True);(p.O/'native-wrong-arity.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode!=0 and 'incompatible' in q.stderr
 report=dict(function=p.FN,cases_per_profile=len(corpus),native_executions=len(corpus)*3,separate_TU_LTO_cases=len(corpus),results=rows,semantic_runtime_controls=controls,typed_records_and_disjoint_outputs=True,strict_aliasing_and_trapping_UBSan=True,twelve_word_function_type_and_void_return=True,explicit_endian_record_fields_and_pointer_results_normalized=True,all65_records_and_globals_unchanged=True,backed_tail_record_provided=True,incompatible_output_aliases_guest_only=True,wrong_arity_rejected=True,original_full_native_caller_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
