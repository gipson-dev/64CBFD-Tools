"""Actual selected SDK32 C against independently ISA-checked full byte rows."""
import hashlib,json,struct,subprocess
from tools.experiments import game_resource_oscillation_151596bc_compile as r
from tools.experiments import game_resource_oscillation_151596bc_packet as target_packet
from tools.tests import game_resource_oscillation_151596bc_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
HEADER='#include <ultra64.h>\nextern s32 D_800BE9E4;\nf32 func_151423D8(u8);\n'
RUNTIME=r'''
typedef struct {u32 seed,tick,mutation,answer,count,wantedTick,args[4];u8 snapshots[4][208];u32 snapshotTicks[4];u8 before[208],after[208];} Row;
extern const Row rows[ROW_COUNT];extern const u32 cosineTable[65];
typedef struct {u8 pad00[0x38];f32 firstValue,secondValue;u8 pad40[4];f32 base;u8 pad48[4];f32 firstOffset,position,secondOffset;u8 pad58[4];f32 height;u8 pad60[8];u32 flags;u8 pad6C[0x3C];OscillationPayload151596BC motion;} NativeOwner;
typedef char ABI[(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(Row)==1304&&sizeof(NativeOwner)==208&&sizeof(OscillationPayload151596BC)==40&&__builtin_offsetof(NativeOwner,motion)==168)?1:-1];
static NativeOwner owner;static const Row*current;static u32 ordinal,error;s32 D_800BE9E4;
static void copybytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 getword(const void*p){u32 v;copybytes(&v,p,4);return v;}
static void putword(void*p,u32 v){copybytes(p,&v,4);}
static u32 floatbits(f32 v){u32 b;copybytes(&b,&v,4);return b;}
static f32 asfloat(u32 b){f32 v;copybytes(&v,&b,4);return v;}
f32 func_151423D8(u8 phase){u32 idx,v,i;u8*p=(u8*)&owner;
 if(ordinal>=current->count){error=1;return 0.f;}
 if(current->args[ordinal]!=phase||(u32)D_800BE9E4!=current->snapshotTicks[ordinal])error=2;
 for(i=0;i<208;i++)if(p[i]!=current->snapshots[ordinal][i])error=3;
 idx=(phase&64)?64-(phase&63):phase&63;v=cosineTable[idx];if((phase&192)!=0&&(phase&192)!=192)v^=0x80000000u;
 ordinal++;
 if(current->mutation&1){const u32 offsets[8]={0xAC,0xAD,0xAE,0xAF,0xC0,0xC1,0xC2,0xC3};for(i=0;i<8;i++)p[offsets[i]]=(u8)(p[offsets[i]]+ordinal*13+i);D_800BE9E4=(s32)(current->tick+ordinal*7);}
 if(current->mutation&2){const u32 offsets[11]={0xA8,0xB0,0xB4,0xB8,0xBC,0xC4,0xC8,0xCC,0x44,0x50,0x5C};for(i=0;i<11;i++)putword(p+offsets[i],floatbits(((s32)ordinal+(s32)i-3)*0.125f));owner.flags^=0x2000;}
 return asfloat(v);
}
static int run(void){u32 n,i;u8 workspace[16]={0};
 for(n=0;n<ROW_COUNT;n++){s32 answer;current=rows+n;copybytes(&owner,current->before,208);D_800BE9E4=(s32)current->tick;ordinal=error=0;
  answer=func_151596BC((u8*)&owner,workspace);
  if(error||ordinal!=current->count)return 21;if((u32)answer!=current->answer)return 22;if((u32)D_800BE9E4!=current->wantedTick)return 23;
  for(i=0;i<208;i++)if(((u8*)&owner)[i]!=current->after[i])return 24;
 }return 0;
}
'''
FIELDS=(0x38,0x3C,0x44,0x4C,0x50,0x54,0x5C,0x68,0xA8,0xB0,0xB4,0xB8,0xBC,0xC4,0xC8,0xCC)
def native(blob):
 b=bytearray(blob)
 for off in FIELDS:b[off:off+4]=b[off:off+4][::-1]
 return b
def row(c):
 initial=g.fixture(c);wanted,calls,answer,snapshots=g.reference(initial,c);g.compare(c,[('original',g.truth())]);assert len(calls)<=4
 b=bytearray(struct.pack('<6I',c.seed,c.tick,c.mutation,answer,len(calls),g.get(wanted,g.TICK)))
 b+=struct.pack('<4I',*[a[0]for _,a in calls],*([0]*(4-len(calls))))
 for i in range(4):b+=native(snapshots[i][0])if i<len(snapshots)else bytes(208)
 b+=struct.pack('<4I',*[x[1]for x in snapshots],*([0]*(4-len(snapshots))))
 b+=native(g.data(initial,g.OWNER,208));b+=native(g.data(wanted,g.OWNER,208));assert len(b)==1304
 return b
def selected_text():return (target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text()
def extract():
 s=selected_text();end=s.index('} OscillationPayload151596BC;')+len('} OscillationPayload151596BC;');a=s.rfind('typedef struct',0,end)
 start=s.index('s32 func_151596BC(');finish=s.index('\n}',start)+2
 return s[a:end]+'\n'+s[start:finish]
def main():
 target_packet.prepare()
 cases=list(g.corpus());blob=b''.join(row(c)for c in cases);fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob)
 lookup=r.O/'replay-native-cosine.bin';lookup.write_bytes(b''.join(g.table()[i:i+4][::-1]for i in range(0,260,4)))
 asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.global cosineTable\ncosineTable:\n.incbin "'+lookup.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 selected=extract();variants=[('selected',selected)]
 for label,old,new in(('negated-rate','(u32)*(s8 *)(owner + 0xAE)','(0U - (u32)*(s8 *)(owner + 0xAE))'),('wrong-phase','motion->secondPhase - 64','motion->secondPhase - 63'),('wrong-clamp','motion->maximumHeight <','motion->maximumHeight >'),('wrong-offset','owner + 0x4C','owner + 0x50'),('wrong-limit','motion->heightLimit <','motion->heightScale <'),('bad-return','return eligible;','return eligible ^ 1;')):
  assert old in selected,(label,old);variants.append((label,selected.replace(old,new)))
 results=[]
 for label,body in variants:
  for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
   src=r.O/('replay-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text(HEADER+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
   q=subprocess.run(native_command(opt,True)+['-fstrict-aliasing','-fno-inline','-Wno-unused-function',str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True)
   (r.O/('replay-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not q.stderr
   assert(q.returncode==0)==(label=='selected'),(label,opt,q.returncode,q.stdout)
   results.append(dict(variant=label,optimization=opt,exit=q.returncode))
 report=dict(function=r.FN,cases=len(cases),selected_executions=len(cases)*3,effective_C_controls=len(variants)-1,actual_selected_C_extracted=True,SDK32_UBSan_strict_aliasing_no_inline=True,complete_owner_tick_calls_and_pre_provider_snapshots_checked=True,all_rows_original_ISA_checked=True,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
