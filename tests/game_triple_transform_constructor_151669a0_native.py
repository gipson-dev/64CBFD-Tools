from tools.experiments import game_triple_transform_constructor_151669a0_packet as target_packet
"""Actual SDK32 C, independent ordered provider vectors and full region digests."""
from dataclasses import replace
import json,subprocess
from tools.tests import game_triple_transform_constructor_151669a0_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
O=g.O;R=g.R
def digest(mem,base,size,words=(),halves=()):
 data=bytearray(mem[base+i]for i in range(size))
 for off in words:data[off:off+4]=g.read(mem,base+off).to_bytes(4,'little')
 for off in halves:data[off:off+2]=g.read(mem,base+off,2).to_bytes(2,'little')
 h=2166136261
 for b in data:h=((h^b)*16777619)&0xFFFFFFFF
 return h
def main():
 target_packet.prepare()
 root=O/'replay-native';root.mkdir(exist_ok=True)
 live=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(O/'qualified-source.c').read_text();start=live.index('void func_151669A0(');body=live[start:live.index('\n\n\ns32 func_15166B50',start)].rstrip()+'\n';assert body==(O/'qualified-body.c').read_text();source=(O/'types.c').read_text()+'\n'+body.replace('func_151669A0(','subject(')
 cases=list(dict.fromkeys(replace(c,rm=0)for c in g.cases()if not(c.alias or c.private)and c.scale&0x7F800000!=0x7F800000))
 cases.extend([g.Case(x=g.NODE,scale=g.NODE),g.Case(x=0x7FFFFFFF,y=0x80000000,z=16777217,scale=0x3F800000)])
 rows=[];original=g.streams()[0];values=lambda xs:'{'+','.join('0x%xu'%(v&0xFFFFFFFF)for v in xs)+'}'
 for c in cases:
  machine=g.check(original,c);mem,resource,calls,observations,fp,csr=g.reference(machine.initial,c)
  inp=(c.x,c.y,c.z,c.scale,c.selector,c.category,c.success,c.pattern,c.mutation,c.seed)
  words=tuple(range(0x10,0xD0,4))+(0xD8,)if c.success else();halves=(0xD2,0xD4,0xD6)if c.success else()
  hashes=(digest(mem,g.NODE,0xE0,words,halves),digest(mem,g.ORIGIN,12,(0,4,8)if c.success else()))
  events=['{'+str(list(g.COUNTS).index(t))+','+values(a)+'}'for t,a in calls]
  assert len(events)<=9
  rows.append('{'+values(inp)+','+values(hashes)+','+str(len(calls))+',{'+','.join(events)+'}}')
 text=r'''SOURCE
typedef union{u32 u;f32 f;}Bits;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(f32)==4&&sizeof(Mtx)==64,"SDK32");
typedef struct{u8 header[0x10];Mtx matrix[3];u8 countdown,padD1;s16 x,y,z;f32 scale;u32 tailDC;}Layout;
_Static_assert(__builtin_offsetof(Layout,matrix)==0x10&&__builtin_offsetof(Layout,countdown)==0xd0&&__builtin_offsetof(Layout,x)==0xd2&&__builtin_offsetof(Layout,scale)==0xd8&&sizeof(Layout)==0xe0,"resource layout");
struct Event{u32 target,args[10];};
static struct Row{u32 in[10],hash[2],count;struct Event events[9];}const rows[]={ROWS};
static u8*node;static u32 origin[3];static struct Row const*current;static u32 bad,calls,rngCalls;
static u32 ub(f32 f){Bits b;b.f=f;return b.u;}
static f32 fl(u32 u){Bits b;b.u=u;return b.f;}
static u32 randomWord(u32 number){u32 p=current->in[7],seed=current->in[9];static u32 const words[3][4]={{0,0,0,0},{127,63,63,63},{0xffffffff,0x80000000,0x7fffffff,0xdeadbeef}};return p<3?words[p][number-1]:number==1?seed:number==2?seed*3+1:number==3?seed*5+2:seed*7+3;}
static void wr(u8*p,u32 v){u32 i;for(i=0;i<4;i++)p[i]=(u8)(v>>(8*i));}
static void event(u32 target,u32 const*a){static u32 const counts[]={6,0,10,7,3};u32 i;if(calls>=current->count){bad=1;return;}if(target!=current->events[calls].target)bad=1;for(i=0;i<counts[target];i++){u32 expected=current->events[calls].args[i];if((target==2||target==3)&&i==0)expected=(u32)node+expected-0x80000u;if(a[i]!=expected)bad=1;}calls++;}
void*func_15167A68(s32 kind,s32 category,s32 size,s32 mode,u8 selector,u8 one){u32 a[]={kind,category,size,mode,selector,one};event(0,a);return current->in[6]?node:0;}
s32 func_150ADA20(void){u32 value;event(1,0);rngCalls++;if(rngCalls>4){bad=1;return 0;}value=randomWord(rngCalls);if(current->in[8]){wr(node+0xd8,0x40000000);node[0xd0]^=0xa5;}return(s32)value;}
static void matrix(u32 kind,u32 const*a){u32 h=2166136261,i;event(kind,a);h=(h^kind)*16777619u;for(i=1;i<(kind==2?10u:7u);i++)h=(h^a[i])*16777619u;for(i=0;i<16;i++)wr((u8*)a[0]+4*i,h^(i*0x1020304u));if(current->in[8])wr(node+0xd8,0xbf800000);}
void func_15043D90(Mtx*m,f32 a,f32 b,f32 c,f32 d,f32 e,f32 f,f32 x,f32 y,f32 z){u32 v[]={(u32)m,ub(a),ub(b),ub(c),ub(d),ub(e),ub(f),ub(x),ub(y),ub(z)};matrix(2,v);}
void func_15043E68(Mtx*m,f32 a,f32 b,f32 c,f32 x,f32 y,f32 z){u32 v[]={(u32)m,ub(a),ub(b),ub(c),ub(x),ub(y),ub(z)};matrix(3,v);}
void func_1517E05C(s32 x,s32 y,s32 z){u32 v[]={x,y,z};event(4,v);origin[0]=x;origin[1]=y;origin[2]=z;}
static void fill(u8*p,u32 n,u32 bias){u32 i;for(i=0;i<n;i++)p[i]=(u8)((i+bias)*29+current->in[9]*11+90);}
static u32 hash(u8 const*p,u32 n){u32 i,h=2166136261;for(i=0;i<n;i++)h=(h^p[i])*16777619u;return h;}
static int run(void){u32 row;struct{u32 addr,size,prot,flags,fd,offset;}mapping={0,4096,3,0x22,0xffffffff,0};u32 allocation;__asm__ volatile("int $0x80":"=a"(allocation):"0"(90),"b"(&mapping):"memory");if(allocation>=0xfffff000u)return 31;node=(u8*)allocation;
 for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){
 current=&rows[row];bad=calls=rngCalls=0;fill(node,0xe0,16);fill((u8*)origin,12,4);
 subject((s32)current->in[0],(s32)current->in[1],(s32)current->in[2],fl(current->in[3]),(u8)current->in[4],(s32)current->in[5]);
 if(bad||calls!=current->count||rngCalls!=(current->in[6]?4u:0u))return 1;
 if(hash(node,0xe0)!=current->hash[0]||hash((u8*)origin,12)!=current->hash[1])return 1;
 }return 0;}
void __attribute__((force_align_arg_pointer))_start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status));__builtin_unreachable();}
'''.replace('SOURCE',source).replace('ROWS',',\n'.join(rows))
 def run(src,label,opt):
  path=root/(label+'.c');path.write_text(src);exe=root/label
  p=subprocess.run(native_command(opt)+['-fno-inline','-fstrict-aliasing',str(path),'-o',str(exe)],cwd=R,capture_output=True,text=True);(root/(label+'-compile.txt')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr[-3000:]
  return subprocess.run([str(exe)],capture_output=True,timeout=20)
 profiles={}
 for opt in ('-O0','-O2','-O3'):
  p=run(text,'sdk32'+opt,opt);assert(p.returncode,p.stdout,p.stderr)==(0,b'',b''),(opt,p.returncode,p.stderr);profiles[opt]=len(rows)
 controls={'wrong-kind':('func_15167A68(13,','func_15167A68(12,'),'wrong-size':('0xE0, 1,','0xD0, 1,'),'wrong-coordinate':('created + 0xD2','created + 0xD4'),'wrong-scale-branch':('scale != 1.0f','scale == 1.0f'),'wrong-first-mask':('& 0x7F','& 0x3F'),'wrong-angle-step':('angle += 90','angle += 89'),'wrong-matrix-count':('offset != 0xC0','offset != 0x80')}
 for label,(a,b)in controls.items():
  assert source.count(a)==1,(label,source.count(a));p=run(text.replace(source,source.replace(a,b)),'control-'+label,'-O2');assert p.returncode==1,(label,p.returncode,p.stderr)
 report=dict(cases=len(rows),executions=len(rows)*3,profiles=profiles,actual_SDK32_C_and_asserted_resource_layout=True,whole_resource_and_origin_digests=True,argument_and_call_order_checked=True,strict_alias_no_inline_UBSan=True,anonymous_allocated_storage_not_declared_byte_array=True,finite_disjoint_native_domain=True,guest_only_alias_incoming_home_and_nonfinite_cases_excluded=True,opaque_matrix_and_RNG_contracts=True,effective_controls=list(controls),source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-native.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
