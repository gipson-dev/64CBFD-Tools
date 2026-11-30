from tools.experiments import game_triple_transform_emitter_15166b50_packet as target_packet
"""Actual SDK32 C with independent bounded providers and initialized packet bytes."""
from dataclasses import replace
import json,subprocess
from tools.tests import game_triple_transform_emitter_15166b50_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
O=g.O;R=g.R
def native_packet(b):
 b=bytearray(b)
 for off,n in[(0,4),(4,4),(8,4),*[(i,2)for i in range(0xC,0x1C,2)],*[(i,2)for i in range(0x20,0x2A,2)],(0x34,2)]:b[off:off+n]=b[off:off+n][::-1]
 return b
def main():
 target_packet.prepare()
 root=O/'replay-native';root.mkdir(exist_ok=True)
 live=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(O/'qualified-source.c').read_text();start=live.index('void func_15166B50(');body=live[start:live.index('\n\n\ns32 func_15166D68',start)].rstrip()+'\n';assert body==(O/'qualified-body.c').read_text();source=(O/'types.c').read_text()+'\n'+body.replace('func_15166B50(','subject(')
 cases=list(dict.fromkeys(replace(c,rm=0)for c in g.cases()if not c.alias and c.pattern<2 and c.scale in(0,0x80000000,g.bits(.25),g.bits(-2.75)) ))
 rows=[];values=lambda xs:'{'+','.join('0x%xu'%(v&0xFFFFFFFF)for v in xs)+'}'
 for c in cases:
  mem=g.fixture(c);out,calls,observations,_,_=g.reference(mem,c);packets=[native_packet(b)for name,b in observations if name=='packet']
  assert len(packets)in(0,3)
  link=g.read(out,g.NODE+8)if c.countdown==1 or(c.countdown==6 and c.mutation)else int.from_bytes(g.data(out,g.NODE+8,4),'little')
  rows.append('{'+values((c.countdown,c.scale,c.selector,c.category,c.pattern,c.failures,c.mutation,c.seed))+','+values((out[g.NODE+0xD0],out[g.NODE+0xC],out[g.NODE+1],g.read(out,g.NODE+0xD8),link))+','+str(len(packets))+',{'+','.join(values(p)for p in packets)+'}}')
 text=r'''SOURCE
typedef union{u32 u;f32 f;}Bits;
static f32 fl(u32 u){Bits b;b.u=u;return b.f;}static u32 ub(f32 f){Bits b;b.f=f;return b.u;}
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(Mtx)==64,"SDK32");
_Static_assert(sizeof(TripleTransformParticlePacket)==56&&__builtin_offsetof(TripleTransformParticlePacket,speed)==14&&__builtin_offsetof(TripleTransformParticlePacket,callbackIndex)==31&&__builtin_offsetof(TripleTransformParticlePacket,width)==36&&__builtin_offsetof(TripleTransformParticlePacket,flags)==52,"packet layout");
struct Row{u32 in[8],out[5],count;u8 packets[3][56];};static struct Row const rows[]={ROWS};
static struct Row const*current;static u8*node;static u32 bad,badByte,got,want,step,matrixCount,pointCount,rngCount,emitCount,freeCount;static f32(*transform)[4];static f32*outputs[3];static void*packet;
u8*D_8008CA4C[]={(u8*)0xb0000};
static void wr(u8*p,u32 v){u32 i;for(i=0;i<4;i++)p[i]=(u8)(v>>(8*i));}
static void event(u32 want){if(step!=want)bad=1;step=(step+1)%4;}
static void fill(u8*p,u32 n,u32 bias){u32 i;for(i=0;i<n;i++)p[i]=(u8)((i+bias)*29+current->in[7]*11+90);}
void guMtxL2F(f32 mf[4][4],Mtx*m){u32 i,h=2166136261;event(0);if((u8*)m!=node+16+64*matrixCount)bad=1;if(matrixCount&&mf!=transform)bad=1;transform=mf;for(i=0;i<64;i++)h=(h^((u8*)m)[i])*16777619u;for(i=0;i<16;i++)((f32*)mf)[i]=(f32)((s32)((h+i*7)%513)-256)/16.0f;matrixCount++;}
void func_150A7960(f32 mf[4][4],f32 a,f32 b,f32 c,f32*x,f32*y,f32*z){u32 i,h=2166136261;event(1);if(mf!=transform||ub(a)!=0xc3c80000||ub(b)!=0x41200000||ub(c)!=0){bad=201;got=ub(a);want=ub(b);}for(i=0;i<64;i++)h=(h^(u8)((16+16+pointCount*64+i)*29+current->in[7]*11+90))*16777619u;for(i=0;i<16;i++)if(ub(((f32*)mf)[i])!=ub((f32)((s32)((h+i*7)%513)-256)/16.0f)){bad=202;badByte=i;got=ub(((f32*)mf)[i]);want=ub((f32)((s32)((h+i*7)%513)-256)/16.0f);}
 outputs[0]=x;outputs[1]=y;outputs[2]=z;for(i=0;i<3;i++){static u32 const v[2][3]={{0x418e0000,0xc2b70000,0x437f4000},{0xc70000c0,0x46ffff80,0x47800040}};*outputs[i]=fl(v[current->in[4]][i]+(current->in[4]?0:pointCount*0x1000));}pointCount++;}
s32 func_150ADA20(void){u32 i;static u32 const r[]={0,127,0xffffffff,0x80000000};event(2);rngCount++;if(current->in[6])for(i=0;i<3;i++)*outputs[i]=(f32)(100*rngCount+i)+.75f;return(s32)r[(rngCount+current->in[7])%4];}
u8*func_15167D84(void*p,s32 alternate,s32 extra,s8 marker,u8 mode,s32 owner){u32 i;u8*b=p;static u8 const unknown[]={28,29,30,48,49,50,51,54,55};event(3);if(emitCount&&packet!=p)bad=1;packet=p;if(alternate||extra||marker!=-1||mode!=node[12]||owner!=node[1])bad=1;if(emitCount>=current->count){bad=1;return 0;}
 for(i=0;i<56;i++){u32 j,skip=0;for(j=0;j<9;j++)if(i==unknown[j]&&!(current->in[6]&&emitCount))skip=1;if(!skip&&b[i]!=current->packets[emitCount][i]){bad=1;badByte=i;got=b[i];want=current->packets[emitCount][i];}}
 emitCount++;if(current->in[6]){wr(b+4,0x12345678+emitCount);b[44]=(u8)emitCount;for(i=0;i<9;i++)b[unknown[i]]=(u8)(emitCount*17+unknown[i]);node[12]++;node[1]^=0x81;wr(node+0xd8,0x40e00000);wr(node+8,0xdeadbeef);}return(current->in[5]>>(emitCount-1)&1)?0:(u8*)(0xa0000+(emitCount-1)*0x80);}
void func_1516972C(struct102*p){if((u8*)p!=node)bad=1;freeCount++;wr(node+8,0xdeadbeef);}
static u32 rd(u8*p){return(u32)p[0]|(u32)p[1]<<8|(u32)p[2]<<16|(u32)p[3]<<24;}
static int failure(u32 row,u32 kind){u32 v[]={row,kind,bad,badByte,got,want,step,matrixCount,pointCount,rngCount,emitCount,freeCount,node[0xd0],node[12],node[1],rd(node+0xd8),rd(node+8)};int answer;__asm__ volatile("int $0x80":"=a"(answer):"0"(4),"b"(1),"c"(v),"d"(sizeof(v)):"memory");return 1;}
static int run(void){u32 row;struct{u32 addr,size,prot,flags,fd,offset;}mapping={0,4096,3,0x22,0xffffffff,0};u32 allocation;__asm__ volatile("int $0x80":"=a"(allocation):"0"(90),"b"(&mapping):"memory");if(allocation>=0xfffff000u)return 31;node=(u8*)allocation;
for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){current=&rows[row];bad=step=matrixCount=pointCount=rngCount=emitCount=freeCount=0;fill(node,0xe0,16);node[0xd0]=(u8)current->in[0];node[12]=(u8)current->in[2];node[1]=(u8)current->in[3];wr(node+0xd8,current->in[1]);subject((struct102*)node);
if(bad||step||matrixCount!=current->count||pointCount!=current->count||rngCount!=current->count||emitCount!=current->count||freeCount!=(current->in[0]==1))return failure(row,1);
if(node[0xd0]!=current->out[0]||node[12]!=current->out[1]||node[1]!=current->out[2]||rd(node+0xd8)!=current->out[3]||rd(node+8)!=current->out[4])return failure(row,2);}
return 0;}
void __attribute__((force_align_arg_pointer))_start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status));__builtin_unreachable();}
'''.replace('SOURCE',source).replace('ROWS',',\n'.join(rows)).replace('bad=1','bad=__LINE__')
 def run(src,label,opt):
  path=root/(label+'.c');path.write_text(src);exe=root/label
  p=subprocess.run(native_command(opt)+['-fno-inline','-fstrict-aliasing',str(path),'-o',str(exe)],cwd=R,capture_output=True,text=True);(root/(label+'-compile.txt')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr[-3000:]
  return subprocess.run([str(exe)],capture_output=True,timeout=20)
 profiles={}
 for opt in('-O0','-O2','-O3'):
  p=run(text,'sdk32'+opt,opt);assert(p.returncode,p.stdout,p.stderr)==(0,b'',b''),(opt,p.returncode,p.stdout.hex(),p.stderr);profiles[opt]=len(rows)
 controls={'wrong-threshold':('== 5','== 4'),'wrong-countdown-byte':('--state[0xD0]','--state[0xD1]'),'wrong-axis':('-400.0f','-399.0f'),'wrong-mask':('& 0x7F','& 0x3F'),'wrong-loop-limit':('offset != 0xC0','offset != 0x80'),'wrong-selector':('state[0xC], state[1]','state[0xD], state[1]'),'wrong-width':('4000.0f','3999.0f')}
 for label,(a,b)in controls.items():
  assert source.count(a)==(2 if label=='wrong-width'else 1),(label,source.count(a));p=run(text.replace(source,source.replace(a,b)),'control-'+label,'-O2');assert p.returncode==1,(label,p.returncode,p.stderr)
 report=dict(cases=len(rows),executions=3*len(rows),profiles=profiles,SDK32_packet_layout_assertions=True,initialized_47_of_56_bytes_checked=True,all56_bytes_checked_after_provider_initializes_unknowns=True,nine_original_uninitialized_bytes_not_claimed_portable=True,ordered_matrix_point_RNG_emission_contracts=True,provider_output_and_packet_mutations=True,finite_disjoint_native_domain=True,strict_alias_no_inline_UBSan=True,anonymous_allocated_storage=True,effective_controls=list(controls),source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-native.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
