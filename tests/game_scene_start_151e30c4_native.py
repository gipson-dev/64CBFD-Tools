from tools.experiments import game_scene_start_151e30c4_packet as target_packet
"""Actual SDK32 C, little-endian representation stores, and opaque-provider ABI."""
import json,subprocess
from tools.tests import game_scene_start_151e30c4_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
O=g.O;R=g.R
def main():
 target_packet.prepare()
 root=O/'replay-native';root.mkdir(exist_ok=True);live=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(O/'qualified-source.c').read_text();start=live.index('void func_151E30C4(');body=live[start:live.index('\n/* Reset scene flags',start)].rstrip()+'\n';assert body==(O/'qualified-body.c').read_text();source=(O/'types.c').read_text()+body
 names=list(g.WIDTHS);types={n:'u8'for n in names};types.update({n:'s8'for n in('D_80087260','D_8008FD8C','D_8008FD90','D_8008FF00','D_8008FDA8')});types.update(D_8008FDAC='s16',D_8008FDBC='s16',D_8008FD94='s32',D_800BE9F4='s32',D_800BE3E4='s32',D_800E9D00='u32')
 fields=[];rows=[];definitions='\n'.join(types[n]+' '+n+('[5]'if n=='D_80087270'else'')+';'for n in names)
 def num(v):return'0x%xu'%(v&0xffffffff)
 def pack(xs):return'{'+','.join(map(num,xs))+'}'
 for c in g.cases():
  if c.private or c.connected:continue
  mem=g.fixture(c,endian='little');want,calls=g.reference(mem,c,endian='little')
  values=lambda m:[int.from_bytes(bytes(m[g.S[n]+i]for i in range(g.WIDTHS[n])),'little')for n in names]
  flat=[]
  for t,a in calls:
   args=a[:1]if t==g.LOAD else a[:2]if t==g.QUERY else a;flat.extend([t,len(args),*args,*[0]*(5-len(args))])
  rows.append('{'+pack((c.resource,c.parameter,c.scene,c.channel,c.mutation))+','+pack(values(mem))+','+pack(values(want))+','+str(len(calls))+','+pack(flat+[0]*(91-len(flat)))+'}')
 init='\n'.join((n+'[0]'if n=='D_80087270'else n)+' = ('+types[n]+')r->initial['+str(i)+'];'for i,n in enumerate(names))
 checks='\n'.join('if ((u32)('+('D_80087270[0]'if n=='D_80087270'else n)+') & '+num((1<<(8*g.WIDTHS[n]))-1)+'u) {}'for n in [])
 checks='\n'.join('if (((u32)('+('D_80087270[0]'if n=='D_80087270'else n)+') & '+num((1<<(8*g.WIDTHS[n]))-1)+') != r->expected['+str(i)+']) return failure(row,'+str(100+i)+',(u32)'+('D_80087270[0]'if n=='D_80087270'else n)+',r->expected['+str(i)+']);'for i,n in enumerate(names))
 text=r'''SOURCE
_Static_assert(sizeof(void*)==4&&sizeof(long)==4,"SDK32 ABI");
DEFINITIONS
struct Row {u32 config[5],initial[24],expected[24],count,calls[91];};
static struct Row const rows[]={ROWS};static struct Row const*r;static u32 actual[91],count,ordinal,error;
static void record(u32 t,u32 argc,u32 a,u32 b,u32 c,u32 d,u32 e){u32 i=count++*7;actual[i]=t;actual[i+1]=argc;actual[i+2]=a;actual[i+3]=b;actual[i+4]=c;actual[i+5]=d;actual[i+6]=e;ordinal++;}
s32 func_1509CF28(s32 a,u32*out){record(0x1509cf28,1,a,0,0,0,0);*out=0x12345678;if(r->config[4]&1){D_8008FF00=127;D_8008FF04=129;}return 0;}
s32 func_1509D08C(s32 a,s32 b,s32*c,s32*d){record(0x1509d08c,2,a,b,0,0,0);if(c==d||!c||!d)error=1;*c=(s32)r->config[0];*d=(s32)r->config[1];if(r->config[4]&2)D_8008FDB4=2;return 0;}
void func_1509D054(void){record(0x1509d054,0,0,0,0,0,0);}
void func_15017790(void){record(0x15017790,0,0,0,0,0,0);}
void func_1509CC94(s32 a){record(0x1509cc94,1,a,0,0,0,0);}
void func_1509CDDC(s32 a){record(0x1509cddc,1,a,0,0,0,0);}
u16 func_1509CA30(s32 a){record(0x1509ca30,1,a,0,0,0,0);return r->config[2];}
void func_15085710(s16 a,s32 b,s32 c){record(0x15085710,3,a,b,c,0,0);}
s32 func_1509CA50(s32 a){record(0x1509ca50,1,a,0,0,0,0);return r->config[3]+((r->config[4]&8)?ordinal&1:0);}
void func_151E7EF8(void){record(0x151e7ef8,0,0,0,0,0,0);if(r->config[4]&4)D_800BE9F4=(s32)0x87654321;}
void func_1501C730(s32 a,s32 b,s32 c,s32 d,s32 e){record(0x1501c730,5,a,b,c,d,e);}
static int failure(u32 row,u32 field,u32 got,u32 want){u32 v[]={row,field,got,want};int answer;__asm__ volatile("int $0x80":"=a"(answer):"0"(4),"b"(1),"c"(v),"d"(sizeof(v)):"memory");return 1;}
static int run(void){u32 row,i;for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){r=&rows[row];count=ordinal=error=0;for(i=0;i<91;i++)actual[i]=0;for(i=1;i<5;i++)D_80087270[i]=0xa5;INIT
func_151E30C4();if(error||count!=r->count)return failure(row,90,count,r->count);for(i=0;i<91;i++)if(actual[i]!=r->calls[i])return failure(row,i,actual[i],r->calls[i]);CHECKS
for(i=1;i<5;i++)if(D_80087270[i]!=0xa5)return 2;}return 0;}
void __attribute__((force_align_arg_pointer))_start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status));__builtin_unreachable();}
'''.replace('SOURCE',source).replace('DEFINITIONS',definitions).replace('ROWS',',\n'.join(rows)).replace('INIT',init).replace('CHECKS',checks)
 def run(src,label,opt):
  p=root/(label+'.c');p.write_text(src);exe=root/label;result=subprocess.run(native_command(opt)+['-fno-inline','-fstrict-aliasing',str(p),'-o',str(exe)],cwd=R,capture_output=True,text=True);(root/(label+'-compile.txt')).write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr[-3000:];return subprocess.run([str(exe)],capture_output=True,timeout=20)
 for opt in('-O0','-O2','-O3'):
  result=run(text,'sdk32'+opt,opt);assert(result.returncode,result.stdout,result.stderr)==(0,b'',b''),(opt,result.returncode,result.stdout.hex(),result.stderr)
 controls={'wrong-event':('func_15085710(0, 9, parameter)','func_15085710(0, 8, parameter)'),'missing-mode-override':('D_8008FDB4 == 2','D_8008FDB4 == 3'),'wrong-sentinel':('D_8008FDA8 = -1','D_8008FDA8 = 0'),'wrong-flag-mask':('D_800E9D00 & 0x200','D_800E9D00 & 0x100'),'word-store-clobber':('*(s8 *)&D_8008FD94 = 1','D_8008FD94 = 1'),'stale-channel-call':('func_1509CA50(resource), 0, 1','D_800DD2C0, 0, 1')}
 for label,(a,b)in controls.items():
  assert a in body;result=run(text.replace(source,source.replace(a,b)),label,'-O2');assert result.returncode==1,(label,result.returncode,result.stdout.hex())
 q=dict(cases_per_profile=len(rows),executions=3*len(rows),profiles=['-O0','-O2','-O3'],SDK32_actual_qualified_body=True,strict_aliasing_no_inline_UBSan=True,all24_global_widths_and_call_packets=True,little_endian_first_byte_and_other_three_preserved=True,all_array_canaries_unchanged=True,live_provider_global_mutations=True,private_stack_mutations_not_native_claim=True,providers_bounded_opaque=True,effective_controls=list(controls),source_installed=target_packet.installed(),matching_credit=0);(O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
