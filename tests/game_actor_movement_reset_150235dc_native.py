from tools.experiments import game_actor_movement_reset_150235dc_packet as target_packet
"""Actual SDK32 body, allocated actor pool/modifiers and mutation contracts."""
import json,subprocess
from dataclasses import replace
from tools.tests import game_actor_movement_reset_150235dc_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
O=g.O;R=g.R
def main():
 target_packet.prepare()
 root=O/'replay-native';root.mkdir(exist_ok=True);live=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else (O/'qualified-source.c').read_text();start=live.index('void func_150235DC(');body=live[start:live.index('\n}',start)+2];source=(O/'types.c').read_text()+'\n'+body.replace('func_150235DC(','subject(');rows=[]
 def norm(s,c):
  s=list(s);s[19]={g.MOD:1,g.ALT:2}[s[19]];s[27]=3 if s[27]==g.OTHER else 100+c.index;return s
 record=lambda xs:'{'+','.join('0x%xu'%(v&0xFFFFFFFF)for v in xs)+'}'
 for old in g.cases():
  if old.pattern>=6:continue
  c=replace(old,alias=0,rm=0,connected=0,private=0);initial=g.fixture(c);mem,calls,obs,ops,csr=g.reference(initial,c)
  inp=[c.gate,c.success,c.index,c.flag,c.mutation,*g.values(c),c.seed];assert len(inp)==11
  out=norm(g.snapshot(mem,c),c)+[g.read(mem,g.MOD),mem[g.MOD+0x23],mem[g.ALT+0x23],mem[g.GATE]]+[mem[g.ROWS+i]for i in (13,29,45,61,77,93)]+[g.read(mem,g.ROWS+0x60)]
  events=[]
  for (t,args),s in zip(calls,obs):events.append('{'+str(list(g.COUNTS).index(t))+','+str(args[0]if args else 0)+','+record(norm(s,c))+'}')
  rows.append('{'+record(inp)+','+record(norm(g.snapshot(initial,c),c))+','+record(out)+','+str(len(calls))+',{'+','.join(events)+'}}')
 fields=['xz_velocity','pad54','unkCC','unkD0','unk118','y_position','unk1A6','in_water','y_velocity','gravity','unkB2','unk180','unk1CC','unk28','unk81','unk83','disable_run','disable_jump','stunned','unk31C','unk287','unk276','unk282','unk278','unk286','unk285','unk284']
 asserts='\n'.join('_Static_assert(__builtin_offsetof(struct127,'+n+')=='+hex(off)+',"'+n+'");'for n,(off,_)in zip(fields,g.FIELDS))
 text=r'''SOURCE
typedef union{u32 u;f32 f;}Bits;
typedef struct {f32 value;u8 pad04[0x1C];u8 flags;u8 pad21[2];u8 byte23;u8 tail[0x188];}Modifier;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(struct127)==0x32C,"SDK32");
ASSERTS
static struct Row{u32 in[11],initial[30],out[41],count;struct Event{u32 target,arg,snapshot[30];}event[3];}const rows[]={ROWS};
struct127 D_800CC2D0[26];u8 D_800C35AA,D_800C3E78;f32 D_80096A1C;struct127*D_800D154C;
static Modifier mod,alt;static struct127 other;static u8 waterRows[0x64];static struct Row const*current;static u32 calls,error;
static f32 fl(u32 x){Bits b;b.u=x;return b.f;}static u32 ub(f32 x){Bits b;b.f=x;return b.u;}
static struct127*actor(void){return D_800CC2D0+current->in[2];}
static void snapshot(u32*s){struct127*a=actor();u32 i,v[30]={ub(a->xz_velocity),ub(a->pad54),(u16)a->unkCC,a->unkD0,ub(a->unk118),ub(a->y_position),(u16)a->unk1A6,a->in_water,ub(a->y_velocity),ub(a->gravity),a->unkB2,ub(a->unk180),ub(a->unk1CC),ub(a->unk28),a->unk81,a->unk83,a->disable_run,a->disable_jump,a->stunned,a->unk31C==(struct126*)&mod?1u:a->unk31C==(struct126*)&alt?2u:0u,a->unk287,(u8)a->unk276,(u16)a->unk282,(u16)a->unk278,a->unk286,a->unk285,a->unk284,D_800D154C==&other?3u:D_800D154C==a?100+current->in[2]:0u,D_800C3E78,(u32)D_800CC2D0[0].unk25C};for(i=0;i<30;i++)s[i]=v[i];}
static void event(u32 t,u32 arg){u32 i,s[30];struct Event const*e;if(calls>=current->count){error=1;return;}e=current->event+calls++;if(e->target!=t||e->arg!=arg)error=1;snapshot(s);for(i=0;i<30;i++)if(s[i]!=e->snapshot[i])error=1;}
u8*func_15083E90(u8 id){u32 i;event(0,id);if(current->in[4])D_800C35AA=255;for(i=0;i<26;i++)if(D_800CC2D0[i].interaction_state&&D_800CC2D0[i].unique_id==id)return(u8*)(D_800CC2D0+i);return 0;}
void func_1508F060(void){u32 i;event(1,0);for(i=0;i<6;i++)waterRows[13+16*i]=0;for(i=0;i<4;i++)waterRows[0x60+i]=0;if(current->in[4]){actor()->y_position=99.25f;actor()->unk180=-3.5f;}}
s32 func_1507F640(void){event(2,0);if(current->in[4]){D_800D154C=&other;actor()->unk31C=(struct126*)&alt;actor()->unk83=99;actor()->unk287=255;actor()->y_position=-123.0f;}return 0xABCD1234;}
static int run(void){u32 i,j,k,s[30];for(i=0;i<sizeof(rows)/sizeof(rows[0]);i++){u32 const*v;struct127*a;current=rows+i;v=current->in;calls=error=0;
 for(j=0;j<sizeof(D_800CC2D0);j++)((u8*)D_800CC2D0)[j]=(j*29+v[10]*11+90)&255;
 for(j=0;j<sizeof(mod);j++)((u8*)&mod)[j]=((u8*)&alt)[j]=(j*29+v[10]*11+90)&255;
 for(j=0;j<sizeof(waterRows);j++)waterRows[j]=(j*29+v[10]*11+90)&255;
 for(j=0;j<26;j++){D_800CC2D0[j].interaction_state=0;D_800CC2D0[j].unique_id=2;}
 a=actor();a->interaction_state=v[1];a->unique_id=1;D_800C35AA=v[0];D_800C3E78=0xFE;D_80096A1C=fl(v[5]);D_800D154C=&other;a->unk31C=(struct126*)&mod;mod.flags=v[3];a->unk25C=0xA55AFFFF;
 a->unk118=fl(v[6]);a->y_position=fl(v[7]);a->unk180=fl(v[8]);a->unk1A6=(s16)v[9];
 a->xz_velocity=fl(current->initial[0]);a->pad54=fl(current->initial[1]);a->y_velocity=fl(current->initial[8]);a->gravity=fl(current->initial[9]);a->unk1CC=fl(current->initial[12]);a->unk28=fl(current->initial[13]);a->unkCC=current->initial[2];a->unkB2=current->initial[10];a->unk282=current->initial[22];a->unk278=current->initial[23];D_800CC2D0[0].unk25C=current->initial[29];mod.value=fl(0x5A7794B1);
 subject(&other);if(error||calls!=current->count)return 1;snapshot(s);for(j=0;j<30;j++)if(s[j]!=current->out[j])return 1;
 {u32 extra[11]={ub(mod.value),mod.byte23,alt.byte23,D_800C35AA,waterRows[13],waterRows[29],waterRows[45],waterRows[61],waterRows[77],waterRows[93],0};for(k=0;k<4;k++)extra[10]=(extra[10]<<8)|waterRows[0x60+k];for(j=0;j<11;j++)if(extra[j]!=current->out[30+j])return 1;}
 }return 0;}
void __attribute__((force_align_arg_pointer))_start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status));__builtin_unreachable();}
'''.replace('SOURCE',source).replace('ASSERTS',asserts).replace('ROWS',',\n'.join(rows))
 def run(src,label,opt):
  p=root/(label+'.c');p.write_text(src);exe=root/label;args=native_command(opt)+['-fno-inline','-fstrict-aliasing','-fsanitize=float-cast-overflow',str(p),'-o',str(exe)];p=subprocess.run(args,cwd=R,capture_output=True,text=True);(root/(label+'-compile.txt')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr[-3000:];return subprocess.run([str(exe)],capture_output=True,timeout=20)
 profiles={}
 for opt in ('-O0','-O2','-O3'):
  p=run(text,'sdk32'+opt,opt);assert(p.returncode,p.stdout,p.stderr)==(0,b'',b''),(opt,p.returncode,p.stderr);profiles[opt]=len(rows)
 controls={'wrong-mask':('~0x200','~0x100'),'wrong-id':('func_15083E90(1)','func_15083E90(2)'),'wrong-water-threshold':(' - 50.0f',' - 51.0f'),'wrong-context':('D_800D154C = actor','D_800D154C = NULL'),'wrong-modifier-byte':('[0x23] = 0','[0x22] = 0'),'missing-output':('actor->unk284 = cleared','actor->unk287 = cleared')}
 for label,(a,b)in controls.items():
  assert source.count(a)==1;bad=source.replace(a,b);p=run(text.replace(source,bad),'control-'+label,'-O2');assert p.returncode==1,(label,p.returncode,p.stderr)
 receipt=dict(cases=len(rows),executions=len(rows)*3,profiles=profiles,SDK32_actual_C_typed_actor_and_modifier=True,all27_used_actor_offsets_and_size_asserted=True,UBSan_float_cast_strict_alias_no_inline=True,all26_valid_lookup_positions=True,effective_controls=list(controls),opaque_provider_contracts=True,guest_only_aliases_and_hardware_flags_excluded=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-native.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True);return receipt
if __name__=='__main__':main()
