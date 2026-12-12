"""Three SDK32 translation units with literal connected-MIPS output vectors."""
from tools.tests.game_path_lengths_15020388_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import body
import re
def quiet(cmd,label):
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);log=O/(label+'.log');log.write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,(q.stdout+q.stderr)[-4000:])
def numbers(values):return'{'+','.join('0x%Xu'%v for v in values)+'}'
def make_vectors():
    truth,_=roots();rows=[];count=0;digest=hashlib.sha256()
    for c in cases():
        if c.seed%3:continue
        initial=fixture(c);m=run(truth,c);runtime=RECORDS+512*c.group+64*c.index
        values=[numbers([c.seed,c.count,c.pattern,c.flags,c.group,c.index,c.phase]),numbers(initial[KEYS+i]for i in range(256)),numbers(initial[runtime+i]for i in range(64)),numbers(m.memory[runtime+i]for i in range(64)),numbers(read(initial,ITEMS+4*i)for i in range(64)),numbers(read(m.memory,ITEMS+4*i)for i in range(64))]
        rows.append('{'+','.join(values)+'}');count+=1;digest.update(wire(m.memory))
    p=O/'native-vectors-v33.inc';assert not p.exists();p.write_text('static const struct Vector vectors[]={\n'+',\n'.join(rows)+'\n};\n')
    receipt=dict(passed=True,cases=count,header_bytes=p.stat().st_size,vector_SHA256=sha(p),logical_stream_SHA256=digest.hexdigest(),literal_original_connected_guest_outputs=True,source_installed=False,new_matching_credit=0);(O/'vectors-v33.json').write_text(json.dumps(receipt,indent=2)+'\n');return count
RUNTIME=r'''
#include "native-sdk-v33.h"
struct Vector{u32 args[7];u8 keys[256],initialRuntime[64],runtime[64];u32 initialItems[64],items[64];};
#include "native-vectors-v33.inc"
struct ItemBank{u32 before[4];f32 data[64];u32 after[4];};
struct KeyBank{u32 before[4];SequenceFrameKey49D30 data[32];u32 after[4];};
struct RecordBank{u32 before[4];SequenceRuntime49D30 data[2][8];u32 after[4];};
static struct ItemBank itemBank;static struct KeyBank keyBank;static struct RecordBank recordBank;
static u16 counts[2][32];static u8 countBefore[sizeof counts],keysBefore[256],recordsBefore[sizeof recordBank.data];
static u8 countTableBefore[8],recordTableBefore[8],keyTableBefore[240];
u16 *D_800C35C8[2];SequenceRuntime49D30 *D_800C3A50[2];u8 *D_800C3868[2][30];
static const struct Vector *currentVector;static u32 stage,error,continuations;
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static u32 same(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 0;return 1;}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static u16 be16(const u8*p){return(u16)(((u32)p[0]<<8)|p[1]);}
static void word(void*p,u32 v){u8*b=p;b[0]=v;b[1]=v>>8;b[2]=v>>16;b[3]=v>>24;}
static u32 readword(const void*p){const u8*b=p;return b[0]|((u32)b[1]<<8)|((u32)b[2]<<16)|((u32)b[3]<<24);}
__attribute__((noinline,noclone)) f32 sqrtf(f32 v){f32 out;__asm__("sqrtss %1,%0":"=x"(out):"x"(v));return out;}
s32 func_1501FFE8(f32(*matrix)[3],u8*keys,s32 frame,s32 count){
 u32 g=currentVector->args[4],i=currentVector->args[5];
 if(keys!=(u8*)keyBank.data||frame!=(s32)stage||count!=(s32)currentVector->args[1]||recordBank.data[g][i].cachedFrame!=255)error=1;
 stage++;return cbfd_coordinate_impl(matrix,keys,frame,count);
}
void cbfd_length_continue(s32 index,s32 group){if(index!=(s32)currentVector->args[5]||group!=(s32)currentVector->args[4])error=2;continuations++;}
static void setup(const struct Vector*v){
 u32 a,b,g=v->args[4],i=v->args[5];currentVector=v;stage=error=continuations=0;
 for(a=0;a<sizeof recordBank;a++)((u8*)&recordBank)[a]=(u8)(a*11+v->args[0]);
 for(a=0;a<sizeof keyBank;a++)((u8*)&keyBank)[a]=(u8)(a*17+v->args[0]);
 for(a=0;a<sizeof itemBank;a++)((u8*)&itemBank)[a]=(u8)(a*23+v->args[0]);
 for(a=0;a<2;a++){D_800C35C8[a]=counts[a];D_800C3A50[a]=recordBank.data[a];for(b=0;b<32;b++)counts[a][b]=(u16)(a*33+b+300);for(b=0;b<30;b++)D_800C3868[a][b]=0;}
 counts[g][i]=(u16)v->args[1];D_800C3868[g][i]=(u8*)keyBank.data;
 copy(keyBank.data,v->keys,256);
 for(a=0;a<24;a++){keyBank.data[a].x=(s16)be16(v->keys+8*a);keyBank.data[a].y=(s16)be16(v->keys+8*a+2);keyBank.data[a].z=(s16)be16(v->keys+8*a+4);keyBank.data[a].flag=be16(v->keys+8*a+6);}
 for(a=0;a<64;a++)word(itemBank.data+a,v->initialItems[a]);
 copy(&recordBank.data[g][i],v->initialRuntime,64);word(&recordBank.data[g][i].duration,be(v->initialRuntime));recordBank.data[g][i].items=(u32*)itemBank.data;
 copy(recordsBefore,recordBank.data,sizeof recordsBefore);copy(keysBefore,keyBank.data,256);copy(countBefore,counts,sizeof counts);
 copy(countTableBefore,D_800C35C8,8);copy(recordTableBefore,D_800C3A50,8);copy(keyTableBefore,D_800C3868,240);
}
static u32 check(const struct Vector*v,u32 kind){
 u32 a,g=v->args[4],i=v->args[5];SequenceRuntime49D30 expected;
 copy(&expected,v->runtime,64);word(&expected.duration,be(v->runtime));expected.items=(u32*)itemBank.data;
 copy(recordsBefore+(g*8+i)*64,&expected,64);
 if(error||stage!=(v->args[1]<2?0:v->args[1]-1)||continuations!=(kind?1:0))return 4;
 if(!same(recordBank.data,recordsBefore,sizeof recordsBefore)||!same(keysBefore,keyBank.data,256)||!same(countBefore,counts,sizeof counts))return 5;
 if(!same(countTableBefore,D_800C35C8,8)||!same(recordTableBefore,D_800C3A50,8)||!same(keyTableBefore,D_800C3868,240))return 5;
 for(a=0;a<64;a++)if(readword(itemBank.data+a)!=v->items[a])return 5;
 for(a=0;a<16;a++){
  if(((u8*)recordBank.before)[a]!=(u8)(a*11+v->args[0])||((u8*)recordBank.after)[a]!=(u8)((a+sizeof recordBank-16)*11+v->args[0]))return 5;
  if(((u8*)keyBank.before)[a]!=(u8)(a*17+v->args[0])||((u8*)keyBank.after)[a]!=(u8)((a+sizeof keyBank-16)*17+v->args[0]))return 5;
  if(((u8*)itemBank.before)[a]!=(u8)(a*23+v->args[0])||((u8*)itemBank.after)[a]!=(u8)((a+sizeof itemBank-16)*23+v->args[0]))return 5;
 }return 0;
}
__attribute__((used,externally_visible)) int cbfd_native_run(void){
 u32 n,kind,rc;for(n=0;n<sizeof vectors/sizeof vectors[0];n++)for(kind=0;kind<3;kind++){
  const struct Vector*v=vectors+n;setup(v);
  if(kind)cbfd_length_caller((s32)v->args[5],(s32)v->args[4],kind==2);else func_15020388((s32)v->args[5],(s32)v->args[4]);
  rc=check(v,kind);if(rc)return rc;
 }return 0;
}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''
def main():
    dest=O/'native-v33.json';assert not dest.exists();count=make_vectors();text=(O/'candidate-v29.c').read_text();root=body(text,FN);child=body(text,HELPER)
    defs=[]
    for name in('SequenceRuntime49D30','SequenceFrameKey49D30'):
        match=re.findall(r'typedef struct\s*\{[^}]*\}\s*'+name+r';',text);assert len(match)==1;defs.append(match[0])
    header='#include <ultra64.h>\n#include "structs.h"\n'+''.join(defs)+'''
extern u16 *D_800C35C8[2];extern SequenceRuntime49D30 *D_800C3A50[2];extern u8 *D_800C3868[2][30];
void func_15020388(s32,s32);s32 func_1501FFE8(f32(*)[3],u8*,s32,s32);
s32 cbfd_coordinate_impl(f32(*)[3],u8*,s32,s32);void cbfd_length_caller(s32,s32,s32);void cbfd_length_continue(s32,s32);
_Static_assert(sizeof(void*)==4&&sizeof(SequenceRuntime49D30)==64&&sizeof(SequenceFrameKey49D30)==8,"SDK32 path views");
_Static_assert(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__,"Explicit native scalar codec is i386 little endian");
'''
    (O/'native-sdk-v33.h').write_text(header);rootfile=O/'native-root-v33.c';rootfile.write_text('#include "native-sdk-v33.h"\n'+root.replace('void '+FN,'__attribute__((noinline,noclone)) void '+FN,1))
    helper=O/'native-helper-v33.c';helper.write_text('#include "native-sdk-v33.h"\n'+child.replace(HELPER,'cbfd_coordinate_impl',1)+'''
__attribute__((noinline,noclone)) void cbfd_length_caller(s32 index,s32 group,s32 indirect){
 void(*selected)(s32,s32)=func_15020388;if(indirect)selected(index,group);else func_15020388(index,group);cbfd_length_continue(index,group);
}
''')
    driver=O/'native-driver-v33.c';driver.write_text(RUNTIME)
    mutations={
      'count-gate':('>= 2','>= 3'),
      'cache-before-child':('cachedFrame = 255','cachedFrame = 254'),
      'cubic-sign':('points[0][axis] * -0.5f','points[0][axis] * 0.5f'),
      'quadratic-scale':('points[1][axis] * -2.5f','points[1][axis] * -2.0f'),
      'parameter-step':('parameter += 0.01f','parameter += 0.02f'),
      'sample-Z':('positions[sample][2] = base[2]','positions[sample][2] = base[1]'),
      'duration-store':('duration = total','duration = 0.0f'),
      'final-table-store':('items)[frame] = total;\n        D_','items)[frame] = 0.0f;\n        D_'),
    }
    profiles={};controls=[]
    for label,opt,lto in(('O0','-O0',False),('O2','-O2',True),('O3','-O3',True)):
        flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns']+(['-flto','-Werror=lto-type-mismatch']if lto else[]);objects=[]
        for part,path in(('root',rootfile),('helper',helper),('driver',driver)):
            obj=O/('native-v33-'+label+'-'+part+'.o');quiet(flags+['-c',str(path),'-o',str(obj)],'native-v33-'+label+'-'+part);objects.append(obj)
        exe=O/('native-v33-'+label);quiet(flags+list(map(str,objects))+['-o',str(exe)],'native-v33-'+label+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.returncode)
        profiles[label]=dict(LTO=lto,SDK32_TUs=3,cases=count,calls=3*count,strict_aliasing=True,UBSan_traps=True);print(json.dumps(dict(stage='native pass',profile=label,cases=count,calls=3*count)),flush=True)
        if label=='O2':
            for name,(old,new)in mutations.items():
                assert old in root,name;path=O/('native-control-v33-'+name+'.c');path.write_text('#include "native-sdk-v33.h"\n'+root.replace(old,new,1));obj=path.with_suffix('.o');binary=path.with_suffix('.elf')
                quiet(flags+['-c',str(path),'-o',str(obj)],'native-control-v33-'+name+'-compile');quiet(flags+[str(obj),*map(str,objects[1:])]+['-o',str(binary)],'native-control-v33-'+name+'-link');q=subprocess.run([str(binary)],capture_output=True);assert q.returncode in(4,5)and not(q.stdout or q.stderr),(name,'ineffective/undefined control',q.returncode);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,profiles=profiles,cases=count,total_positive_calls=count*9,source_and_connected_child_verbatim_except_entry_attributes_name=True,all_distance_float_bits_literal=True,no_NaN_or_pointer_masks=True,scalar_codec_explicit_for_native_endian=True,whole_item_key_count_record_and_global_pointer_canaries_checked=True,effective_defined_controls=controls,vector_SHA256=sha(O/'native-vectors-v33.inc'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
