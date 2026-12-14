"""Four-TU SDK32 execution with guest-checked vectors and defined-byte masks."""
from tools.tests.game_extended_point_effect_1513a24c_match_model import *
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START

def header():
    text=(O/'selected-v16.c').read_text();stop=text.index('} ExtendedPointConfiguration161520;');start=text.rfind('typedef struct {',0,stop);end=text.index('/* Build the selected point effect',stop)
    position='typedef struct { f32 x, y, z; } Position161520;';assert position in text
    decl=next(s for s in text.splitlines()if s.startswith('void func_1513A24C(')and s.endswith(';'))
    return '#include <ultra64.h>\n'+position+'\n'+text[start:end]+'\nextern s32 D_800BE9F0;extern u8 D_800BE616;\n'+decl+'\n'+r'''
typedef char layout[(sizeof(void*)==4&&sizeof(Position161520)==12&&sizeof(ExtendedPointConfiguration161520)==68&&sizeof(PointModifier161520)==12&&sizeof(PointChoiceTable161520)==8&&__builtin_offsetof(ExtendedPointConfiguration161520,identity)==64&&__builtin_offsetof(PointModifier161520,value)==4&&__builtin_offsetof(PointModifier161520,command)==6&&__builtin_offsetof(PointModifier161520,count)==8)?1:-1];
extern const u8 native_vectors[],native_vectors_end[];extern const u8*currentRow;extern u32 stepIndex;
static inline u32 word(const u8*p){return(u32)p[0]|(u32)p[1]<<8|(u32)p[2]<<16|(u32)p[3]<<24;}
static inline void store(u32 address,u32 value){__builtin_memcpy((void*)address,&value,4);}
__attribute__((noreturn))void fail(void);
'''

PROVIDERS=r'''#include "native-v21b.h"
static const u32 opaque[]={0,0x80000000,1,0x80000001,0x00800000,0x80800000,0x3F800000,0xBF800000,0x3EAAAAAB,0xBEAAAAAB,0x7F7FFFFF,0xFF7FFFFF,0x7F800000,0xFF800000,0x7FC12345,0x7FA54321,0xFFFFFFFF};
static void effect(u32 ordinal,ExtendedPointConfiguration161520*cfg,PointModifier161520*aux){u32 mutation=word(currentRow+8),seed=word(currentRow+4),i,v;
 store(0x80060000,word((u8*)0x80060000)^0x13579BDF^ordinal);
 if(ordinal==1&&(mutation&1)){
  for(i=0;i<6;i++)store(0x800A4938+4*i,opaque[(seed+i+9)%17]);
  for(i=0;i<4;i++){u16 item=(u16)(0xFF00+i);__builtin_memcpy((void*)(0x800A4258+2*i),&item,2);}
  D_800BE616^=255;D_800BE9F0=59;*(u8*)0x80020128^=255;
  for(i=0;i<3;i++)store(0x80010000+4*i,opaque[(seed+i+11)%17]);
 }
 if(ordinal==1&&(mutation&2)){cfg->identity^=0x5A;aux->kind=9;if(word(currentRow+12)==1){v=0xA1B2C3D4;__builtin_memcpy(&aux->count,&v,4);}}
}
void func_1515080C(ExtendedPointConfiguration161520*cfg,s32*selectors,f32*scales,s32 limit,PointModifier161520*aux,s32 bytes,u8 command,u8 mode,s8 variant,void*transform,f32 speed,u8 active,u8 enabled,u8 channel,s32 context){
 u32 i,speedBits;u32 values[15];const u8*expected=currentRow+64;__builtin_memcpy(&speedBits,&speed,4);
 values[0]=1;values[1]=(u32)selectors;values[2]=(u32)scales;values[3]=(u32)limit;values[4]=2;values[5]=(u32)bytes;values[6]=command;values[7]=mode;values[8]=(u32)(s32)variant;values[9]=(u32)transform;values[10]=speedBits;values[11]=active;values[12]=enabled;values[13]=channel;values[14]=(u32)context;
 if(stepIndex++||!cfg||!aux||cfg==(void*)aux||((u32)cfg&3)||((u32)aux&3))fail();
 for(i=0;i<15;i++)if(values[i]!=word(expected+4*i))fail();
 for(i=0;i<65;i++)if(((const u8*)cfg)[i]!=currentRow[124+i])fail();
 for(i=0;i<12;i++)if((i<4||(word(currentRow+12)==1&&i!=7))&&((const u8*)aux)[i]!=currentRow[192+i])fail();
 effect(1,cfg,aux);
}
void func_15133E3C(s32 value,u8 command){if(stepIndex++!=1||value||command!=69)fail();effect(2,0,0);}
'''

DRIVER=r'''#include "native-v21b.h"
const u8*currentRow;u32 stepIndex;
__attribute__((noreturn))void fail(void){__asm__ volatile("int $0x80"::"a"(1),"b"(1));__builtin_unreachable();}
extern u32 map_guest(void);
__asm__(".text\n.globl map_guest\nmap_guest:\npush %ebx\npush %esi\npush %edi\npush %ebp\nmov $192,%eax\nmov $0x80000000,%ebx\nmov $0x2000000,%ecx\nmov $3,%edx\nmov $0x32,%esi\nmov $-1,%edi\nxor %ebp,%ebp\nint $0x80\npop %ebp\npop %edi\npop %esi\npop %ebx\nret\n");
typedef void(*Root)(Position161520*,s32*,f32*,s32,f32,u8,u8,u8*,void*,u8,s32);
static Root volatile indirect=func_1513A24C;
static const u8*prepare(const u8*b){u32 i,j,n=word(currentRow+16);for(i=0;i<n;i++){
 u32 address=word(b),size=word(b+4),init=word(b+8),delta=word(b+12);u8*p=(u8*)address,*q=(u8*)(address+0x1000000);b+=16;
 for(j=0;j<size;j++)p[j]=q[j]=0xA5;
 for(j=0;j<init;j++,b+=8){u32 off=word(b);if(off>=size)fail();p[off]=q[off]=(u8)word(b+4);}
 for(j=0;j<delta;j++,b+=8){u32 off=word(b);if(off>=size)fail();q[off]=(u8)word(b+4);}}return b;}
static void compare(const u8*b){u32 i,j,n=word(currentRow+16);for(i=0;i<n;i++){
 u32 address=word(b),size=word(b+4),init=word(b+8),delta=word(b+12);u8*p=(u8*)address,*q=(u8*)(address+0x1000000);
 for(j=0;j<size;j++)if(p[j]!=q[j])fail();b+=16+8*(init+delta);}}
static int run(void){u32 index,route,j,n=word(native_vectors+4),a[11];const u8*row=native_vectors+8;f32 scale;
 if(word(native_vectors)!=0x3038334E||map_guest()!=0x80000000)return 90;
 for(index=0;index<n;index++){
 currentRow=row;for(j=0;j<11;j++)a[j]=word(row+20+4*j);__builtin_memcpy(&scale,&a[4],4);
 for(route=0;route<2;route++){
 stepIndex=0;if(prepare(row+204)!=row+word(row))return 91;
 if(route)indirect((Position161520*)a[0],(s32*)a[1],(f32*)a[2],(s32)a[3],scale,(u8)a[5],(u8)a[6],(u8*)a[7],(void*)a[8],(u8)a[9],(s32)a[10]);
 else func_1513A24C((Position161520*)a[0],(s32*)a[1],(f32*)a[2],(s32)a[3],scale,(u8)a[5],(u8)a[6],(u8*)a[7],(void*)a[8],(u8)a[9],(s32)a[10]);
 if(stepIndex!=2)return 92;compare(row+204);
 }row+=word(row);
 }return row!=native_vectors_end;}
'''

def reverse_cells(memory,cells):
    m=dict(memory)
    for at,n in cells:
        block=bytes(memory[at+j]for j in range(n))[::-1]
        for j,v in enumerate(block):m[at+j]=v
    return m

def blocks(initial,final):
    keys=sorted(initial);assert keys==sorted(final);segments=[];start=last=keys[0]
    for at in keys[1:]:
        if at!=last+1:segments.append((start,last+1));start=at
        last=at
    segments.append((start,last+1));out=bytearray()
    for start,end in segments:
        init=[(a-start,initial[a])for a in range(start,end)if initial[a]!=0xA5];delta=[(a-start,final[a])for a in range(start,end)if final[a]!=initial[a]]
        out+=struct.pack('<4I',start,end-start,len(init),len(delta))
        for pair in init+delta:out+=struct.pack('<2I',*pair)
    return bytes(out),len(segments)

def vectors():
    out=bytearray(b'N380'+bytes(4));count=0;truth=programs()[1]
    fields=[(i,4)for i in(0,4,8,12,16,28,32,36,40,48,52,56,60)]+[(i,2)for i in(20,22,24,26,44,46)]
    cells={(POINT+4*i,4)for i in range(3)}|{(GLOBALS+4*i,4)for i in range(6)}|{(TABLE+2*i,2)for i in range(4)}|{(MARK,4),(LEVEL,4)}
    for base in cases():
        c=replace(base,alias=0,mutation=base.mutation&3);m=check(truth,c);initial=reverse_cells(public(m.initial),cells);final=reverse_cells(public(m.memory),cells)
        packet,aux=m.packet_observations[0];packet=bytearray(packet);aux=bytearray(aux)
        for at,n in fields:packet[at:at+n]=packet[at:at+n][::-1]
        for at,n in((0,4),(4,2),(8,4)):aux[at:at+n]=aux[at:at+n][::-1]
        memory,nblocks=blocks(initial,final);args=list(m.calls[0][1]);args[0]=1;args[4]=2
        row=bytearray(struct.pack('<5I',204+len(memory),c.seed,c.mutation,c.kind,nblocks));row+=struct.pack('<11I',*arguments(c));row+=struct.pack('<15I',*args);row+=packet+aux+memory
        assert len(row)==struct.unpack_from('<I',row)[0];out+=row;count+=1
    struct.pack_into('<I',out,4,count);p=O/'native-vectors-v21b.bin';assert not p.exists();p.write_bytes(out);return dict(vectors=count,bytes=len(out),SHA256=sha(p))

def executable_entry(path):
    data=path.read_bytes();h=struct.unpack_from('<16sHHIIIIIHHHHHH',data);assert h[0][:6]==b'\x7fELF\x01\x01';matches=[]
    for i in range(h[10]):
        ph=struct.unpack_from('<8I',data,h[5]+i*h[9])
        if ph[0]==1 and ph[2]<=h[4]<ph[2]+ph[5]:matches.append(bool(ph[6]&1))
    assert len(matches)==1;return matches[0]

def main():
    dest=O/'native-v21b.json';assert not dest.exists();counts=vectors();text=(O/'selected-v16.c').read_text();a,b=function_span(text,FN);body=text[a:b]
    asm='.pushsection .rodata\n.balign 4\n.globl native_vectors\nnative_vectors:\n.incbin '+json.dumps(str(O/'native-vectors-v21b.bin'))+'\n.globl native_vectors_end\nnative_vectors_end:\n.popsection\n'
    for n,s in {'native-v21b.h':header(),'native-driver-v21b.c':DRIVER+'\n'+START.replace('void _start(void)','__attribute__((force_align_arg_pointer))void _start(void)'),'native-providers-v21b.c':PROVIDERS,'native-data-v21b.c':'#include "native-v21b.h"\n__asm__('+json.dumps(asm)+');\n'}.items():p=O/n;assert not p.exists();p.write_text(s)
    controls={
        'choice':body.replace('choices.values[index]','choices.values[index ^ 1]'),
        'kind':body.replace('case 13:','case 12:'),
        'level':body.replace('D_800BE9F0 == 60','D_800BE9F0 == 59'),
        'signed-zero':body.replace('packet.scaleRange *= scale;','packet.scaleRange = 0.0f;'),
        'identity':body.replace('packet.identity = identity;','packet.identity = identity & 127;'),
        'command-byte':body.replace('modifier.command = 6;','modifier.command = 5;'),
        'variant':body.replace('variant = -1;','variant = 0;'),
        'context-width':body.replace('    func_1515080C(','    context = (u16)context;\n    func_1515080C('),
        'enable':body.replace('D_800BE616 ? 1 : 0','D_800BE616 == 1 ? 1 : 0'),
        'final-command':body.replace('func_15133E3C(0, 0x45);','(void)0;'),
    }
    profiles={};effective=[];anchors={n:SYMBOLS[n]for n in('D_800A4258','D_800A4938','D_800A493C','D_800A4940','D_800A4944','D_800A4948','D_800A494C','D_800BE9F0','D_800BE616')}
    for name,code,opt,lto in [('O0',body,'-O0',False),('O2-LTO',body,'-O2',True),('O3-LTO',body,'-O3',True)]+[(n,s,'-O2',True)for n,s in controls.items()]:
        root=O/('native-root-v21b-'+name+'.c');exe=O/('native-v21b-'+name+'.exe');assert not root.exists();root.write_text('#include "native-v21b.h"\n'+code+'\n')
        cmd=native_command(opt)+['-fstrict-aliasing','-Werror=lto-type-mismatch']+(['-flto']if lto else[])+[str(root),str(O/'native-providers-v21b.c'),str(O/'native-driver-v21b.c'),str(O/'native-data-v21b.c')]+['-Wl,--defsym,%s=0x%X'%(n,v)for n,v in anchors.items()]+['-o',str(exe)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/('native-compile-v21b-'+name+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(name,q.stdout+q.stderr);assert executable_entry(exe)
        q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=40);assert not(q.stdout or q.stderr)
        if name in controls:assert code!=body and q.returncode==(92 if name=='final-command'else 1),('Ineffective semantic source control',name,q.returncode);effective.append(name)
        else:assert q.returncode==0,(name,q.returncode);profiles[name]=dict(vectors=counts['vectors'],entry_calls=2*counts['vectors'],separate_TUs=4)
        print(json.dumps(dict(profile_or_control=name,exit=q.returncode)),flush=True)
    row=dict(passed=True,**counts,total_native_entry_calls=6*counts['vectors'],profiles=profiles,effective_source_controls=effective,
        SDK32_strict_aliases_UBSan_fatal_LTO_types=True,all_vectors_fresh_original_guest_checked=True,
        all_defined_packet_and_modifier_bytes_checked=True,native_uninitialized_padding_or_optional_bytes_not_read=True,
        complete_public_memory_and_canaries_checked=True,private_expected_mirror_not_exposed=True,
        native_public_alias_and_guest_home_mutations_excluded=True,finite_binary32_scale_domain=True,
        both_provider_contracts_typed_and_stubs_not_executed=True,all_entry_points_executable=True,source_installed=False,new_matching_credit=0)
    assert counts['SHA256']=='078edf9433f896fd4ea65fed573a9a780998a20277b3813b234fc15119022689'
    row.update(previous_final_command_control_exit92_is_expected_missing_call_gate=True,all_fresh_native_vectors_equal_independently_pinned_guest_stream=True)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
