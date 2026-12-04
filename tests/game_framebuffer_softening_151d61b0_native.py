"""Typed native32 framebuffer: explicit endian pixels, full guards, separate ABI TU."""
import json,struct
from dataclasses import replace
from tools.experiments import game_framebuffer_softening_151d61b0_match as p
from tools.tests import game_framebuffer_softening_151d61b0_semantics as g
from tools.tests import game_framebuffer_softening_151d61b0_sdk as sdk
from tools.tests.test_game_projected_packet_draw import native_command
COUNT=g.CAPACITY+32;SIZE=16+4*COUNT
PROBE=sdk.PROTO+'s32 invoke_soften(s32 address){return func_151D61B0(address);}\n'
DRIVER=r'''
s32 D_800BE620,D_800BE624;
static u16 storage[1056];
extern const u8 fixture_data[],fixture_end[];
s32 invoke_soften(s32);
static u32 be32(const u8*p){return ((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static u16 be16(const u8*p){return (u16)(((u16)p[0]<<8)|p[1]);}
static s32 fail(u32 index,u32 reason){u32 msg[2];msg[0]=index;msg[1]=reason;__asm__ volatile("int $0x80"::"a"(4),"b"(2),"c"(msg),"d"(8):"memory");return (s32)reason;}
s32 run_cases(void){const u8*row=fixture_data;u32 n=0,i; s32 value;
 if(((u32)fixture_end-(u32)fixture_data)%4240)return 9;
 while(row<fixture_end){
  D_800BE620=(s32)be32(row);D_800BE624=(s32)be32(row+4);
  for(i=0;i<1056;i++)storage[i]=be16(row+16+2*i);
  value=invoke_soften(be32(row+8)?0:(s32)(u32)(storage+16));
  if((u32)value!=be32(row+12))return fail(n,1);
  for(i=0;i<1056;i++)if(storage[i]!=be16(row+2128+2*i))return fail(n,2);
  if((u32)D_800BE620!=be32(row)||(u32)D_800BE624!=be32(row+4))return fail(n,3);
  row+=4240;n++;
 }return 0;
}
'''
def fixture_rows():
 corpus=[];seen=set();chunks=[]
 for c in g.cases():
  if c.alias not in (0,5) or c.height>0 and c.width<0:continue
  c=replace(c,phase=0)
  if c in seen:continue
  seen.add(c);corpus.append(c);initial=g.fixture(c)
  regs=[0]*32;expected,value,_,_=g.reference(initial,c,regs)
  data=struct.pack('>4I',g.U(c.width),g.U(c.height),int(c.alias==5),value)
  data+=bytes(initial[g.DATA-32+i] for i in range(2*COUNT))
  data+=bytes(expected[g.DATA-32+i] for i in range(2*COUNT))
  assert len(data)==SIZE;chunks.append(data)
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
 for label,old,new in [('return','return width;','return 0;'),('alpha','| 1;','| 0;'),('left_feedback','left = center;','left = current[0];'),('green_mask','green & 62','green & 60'),('height','y < height','(u32)y < (u32)height'),('loop_bound','x < width - 1','x < width - 2')]:
  assert old in body;controls.append(execute('native-control-'+label,body.replace(old,new),asm,negative=True))
 bad=p.O/'native-wrong-arity.c';bad.write_bytes((sdk.HEADER+sdk.PROTO+'s32(*wrong)(s32,s32)=func_151D61B0;\n').encode());q=p.subprocess.run(command('-O2')+['-c',str(bad),'-o',str(bad.with_suffix('.o'))],cwd=p.R,capture_output=True,text=True);(p.O/'native-wrong-arity.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode!=0 and 'incompatible' in q.stderr
 report=dict(function=p.FN,cases_per_profile=len(corpus),native_executions=len(corpus)*3,separate_TU_LTO_cases=len(corpus),results=rows,semantic_runtime_controls=controls,typed_u16_pixels_and_disjoint_signed_globals=True,strict_aliasing_and_trapping_UBSan=True,one_word_integer_address_ABI_and_full32bit_return=True,explicit_endian_input_expected_full_array=True,all1056_pixels_including_front_back_guards_checked=True,backed_trailing_pixel_provided=True,global_stack_saved_slot_aliases_guest_only=True,negative_width_positive_height_excluded_from_native=True,nonpositive_height_null_and_full_signed_width_domain_sampled=True,wrong_arity_rejected=True,original_full_native_caller_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
