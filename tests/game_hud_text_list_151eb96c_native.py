"""Real SDK native32 semantic cases; original unpassed-varargs reads are guest-only."""
import json,struct
from tools.experiments import game_hud_text_list_151eb96c_match as p
from tools.tests import game_hud_text_list_151eb96c_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
def body():
 text=(p.O/'wrap-final-source.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]
PREFIX='''#include <ultra64.h>
extern s16 D_800E0A80;extern s32 D_800E0A90;extern u8 **D_800E0BD8;
void func_1504332C(u8,u8,u8,u8);void func_15042D94(s32,s32,u8,s32,...);
Gfx *invoke_list(Gfx *);
'''
def main():
 corpus=[c for c in g.cases() if c.connected==0 and c.mode!=3]
 corpus += [g.Case(index=index,rows=31,timer=2147483647) for index in (-32768,-1)]
 rows=bytearray()
 for c in corpus:
  before=g.fixture(c);end,calls,result=g.reference(before,c)
  header=(g.U(c.index),c.rows,g.U(c.timer),c.mode,c.seed,c.commands,result,len(calls),g.read(end,g.INDEX,2),g.read(end,g.TABLE),
   g.read(end,0x800CBD60),g.read(end,0x800CBD70,2),g.read(end,0x800CBD72,2),end[0x800CBD74],g.read(end,g.MARK),0)
  rows.extend(struct.pack('<16I',*header))
  for i in range(64):
   if i<len(calls):
    t,args=calls[i];a=list(args)
    if t==g.TEXT:a[3]-=g.STR
    rows.extend(struct.pack('<5I',1 if t==g.COLOR else 2,*a))
   else:rows.extend(bytes(20))
 assert len(rows)==1344*len(corpus)
 binary=p.O/'native-rows.bin';binary.write_bytes(rows)
 assembly=p.O/'native-rows.S';assembly.write_text('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+binary.relative_to(p.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 harness=r'''
s16 D_800E0A80;s32 D_800E0A90;u8 **D_800E0BD8;
typedef struct {u32 kind,args[4];} Call;
typedef struct {u32 index,rows,timer,mode,seed,commands,result,count,index_end,table_end,color,x,y,flags,marker,pad;Call calls[64];} Row;
typedef char row1344[sizeof(Row)==1344?1:-1];extern const Row fixture_rows[ROWCOUNT];
static u8 *table_a[65536],*table_b[65536];static u8 text_a[64][16],text_b[64][16];
static const Row *current;static u32 ordinal,bad,colors,texts,marker;static u8 color[4],flags;static s16 x,y;
static u8 *mapped(u32 address){u32 tag=address/0x10000u,j=(address%0x10000u)/16u;return tag?text_b[j]:text_a[j];}
static void observe(u32 kind,u32 a,u32 b,u32 c,u32 d){u32 i=ordinal++;
 if(i>=current->count){bad=1;return;}const Call *o=&current->calls[i];u32 last=kind==2?(u32)mapped(o->args[3]):o->args[3];
 if(o->kind!=kind||o->args[0]!=a||o->args[1]!=b||o->args[2]!=c||last!=d)bad=1;
}
__attribute__((noinline))void func_1504332C(u8 a,u8 b,u8 c,u8 d){observe(1,a,b,c,d);color[0]=a;color[1]=b;color[2]=c;color[3]=d;
 colors++;if(colors==1&&current->mode==1){D_800E0A80=(s16)(current->index+1);D_800E0BD8=table_b+32768;}}
__attribute__((noinline))void func_15042D94(s32 a,s32 b,u8 c,s32 d,...){observe(2,(u32)a,(u32)b,c,(u32)d);x=(s16)a;y=(s16)b;flags=c;
 texts++;if(texts==1&&current->mode==2){D_800E0A80=-123;D_800E0BD8=table_b+32768;}marker=0x13579bdfu^texts;
 /* No va_arg: the retail helper's unpassed o32 payload is qualified in guest code. */}
static s32 run(void){for(u32 k=0;k<ROWCOUNT;k++){current=&fixture_rows[k];const Row*r=current;
 D_800E0A80=(s16)r->index;D_800E0A90=(s32)r->timer;D_800E0BD8=table_a+32768;
 for(u32 tag=0;tag<2;tag++){u32 count=tag?(r->rows?r->rows-1:0):r->rows;s16 start=(s16)(r->index+tag);
  for(u32 j=0;j<=count;j++){u8*t=tag?text_b[j]:text_a[j];for(u32 z=0;z<16;z++)t[z]=(u8)((65+j+tag+z)%26+65);
   t[0]=j==count?42:(u8)(65+j%26);(tag?table_b:table_a)[32768+(s32)(s16)(start+(s32)j)]=t;}}
 for(u32 z=0;z<4;z++)color[z]=(u8)(z*29+r->seed*11+0x5a);
 x=(s16)(((16*29+r->seed*11+0x5a)&255)<<8|((17*29+r->seed*11+0x5a)&255));
 y=(s16)(((18*29+r->seed*11+0x5a)&255)<<8|((19*29+r->seed*11+0x5a)&255));flags=(u8)(20*29+r->seed*11+0x5a);
 marker=0;for(u32 z=0;z<4;z++)marker=(marker<<8)|((z*29+r->seed*11+0x5a)&255);
 ordinal=bad=colors=texts=0;Gfx*result=invoke_list((Gfx*)r->commands);
 if(bad||ordinal!=r->count||(u32)result!=r->result||(u16)D_800E0A80!=r->index_end||
  D_800E0A90!=(s32)r->timer||D_800E0BD8!=(r->table_end==0x50000u?table_a:table_b)+32768||
  (((u32)color[0]<<24)|((u32)color[1]<<16)|((u32)color[2]<<8)|color[3])!=r->color||
  (u16)x!=r->x||(u16)y!=r->y||flags!=r->flags||marker!=r->marker)return 42;
 }return 0;}
static void quit(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
__attribute__((force_align_arg_pointer))void _start(void){quit(run());}
'''.replace('ROWCOUNT',str(len(corpus)))
 wrapper='\nGfx *invoke_list(Gfx*p){return func_151EB96C(p);}\n'
 flags=['-fstrict-aliasing','-fno-builtin']
 def build(text,label,opt='-O2',extra=(),sources=()):
  source=p.O/(label+'.c');source.write_text(text);exe=p.O/label
  args=native_command(opt)+flags+list(extra)+[str(source),*[str(s) for s in sources],str(assembly),'-o',str(exe)]
  q=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/(label+'-build.log')).write_text(q.stdout+q.stderr)
  assert q.returncode==0,(label,q.stderr[-3000:])
  q=p.subprocess.run([str(exe)],cwd=p.R,capture_output=True,text=True);return q.returncode,args
 profiles=[];source_body=body()
 for opt in ('-O0','-O2','-O3'):
  rc,args=build(PREFIX+source_body+wrapper+harness,'native-'+opt[1:],opt);assert rc==0,(opt,rc)
  profiles.append(dict(profile=opt,cases=len(corpus),exit=rc,command=args))
 controls=[]
 for name,old,new in [('fade_end','425U','426U'),('rise_cap','opacity = 255;','opacity = 254;'),('spacing_threshold','rows >= 14','rows >= 15'),
  ('short_spacing','spacing = 17;','spacing = 16;'),('text_x','func_15042D94(148','func_15042D94(149'),('first_gap','(u32)y + 12U','(u32)y + 13U')]:
  assert old in source_body;rc,args=build(PREFIX+source_body.replace(old,new)+wrapper+harness,'native-wrong-'+name);assert rc==42,(name,rc);controls.append(name)
 target=p.O/'native-lto-target.c';caller=p.O/'native-lto-caller.c';target.write_text(PREFIX+source_body)
 caller.write_text('#include <ultra64.h>\nGfx *func_151EB96C(Gfx *);\n'+wrapper)
 rc,args=build(PREFIX+harness,'native-lto','-O3',('-flto','-Werror=lto-type-mismatch'),(target,caller));assert rc==0,('LTO',rc)
 wrong=p.O/'native-lto-wrong-caller.c';wrong.write_text('#include <ultra64.h>\nGfx *func_151EB96C(Gfx*,s32);Gfx *invoke_list(Gfx*p){return func_151EB96C(p,7);}\n')
 args=native_command('-O3')+flags+['-flto','-Werror=lto-type-mismatch',str(p.O/'native-lto.c'),str(target),str(wrong),str(assembly),'-o',str(p.O/'native-lto-wrong')]
 q=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/'native-lto-wrong-build.log').write_text(q.stdout+q.stderr)
 assert q.returncode!=0 and 'type' in q.stderr.lower()
 report=dict(function=p.FN,source_sha256=p.sha(p.O/'wrap-final-source.c'),cases_per_profile=len(corpus),native_executions=3*len(corpus),profiles=profiles,
  separate_TU_LTO_cases=len(corpus),wrong_arity_rejected=True,C_mutation_controls=controls,real_SDK_native32=True,strict_aliasing_and_trapping_UBSan=True,
  negative_global_gate=True,signed16_cursor_wrap=True,helper_mutable_table_and_index_reloads=True,
  unpassed_variadic_payload_and_home_mutations_qualified_only_in_guest=True,original_text_helper_not_executed_natively=True,
  source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='profiles'}),flush=True)
if __name__=='__main__':main()
