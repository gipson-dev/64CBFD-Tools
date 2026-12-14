"""Original ABI/data bindings and independent GNU relocation/carry layouts."""
from tools.tests.game_attached_owner_effect_150f0bec_match_qualify import *
from tools.tests.test_game_projected_packet_draw import native_command
def header():
    source=(O/'selected-v12.c').read_text();a=source.index('typedef struct {\n    u32 flags;\n    s32 field04;\n    s16 mode08, lifetime;',source.index('void func_150F0A24('));b=source.index('/* Create the attached effect',a)
    return '#include <ultra64.h>\n#include "structs.h"\ntypedef struct {f32 x,y,z;} EffectRayVector;\ns32 func_150ADA20(void);\n'+source[a:b]+'\nvoid func_150F0BEC(struct127 *);\n'
def body():
    source=(O/'selected-v12.c').read_text();a=source.index('void func_150F0BEC(');b=source.index('\ntypedef struct {',a);return source[a:b].rstrip()+'\n'
def main():
    dest=O/'interfaces-v16.json';assert not dest.exists();links=0;objs=(RAW,O/'original-v12.o',O/'selected-v12-generated.o');names={n for p in objs for rows in parse_object(p)[2].values()for _,n in rows}
    functions={n for p in objs for rows in parse_object(p)[2].values()for kind,n in rows if kind=='R_MIPS_26'}
    for layout,low in enumerate((0,0x7ffc,0x8000,0xfffc)):
        syms=dict(SYMBOLS)
        for i,n in enumerate(sorted(names)):syms[n]=(0x15700000 if n in functions else 0x80700000)+i*0x10000+low
        images=[]
        for j,p in enumerate(objs):
            offset=parse_object(p)[1][FN]['value'];script=O/('link-v16b-%d-%d.ld'%(layout,j));script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%(ENTRY-offset)+'\n'.join(n+' = 0x%X;'%syms[n]for n in sorted(names))+'\n')
            elf=O/('link-v16b-%d-%d.elf'%(layout,j));x=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(p)],cwd=C,capture_output=True,text=True);elf.with_suffix('.log').write_text(x.stdout+x.stderr);assert x.returncode==0 and not(x.stdout or x.stderr),x.stderr
            data=elf.read_bytes();at=elf_slot_offset(data,ENTRY,604);actual=struct.unpack('>151I',data[at:at+604]);assert actual==tuple(bound_blob(*payload(p,FN),syms));images.append(actual);links+=1
        assert normalized(images[0])==images[1]==images[2]
    specs={'root':'__builtin_types_compatible_p(__typeof__(func_150F0BEC),void(struct127*))','factory':'__builtin_types_compatible_p(__typeof__(func_15130280),void*(void*,u8,void*,s32,u8,s32))','rng':'__builtin_types_compatible_p(__typeof__(func_150ADA20),s32(void))','FRNG':'__builtin_types_compatible_p(__typeof__(func_150ADA68),f32(void))','copy':'__builtin_types_compatible_p(__typeof__(memcpy),void*(void*,const void*,u32))','descriptor_size':'sizeof(AttachedEffectDescriptor150F0BEC)==112','payload_size':'sizeof(AttachedEffectPayload150F0BEC)==20','payload_owner_type':'__builtin_types_compatible_p(__typeof__(((AttachedEffectPayload150F0BEC*)0)->owner),struct127*)'}
    for field,at in dict(flags=0,mode08=8,lifetime=0xa,color14=0x14,mode1D=0x1d,enabled1E=0x1e,scale=0x24,width=0x28,height=0x2c,position=0x30,velocity=0x3c,acceleration=0x48,field54=0x54,renderFlags=0x58,field5C=0x5c,startCallback=0x60,callback63=0x63,callback66=0x66,retained67=0x67,field68=0x68,retained6A=0x6a,field6C=0x6c).items():specs['descriptor_'+field]='__builtin_offsetof(AttachedEffectDescriptor150F0BEC,'+field+')=='+str(at)
    for field,at in dict(owner=0,identity=4,retained05=5,first=8,second=12,third=16).items():specs['payload_'+field]='__builtin_offsetof(AttachedEffectPayload150F0BEC,'+field+')=='+str(at)
    for field,at in dict(x_position=0x14,y_position=0x18,z_position=0x1c,unique_id=0x3b).items():specs['actual_owner_'+field]='__builtin_offsetof(struct127,'+field+')=='+str(at)
    pin=lambda k,v:'typedef char pin_'+k+'[('+v+')?1:-1];\n';source=header()+body()+'\nvoid typed_caller(struct127*p){func_150F0BEC(p);}\n';good=bad=0
    for opt in('-O0','-O2'):
        for label in('positive',*specs):
            p=O/('SDK-v16-'+opt[1:]+'-'+label+'.c');p.write_text(source+''.join(pin(k,('!('+v+')')if k==label else v)for k,v in specs.items()));x=subprocess.run(native_command(opt)+['-fno-builtin','-c',str(p),'-o',str(p.with_suffix('.o'))],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(x.stdout+x.stderr)
            if label=='positive':assert x.returncode==0 and not(x.stdout or x.stderr),x.stderr;good+=1
            else:assert x.returncode and x.stderr,label;bad+=1
    row=dict(passed=True,GNU_links=links,independent_carry_layouts=4,all151_rebased_normalizations_original_and_padded_equal=True,quiet_SDK_root_and_typed_caller_compiles=good,ABI_size_offset_and_member_rejections=bad,actual_struct127_factory_owner_reused=True,padding_offsets_concrete=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
