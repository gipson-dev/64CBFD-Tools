from tools.experiments import game_ground_effect_dispatch_151925c4_packet as target_packet
"""Actual SDK32 preset C, all tags, narrow widths, table bits and return pointers."""
import json,struct,subprocess
from tools.experiments import game_ground_effect_dispatch_151925c4_compile as m
from tools.tests.test_game_projected_packet_draw import native_command
O=m.O;R=m.R
def main():
 target_packet.prepare()
 table=(O/'original-tables.bin').read_bytes();word=lambda va:struct.unpack_from('>I',table,va-0x800a8030)[0];half=lambda va:struct.unpack_from('>h',table,va-0x800a8030)[0];byte=lambda va:table[va-0x800a8030]
 floating=lambda va:struct.unpack_from('>f',table,va-0x800a8030)[0].hex()+'f'
 source=(O/'types.c').read_text()+(O/'qualified-body.c').read_text();definitions=[]
 definitions.append('GroundEffectPosition1BF090 D_800A8030[4] = {'+','.join('{'+','.join(floating(0x800a8030+12*k+4*j)for j in range(3))+'}'for k in range(4))+'};')
 for base in(0x800a8064,0x800a8074,0x800a8084,0x800a8094,0x800a80b4,0x800a80c4,0x800a80d4):definitions.append('f32 D_%08X[4] = {'%base+','.join(floating(base+4*k)for k in range(4))+'};')
 for base,typ,fetch,stride in((0x800a8060,'u8',byte,1),(0x800a80e4,'u8',byte,1),(0x800a80a4,'s16',half,2),(0x800a80ac,'s16',half,2)):definitions.append(typ+' D_%08X[4] = {'%base+','.join(str(fetch(base+stride*k))for k in range(4))+'};')
 expected=[]
 for k in range(4):
  xs=[byte(0x800a8060+k),word(0x800a8064+4*k),word(0x800a8074+4*k),word(0x800a8084+4*k),word(0x800a8094+4*k),half(0x800a80a4+2*k),half(0x800a80ac+2*k),100,155,word(0x800a80b4+4*k),word(0x800a80c4+4*k),word(0x800a80d4+4*k),byte(0x800a80e4+k)]
  expected.append('{'+','.join('0x%xu'%(x&0xffffffff)for x in xs)+'}')
 live=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(O/'qualified-source.c').read_text();start=live.index('void *func_151925C4(');body=live[start:live.index('\nvoid func_1519277C',start)].rstrip()+'\n';assert body==(O/'qualified-body.c').read_text();controls={'wrong-small-tag':('case 4:','case 5:'),'wrong-tag16':('case 16:','case 17:'),'wrong-preset':('preset = 2;','preset = 1;'),'wrong-position':('&D_800A8030[preset]','&D_800A8030[0]'),'wrong-channel':('D_800A8060[preset]','D_800A80E4[preset]'),'wrong-fixed-alpha':('100, 155,','100, 154,'),'wrong-return':('return created;','return created == NULL ? NULL : (void *)owner;')}
 text=r'''SOURCE
DEFINITIONS
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(f32)==4&&sizeof(GroundEffectPosition1BF090)==12,"SDK32 ABI");
static u32 const expected[4][13]={EXPECTED};static u8 owner[320],output[256];static u32 calls,error,kind,outcome;static s16 life;static u8 slot;static s32 context;
static u32 bits(f32 f){union{f32 f;u32 u;}v;v.f=f;return v.u;}
void*func_15191BE0(u8*a,GroundEffectPosition1BF090*b,u8 c,f32 d,f32 e,s16 f,f32 g,f32 h,s16 i,s16 j,u8 k,u8 l,f32 n,f32 o,f32 p,u8 q,u8 r,s32 s){u32 const*v=expected[kind];calls++;
if(a!=owner||b!=D_800A8030+kind||c!=v[0]||bits(d)!=v[1]||bits(e)!=v[2]||f!=life||bits(g)!=v[3]||bits(h)!=v[4]||(u32)(s32)i!=v[5]||(u32)(s32)j!=v[6]||k!=v[7]||l!=v[8]||bits(n)!=v[9]||bits(o)!=v[10]||bits(p)!=v[11]||q!=v[12]||r!=slot||s!=context)error=1;
return outcome?output:NULL;}
static int run(void){static s16 const lives[]={-32768,-2,-1,0,1,32767};static u8 const priorities[]={0,128,255};static u32 const contexts[]={0,0x80000000u,0xffffffffu,0x13579bdfu};u32 tag,i,j,k,flags,n;
for(tag=0;tag<256;tag++)for(i=0;i<6;i++)for(j=0;j<3;j++)for(k=0;k<4;k++)for(flags=0;flags<4;flags++){
u32 active=tag<=4||tag==16||tag==88||tag==121;void*got;kind=tag<=4?0:tag==16?1:tag==88?2:3;life=lives[i];slot=priorities[j];context=(s32)contexts[k];outcome=flags&1;calls=error=0;
for(n=0;n<320;n++)owner[n]=(u8)(n*13+tag);owner[4]=tag;for(n=0;n<256;n++)output[n]=(u8)(n*17+tag);
got=func_151925C4(flags&2?NULL:owner,life,slot,context);if(error||calls!=(active&&!(flags&2))||got!=((active&&!(flags&2)&&outcome)?output:NULL))return 1;
for(n=0;n<320;n++)if(owner[n]!=(n==4?tag:(u8)(n*13+tag)))return 2;for(n=0;n<256;n++)if(output[n]!=(u8)(n*17+tag))return 3;
}return 0;}
void __attribute__((force_align_arg_pointer))_start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status));__builtin_unreachable();}
'''.replace('SOURCE',source).replace('DEFINITIONS','\n'.join(definitions)).replace('EXPECTED',','.join(expected))
 root=O/'replay-native';root.mkdir(exist_ok=True)
 def execute(text,label,opt):
  path=root/(label+'.c');path.write_text(text);exe=root/label;q=subprocess.run(native_command(opt)+['-fno-inline','-fstrict-aliasing',str(path),'-o',str(exe)],cwd=R,capture_output=True,text=True);(root/(label+'-compile.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:];return subprocess.run([str(exe)],capture_output=True,timeout=20)
 for opt in('-O0','-O2','-O3'):
  q=execute(text,'sdk32'+opt,opt);assert(q.returncode,q.stdout,q.stderr)==(0,b'',b''),(opt,q.returncode,q.stdout,q.stderr)
 for label,(a,b)in controls.items():
  assert a in body;q=execute(text.replace(source,source.replace(a,b)),label,'-O2');assert q.returncode==1,(label,q.returncode)
 q=dict(cases_per_profile=73728,executions=221184,profiles=['-O0','-O2','-O3'],actual_SDK32_qualified_body=True,all256_tags_six_signed_lifetimes_three_priorities_four_contexts=True,all18_constructor_arguments_and_four_original_rows=True,all_float_bits_and_signed_table_halfwords_exact=True,real_output_pointer_and_NULL_identity=True,all_owner_and_output_bytes_unchanged=True,strict_aliasing_no_inline_UBSan=True,constructor_bounded_recording_contract=True,effective_controls=list(controls),source_installed=target_packet.installed(),matching_credit=0);(O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
