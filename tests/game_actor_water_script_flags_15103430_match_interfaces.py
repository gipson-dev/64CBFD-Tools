"""SDK32 callback-word ABI, actual actor fields and GNU relocation layouts."""
from tools.tests.game_actor_water_script_flags_15103430_match_qualify import *
from tools.tests.test_game_projected_packet_draw import native_command
def header():
    return '#include <ultra64.h>\n#include <stdarg.h>\n#include "structs.h"\nextern s32 D_800BE9F0,D_800D3840,D_800D2F60[];\nextern s32 (*D_80088498[])(s32,s32,s32*);\ns32 func_1509BE40(s32,...);\nvoid func_15103430(s32);\nvoid func_15130230(s32,s32);\nextern void (*D_80089670[])();\nextern u8 *D_800B0DF0;\n'
def body():
    s=(O/'selected-v12.c').read_text();return s[s.index('void func_15103430('):]
def main():
    dest=O/'interfaces-v16.json';assert not dest.exists();objs=(RAW,O/'original-v12.o',O/'selected-v12-generated.o');names={n for p in objs for rows in parse_object(p)[2].values()for _,n in rows};funcs={n for p in objs for rows in parse_object(p)[2].values()for kind,n in rows if kind=='R_MIPS_26'};links=0
    assert tuple(bound_blob(*payload(B/'conker/build/src/game_C8950.c.o','func_1509BE40'),SYMBOLS))==struct.unpack('>92I',(O/'original-func_1509BE40.bin').read_bytes())
    for layout,low in enumerate((0,0x7ff4,0x7ffc,0x8000,0xfffc)):
        syms=dict(SYMBOLS)
        for i,n in enumerate(sorted(names)):syms[n]=(0x15700000 if n in funcs else 0x80700000)+i*0x10000+low
        images=[]
        for j,p in enumerate(objs):
            off=parse_object(p)[1][FN]['value'];script=O/('link-v16-%d-%d.ld'%(layout,j));script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%(ENTRY-off)+'\n'.join(n+' = 0x%X;'%syms[n]for n in sorted(names))+'\n');elf=script.with_suffix('.elf');q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(p)],cwd=C,capture_output=True,text=True);script.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            data=elf.read_bytes();at=elf_slot_offset(data,ENTRY,596);actual=struct.unpack('>149I',data[at:at+596]);assert actual==tuple(bound_blob(*payload(p,FN),syms));images.append(actual);links+=1
        assert normalized(images[0])==images[1]==images[2]
    specs={'root':'__builtin_types_compatible_p(__typeof__(func_15103430),void(s32))','query':'__builtin_types_compatible_p(__typeof__(func_1509BE40),s32(s32,...))','caller':'__builtin_types_compatible_p(__typeof__(func_15130230),void(s32,s32))','word32':'sizeof(s32)==4','pointer32':'sizeof(void*)==4','actor_fits':'sizeof(struct108)<=4096','record_fits':'sizeof(struct127)<=4096','actor_flags_offset':'__builtin_offsetof(struct108,unk84)==132','actor_tag_offset':'__builtin_offsetof(struct108,unk23D)==573','actor_record_offset':'__builtin_offsetof(struct108,unk3D0)==976','water_offset':'__builtin_offsetof(struct127,in_water)==173','flags_type':'__builtin_types_compatible_p(__typeof__(((struct108*)0)->unk84),s32)','tag_type':'__builtin_types_compatible_p(__typeof__(((struct108*)0)->unk23D),u8)','record_type':'__builtin_types_compatible_p(__typeof__(((struct108*)0)->unk3D0),struct127*)','water_type':'__builtin_types_compatible_p(__typeof__(((struct127*)0)->in_water),u8)','old_callback_compatible':'__builtin_types_compatible_p(__typeof__(D_80089670[0]),void(*)(s32))','provider':'__builtin_types_compatible_p(__typeof__(D_80088498[0]),s32(*)(s32,s32,s32*))'}
    source=header()+body()+'\nvoid typed_call(struct108 *actor){void(*cb)(s32)=func_15103430;cb((s32)actor);}\n';good=bad=0
    for opt in('-O0','-O2'):
        for label in('positive',*specs):
            p=O/('SDK-v16-'+opt[1:]+'-'+label+'.c');p.write_text(source+''.join('typedef char pin_'+k+'[('+('!('+v+')'if k==label else v)+')?1:-1];\n'for k,v in specs.items()));q=subprocess.run(native_command(opt)+['-fno-builtin','-c',str(p),'-o',str(p.with_suffix('.o'))],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            if label=='positive':assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;good+=1
            else:assert q.returncode and q.stderr,label;bad+=1
    row=dict(passed=True,GNU_links=links,independent_layouts=5,all149_words_original_padded_and_raw_transport_equal=True,quiet_SDK_typed_caller_compiles=good,ABI_size_offset_rejections=bad,root_word_ABI_matches_existing_integer_dispatcher=True,existing_no_prototype_callback_type_compatible_with_word_signature=True,actual_struct108_and_struct127_fields_reused=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
