"""Qualify the actual SDK word types, player layout and descriptor callback."""
from tools.tests.game_region_motion_callback_150c79bc_match_objects import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os
def prefix():return SELECTED.read_text().split('extern u8 *D_800D2E4C;',1)[0]
def root():return definition(SELECTED.read_text(),FN)
def main():
    dest=O/'interfaces-v29.json';assert not dest.exists()
    providers=[]
    for n,path in(('func_1000D96C','conker/src/init_B1B0.c'),('func_1000DE1C','conker/src/init_B1B0.c'),('func_150489B0','conker/src/game_75E60.c'),('func_15048A40','conker/src/game_75E60.c'),('func_15179FE0','conker/src/game/generated_1A7260.c')):
        providers.append(definition((B/path).read_text(),n).split('{',1)[0].strip()+';')
    caller=(B/'conker/src/game/generated_1A1E50.c').read_text();assert 'typedef void (*FrameLayerCallback)(s32);'in caller and 'D_8008CD04[((u8 *)D_800B0DF0)[0xB]](view);'in caller
    elf=(B/'conker/build/conker.us.elf').read_bytes();table=elf[elf_slot_offset(elf,0x8008CD04,112):][:112]
    assert struct.unpack_from('>I',table,8*4)[0]==ENTRY
    assert (R/'conker/conker.us.bin').read_bytes()[0x2317c4:0x231834]==table
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(f32)==4','sizeof(s16)==2','sizeof(u16)==2','sizeof(s8)==1','sizeof(u8)==1','((s32)-1)<0','((u32)-1)==0xffffffffUL','sizeof(struct108)==0x9a0','__builtin_offsetof(struct108,unk2F8)==0x2f8','__builtin_offsetof(struct108,unk2FC)==0x2fc','__builtin_offsetof(struct108,unk300)==0x300']
    # The SDK-compatible offset expression also works in the retail IDO CFE.
    pins=[p.replace('__builtin_offsetof(struct108,','((u32)&((struct108*)0)->').replace(')==0x',')==0x')for p in pins]
    checks='\nvoid pins(void){'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    common=prefix()+root()+'\n'+'\n'.join(providers)+'\ntypedef void(*FrameLayerCallback)(s32);\nFrameLayerCallback table[28];\nvoid typed_install(void){table[8]=func_150C79BC;}\n'
    cases={'positive':common+checks}
    bad={'root_return':'s32 func_150C79BC(s32);','root_pointer':'void func_150C79BC(struct108*);','root_int_word':'void func_150C79BC(int);','context_bytes':'extern u8*D_800DBFF0;','gate_byte':'extern u8 D_800887F4;','rng_unsigned':'u32 func_150ADA20(void);','trig_double':'double func_150489B0(u8);','trig_word_arg':'f32 func_15048A40(s32);','transition_int_word':'void func_1000D96C(int,s32,s32);','constructor_X_word':'void func_15179FE0(u8,s32,s16,s16,s8,u16,u16,u8,u8,u8,s32);','constructor_speed_unsigned':'void func_15179FE0(u8,s16,s16,s16,u8,u16,u16,u8,u8,u8,s32);','constructor_category_int':'void func_15179FE0(u8,s16,s16,s16,s8,u16,u16,u8,u8,u8,int);'}
    for n,decl in bad.items():cases['bad_'+n]=common+'\n'+decl+'\n'
    for i,p in enumerate(pins):cases['bad_pin_%d'%i]=common+checks.replace(p,'('+p+')==0',1)
    cc=next(r for r in json.loads((O/'candidate-v22-commands.json').read_bytes())['executed_raw_stages']if r[0].endswith('/cc'));ido=cc[:cc.index('-o')];results=[]
    for label,flags,cwd in(('ido',ido,C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=2','-fno-diagnostics-show-caret','-c'],R)):
        for n,code in cases.items():
            p=O/('abi-v29-'+label+'-'+n+'.c');assert not p.exists();p.write_text(code);obj=p.with_suffix('.o');rel=lambda q:Path(os.path.relpath(q,cwd)).as_posix()
            q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(n=='positive'),(label,n,(q.stdout+q.stderr)[-3000:])
            if n=='positive':assert not(q.stdout or q.stderr),q.stdout+q.stderr
            results.append(dict(compiler=label,case=n,exit=q.returncode))
    row=dict(passed=True,SDK_pins=len(pins),effective_rejects=2*(len(cases)-1),SDK_long32_not_int=True,actual_0x9a0_context_and_three_float_fields=True,actual_28_entry_table_and_word_callback_types=True,target_is_table_index8=True,provider_declarations_from_actual_C_definitions=True,compiles=results,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
