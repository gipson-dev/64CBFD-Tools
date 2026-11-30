from tools.experiments import game_triple_transform_draw_15166d68_packet as target_packet
"""Actual SDK32 graphics macros, little-endian alias oracle and allocation canaries."""
import json,subprocess
from tools.tests import game_triple_transform_draw_15166d68_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
O=g.O;R=g.R
def main():
 target_packet.prepare()
 root=O/'replay-native';root.mkdir(exist_ok=True)
 live=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(O/'qualified-source.c').read_text();start=live.index('Gfx *func_15166D68(');body=live[start:live.index('\nvoid func_15166F6C',start)].rstrip()+'\n';assert body==(O/'qualified-body.c').read_text();source=(O/'types.c').read_text()+'\n'+body.replace('func_15166D68(','subject(')
 rows=[];values=lambda xs:'{'+','.join('0x%xu'%(v&0xFFFFFFFF)for v in xs)+'}'
 for countdown in range(256):
  for delta in(-1,0,0x80,0xB8,0xC0,0xC8,0xD0):
   seed=countdown^max(delta,0);base=0x100000;record=base+512;out=base+1024 if delta<0 else record+delta
   mem={base+i:(i*29+seed*11+90)&255 for i in range(4096)};mem[record+0xD0]=countdown
   c=g.Case(countdown=countdown,seed=seed,view=0x12348000|countdown)
   expected,end=g.reference(mem,c,record=record,start=out,endian='little');assert end==out+288
   words=[int.from_bytes(g.data(expected,out+4*i,4),'little')for i in range(72)]
   rows.append('{'+values((countdown,delta,seed,c.view))+','+values(words)+'}')
 text=r'''SOURCE
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(Gfx)==8&&sizeof(Mtx)==64&&sizeof(Vtx)==16,"SDK32 graphics ABI");
Vtx D_8008B3E0[6];
struct Row{u32 in[4],words[72];};static struct Row const rows[]={ROWS};
static u8*area;
static u32 expectedByte(u32 i,struct Row const*r){return i==512+0xd0?r->in[0]:(u8)(i*29+r->in[2]*11+90);}
static int failure(u32 row,u32 field,u32 got,u32 want){u32 v[]={row,field,got,want};int answer;__asm__ volatile("int $0x80":"=a"(answer):"0"(4),"b"(1),"c"(v),"d"(sizeof(v)):"memory");return 1;}
static int run(void){u32 row,i;struct{u32 addr,size,prot,flags,fd,offset;}mapping={0,4096,3,0x22,0xffffffff,0};u32 allocation;__asm__ volatile("int $0x80":"=a"(allocation):"0"(90),"b"(&mapping):"memory");if(allocation>=0xfffff000u)return 31;area=(u8*)allocation;
for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){struct Row const*r=&rows[row];u8*record=area+512;Gfx*out=(Gfx*)(r->in[1]==0xffffffff?area+1024:record+r->in[1]);Gfx*end;u32 first=(u8*)out-area;
for(i=0;i<4096;i++)area[i]=(u8)expectedByte(i,r);end=subject(out,record,(s16)r->in[3]);if(end!=out+36)return failure(row,100,(u32)end,(u32)(out+36));
for(i=0;i<72;i++){u32 want=r->words[i],got=i&1?out[i/2].words.w1:out[i/2].words.w0;if(i%24==1)want=(u32)(record+16+64*(i/24));if(i%24==3)want=(u32)D_8008B3E0;if(got!=want)return failure(row,i,got,want);}
for(i=0;i<4096;i++)if(!(first<=i&&i<first+288)&&area[i]!=expectedByte(i,r))return failure(row,200+i,area[i],expectedByte(i,r));
}return 0;}
void __attribute__((force_align_arg_pointer))_start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status));__builtin_unreachable();}
'''.replace('SOURCE',source).replace('ROWS',',\n'.join(rows))
 def run(src,label,opt):
  path=root/(label+'.c');path.write_text(src);exe=root/label
  p=subprocess.run(native_command(opt)+['-fno-inline','-fstrict-aliasing',str(path),'-o',str(exe)],cwd=R,capture_output=True,text=True);(root/(label+'-compile.txt')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr[-3000:]
  return subprocess.run([str(exe)],capture_output=True,timeout=20)
 profiles={}
 for opt in('-O0','-O2','-O3'):
  p=run(text,'sdk32'+opt,opt);assert(p.returncode,p.stdout,p.stderr)==(0,b'',b''),(opt,p.returncode,p.stdout.hex(),p.stderr);profiles[opt]=len(rows)
 controls={'wrong-divisor':('/ 10','/ 9'),'wrong-countdown-byte':('state[0xD0] << 12','state[0xD1] << 12'),'wrong-matrix-cursor':('state + 0x10 + offset','state + 0x18 + offset'),'wrong-ST-height':('+ 0x2000','+ 0x2001'),'wrong-triangle':('5, 3, 0, 0','5, 4, 0, 0'),'wrong-loop-bound':('offset != 0xC0','offset != 0x80')}
 for label,(a,b)in controls.items():
  assert a in source;p=run(text.replace(source,source.replace(a,b)),'control-'+label,'-O2');assert p.returncode==1,(label,p.returncode,p.stderr)
 cached=source.replace('    u8 *state;','    u8 *state;\n    s32 cached;').replace('    state = (u8 *)record;','    state = (u8 *)record;\n    cached = state[0xD0];').replace('((state[0xD0] << 12) / 10)','((cached << 12) / 10)');assert cached!=source
 p=run(text.replace(source,cached),'control-premature-countdown-cache','-O2');assert p.returncode==1
 report=dict(cases=len(rows),executions=3*len(rows),profiles=profiles,actual_SDK32_C_and_graphics_layout_assertions=True,all36_commands_and_return_cursor=True,all256_countdown_bytes=True,six_record_output_alias_offsets=True,little_endian_alias_contract_independent=True,runtime_matrix_vertex_pointer_bindings=True,all_other4096_allocation_bytes_unchanged=True,anonymous_allocated_storage=True,strict_alias_no_inline_UBSan=True,effective_controls=[*controls,'premature-countdown-cache'],source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-native.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
