"""Actual native32 selected C, canonical byte observations and effective controls."""
from tools.experiments import game_composite_record_preset_150f0a24_match as p
from tools.tests import game_composite_record_preset_150f0a24_guest as g
import json,subprocess
def main():
 source=(p.O/'selected-source.c').read_text();lo,hi=p.function_span(source,p.FN);body=source[lo:hi]
 def declaration(name):
  end=source.index('} '+name+';')+len('} '+name+';');start=source.rfind('typedef ',0,end);return source[start:end]
 types='typedef struct {f32 x,y,z;} EffectRayVector;\ntypedef EffectRayVector CompositeEffectPosition;\n'+declaration('CompositePositionStorage150F0A24')+'\n'+declaration('CompositeEffectInput')
 coeff=g.coefficients();rows=[]
 with g.patch.multiple(g.g,COEFF=g.COEFF,coefficient_words=g.coefficients):
  for c in g.cases():
   m=g.g.fixture(c);packet=g.expected_packet(m,c)
   cs=lambda a:'{'+','.join(str(v)+'u' for v in a)+'}'
   rows.append('{'+','.join((cs(c.coords),str(c.mutation),str(c.seed),str(c.rm),cs(packet)))+'}')
 vectors='typedef struct {u32 coords[3],mutation,seed,rm;u8 packet[116];} Row;\nstatic const Row rows[]={\n'+',\n'.join(rows)+'\n};\n'
 prefix='typedef unsigned char u8;typedef signed char s8;typedef unsigned short u16;typedef short s16;typedef int s32;typedef unsigned int u32;typedef float f32;\n'+types+'\nf32 D_800A1854,D_800A1858,D_800A185C;\nvoid func_15152B38(CompositeEffectInput *,u8,s32);\n'
 suffix=r'''
static CompositePositionStorage150F0A24 point;static const Row *current;static u32 calls,bad;
static u32 get32(const void *p){const u8 *b=p;return (u32)b[0]|(u32)b[1]<<8|(u32)b[2]<<16|(u32)b[3]<<24;}
static void put32(void *p,u32 v){u8 *b=p;b[0]=(u8)v;b[1]=(u8)(v>>8);b[2]=(u8)(v>>16);b[3]=(u8)(v>>24);}
static u32 csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
static void setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v));}
static u32 expectedcsr(void){static const u32 map[]={0,3,2,1};return 0x1f80u|(map[current->rm]<<13);}
static u32 hole(u32 i){return i==89||i==90||i==91||i==107;}
static u8 packetbyte(const u8 *p,u32 at){
 static const u32 words[]={0,4,8,12,16,20,24,28,32,36,40,52,56,92,96,108};
 static const u32 halves[]={44,46,48,50,60,62,64,100,102,104};u32 j;
 for(j=0;j<16;j++)if(at>=words[j]&&at<words[j]+4)return p[words[j]+3-(at-words[j])];
 for(j=0;j<10;j++)if(at>=halves[j]&&at<halves[j]+2)return p[halves[j]+1-(at-halves[j])];return p[at];
}
void func_15152B38(CompositeEffectInput *input,u8 mode,s32 extra){u32 i;u8 *bytes=(u8 *)input;
 if(calls++!=0||mode!=255||extra!=1||csr()!=expectedcsr())bad=1;
 for(i=0;i<116;i++)if(!hole(i)&&packetbyte(bytes,i)!=current->packet[i])bad=1;
 if(current->mutation&1){put32(&point.array[0],0xc0900000u);put32(&point.array[1],0x40c80000u);put32(&point.array[2],0xc1000000u);}
 if(current->mutation&2){put32(&D_800A1854,0x40000000u);put32(&D_800A1858,0xc0400000u);put32(&D_800A185C,0x40800000u);}
 if(current->mutation&4)for(i=0;i<116;i++)bytes[i]=(u8)(i*7+current->seed*11+0x31);
 setcsr(expectedcsr()|1);
}
static s32 main(void){u32 row,i;static const u32 mutated[]={0xc0900000u,0x40c80000u,0xc1000000u};
 for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){
  current=&rows[row];calls=0;bad=0;for(i=0;i<3;i++)put32(&point.array[i],current->coords[i]);
  put32(&D_800A1854,COEFF0);put32(&D_800A1858,COEFF1);put32(&D_800A185C,COEFF2);setcsr(expectedcsr());
  func_150F0A24(&point);
  if(calls!=1||csr()!=(expectedcsr()|1))bad=1;
  for(i=0;i<3;i++)if(get32(&point.array[i])!=((current->mutation&1)?mutated[i]:current->coords[i]))bad=1;
  if(get32(&D_800A1854)!=((current->mutation&2)?0x40000000u:COEFF0)||get32(&D_800A1858)!=((current->mutation&2)?0xc0400000u:COEFF1)||get32(&D_800A185C)!=((current->mutation&2)?0x40800000u:COEFF2))bad=1;
  if(bad)return 42;
 }return 0;
}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 code=main();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
 for i,v in enumerate(coeff):suffix=suffix.replace('COEFF'+str(i),str(v)+'u')
 fields=[('baseCount',0,4),('countRange',4,4),('position',8,12),('field14Base',20,4),('field18Range',24,4),('field1CBase',28,4),('field20Range',32,4),('radiusBase',36,4),('radiusRange',40,4),('firstBase',44,2),('firstRange',46,2),('secondBase',48,2),('secondRange',50,2),('headerByteBase',52,4),('headerByteRange',56,4),('headerShortBase',60,2),('headerShortRange',62,2),('field40',64,2)]
 fields += [(n,at,1) for n,at in [('fixed42',66),('fixed43',67),('fixed44',68),('byteBase45',69),('byteBase46',70),('byteBase47',71),('byteBase48',72),('byteRange49',73),('byteRange4A',74),('byteRange4B',75),('byteRange4C',76),('byteBase4D',77),('byteBase4E',78),('byteBase4F',79),('byteBase50',80),('byteRange51',81),('byteRange52',82),('byteRange53',83),('byteRange54',84),('byteBase55',85),('byteRange56',86),('fixed57',87),('fixed58',88)]]
 fields += [('padding59',89,3),('field5C',92,4),('field60',96,4),('field64',100,2),('field66',102,2),('field68',104,2),('field6A',106,1),('padding6B',107,1),('field6C',108,4),('field70',112,1),('field71',113,1),('privateTail72',114,2)]
 pins='typedef char assert_pointer32[sizeof(void*)==4?1:-1];\ntypedef char assert_packet116[sizeof(CompositeEffectInput)==116?1:-1];\ntypedef char assert_union12[sizeof(CompositePositionStorage150F0A24)==12?1:-1];\ntypedef char assert_union_array0[__builtin_offsetof(CompositePositionStorage150F0A24,array)==0?1:-1];\ntypedef char assert_union_vector0[__builtin_offsetof(CompositePositionStorage150F0A24,vector)==0?1:-1];\n'
 for name,at,width in fields:pins+=f'typedef char assert_{name}[__builtin_offsetof(CompositeEffectInput,{name})=={at} && sizeof(((CompositeEffectInput*)0)->{name})=={width}?1:-1];\n'
 prefix+=pins
 command=['cc','-m32','-std=gnu99','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-msse2','-mfpmath=sse','-ffp-contract=off','-fexcess-precision=standard','-fstrict-aliasing','-fsanitize=undefined','-fno-sanitize-recover=all','-fsanitize-undefined-trap-on-error','-Wall','-Wextra','-Werror','-Wno-unused-parameter','-Wno-misleading-indentation']
 def run(label,text,flags,expected):
  c=p.O/(label+'.c');exe=p.O/(label+'.exe');c.write_text(prefix+text+'\n'+vectors+suffix);cmd=command+flags+[str(c),'-o',str(exe)];q=subprocess.run(cmd,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr)
  q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
  return dict(source_sha256=p.sha(c),binary_sha256=p.sha(exe),comparison_exit=q.returncode,command=cmd)
 profiles={opt:run('native-'+opt,body,['-'+opt],0) for opt in ('O0','O2','O3')}
 controls=[]
 for label,old,new in [('count','packet.baseCount=9;','packet.baseCount=8;'),('range','packet.countRange=6;','packet.countRange=5;'),('fixed','packet.fixed44=3;','packet.fixed44=4;'),('resource','packet.field5C=0x200005;','packet.field5C=0x200004;'),('radius','packet.radiusBase=39.0f;','packet.radiusBase=38.0f;'),('tail','((s8 *)packet.privateTail72)[1]=-1;','((s8 *)packet.privateTail72)[1]=1;'),('mode','func_15152B38(&packet,255,1);','func_15152B38(&packet,254,1);'),('extra','func_15152B38(&packet,255,1);','func_15152B38(&packet,255,0);'),('position','packet.position=position->vector;','packet.position=position->vector; packet.position.z=position->vector.x;'),('coefficient','packet.field14Base=coefficient;','packet.field14Base=D_800A1858;')]:
  assert body.count(old)==1;controls.append(dict(label=label,**run('native-control-'+label,body.replace(old,new),['-O2'],42)))
 q=dict(function=p.FN,cases_per_profile=len(rows),executions=3*len(rows),profiles=profiles,effective_source_controls=controls,comparison_exit42_only=True,no_signal_or_UBSan_trap_counted=True,strict_aliasing_trapping_UBSan=True,pointer_bytes=4,position_union_bytes=12,packet_bytes=116,field_offset_width_pins=len(fields),native_observes_only_initialized_112_packet_bytes=True,raw_float_bitpatterns=True,rounding_modes=4,provider_mutations=True,source_installed=False,matching_credit=0)
 (p.O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k not in ('profiles','effective_source_controls')}),flush=True)
if __name__=='__main__':main()
