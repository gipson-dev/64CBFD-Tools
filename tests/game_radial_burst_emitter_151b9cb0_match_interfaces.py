"""Actual SDK layout, callback and 17-word local callee contract."""
from tools.experiments.game_radial_burst_emitter_151b9cb0_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os
SELECTED=O/'candidate-v10.c';RAW=O/'candidate-v10-owner.o'
def root():return definition(SELECTED.read_text(),FN)
def prefix():
    s=SELECTED.read_text();a=s.index('typedef struct {');z=s.index('void *func_15167A68',a)
    return '#include <ultra64.h>\n#include "structs.h"\n'+s[a:z]+definition(s,'func_151B9690').split('{',1)[0].strip()+';\nextern s32 D_800BE9E4;\nvoid func_1516972C(struct102 *);\n'
def main():
    dest=O/'interfaces-v17.json';assert not dest.exists()
    ret=definition((B/'conker/src/game_1944C0.c').read_text(),'func_1516972C').split('{',1)[0].strip()+';'
    assert ret=='void func_1516972C(struct102 *arg0);'
    elf=(B/'conker/build/conker.us.elf').read_bytes();rom=(R/'conker/conker.us.bin').read_bytes();address=0x8008B4A8+7*52
    assert address==0x8008B614 and elf[elf_slot_offset(elf,address,4):][:4]==rom[0x2300D4:0x2300D8]==struct.pack('>I',0x151B9CB0)
    parent=rom[0x194570:0x194698];assert len(parent)==296 and elf[elf_slot_offset(elf,0x151670C0,296):][:296]==parent
    (O/'original-parent-v17.bin').write_bytes(parent)
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(s16)==2','sizeof(u8)==1','sizeof(f32)==4','((s32)-1)<0','((u32)-1)==0xffffffffUL','sizeof(struct115)==52','sizeof(RadialBurstEmitter1E6B40)==44']
    fields=dict(kind=0,owner=1,view=12,positionAddress=16,textureIndex=20,orientation=21,x=22,y=24,z=26,verticalBase=28,verticalRange=30,speedBase=32,speedRange=34,packedHigh=36,size=38,burstCount=40,remaining=42)
    pins+=['((u32)&((RadialBurstEmitter1E6B40*)0)->%s)==%d'%(n,v)for n,v in fields.items()]
    pins+=['((u32)&((struct115*)0)->unk0)==0']
    checks='\nvoid pins(void){'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    common=prefix()+root()+'\n'+ret+'\nvoid typed_install(struct115 *table){table[7].unk0=func_151B9CB0;}\n'
    cases={'positive':common+checks}
    bad={'root_return':'s32 func_151B9CB0(struct102 *);','root_other_record':'void func_151B9CB0(RadialBurstEmitter1E6B40 *);','root_const':'void func_151B9CB0(const struct102 *);','clock_byte':'extern u8 D_800BE9E4;','clock_int':'extern int D_800BE9E4;','retire_word':'void func_1516972C(s32);','retire_return':'s32 func_1516972C(struct102 *);'}
    signature=definition(SELECTED.read_text(),'func_151B9690').split('{',1)[0].strip()+';'
    bad.update(spawn_vertical_narrow=signature.replace('s32 verticalBase','s16 verticalBase'),spawn_range_narrow=signature.replace('s32 verticalRange','s16 verticalRange'),spawn_heading_double=signature.replace('f32 heading','f64 heading'),spawn_owner_int=signature.replace('s32 owner','int owner'),spawn_unsigned_coordinates=signature.replace('s16 x','u16 x'))
    for n,decl in bad.items():cases['bad_'+n]=common+'\n'+decl+'\n'
    for i,p in enumerate(pins):cases['bad_pin_%d'%i]=common+checks.replace(p,'('+p+')==0',1)
    cc=next(r for r in json.loads((O/'candidate-v10-commands.json').read_bytes())['executed_raw_stages']if r[0].endswith('/cc'));ido=cc[:cc.index('-o')];results=[]
    for label,flags,cwd in(('ido',ido,C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=2','-fno-diagnostics-show-caret','-c'],R)):
      for n,body in cases.items():
        p=O/('abi-v17-'+label+'-'+n+'.c');assert not p.exists();p.write_text(body);obj=p.with_suffix('.o');rel=lambda p:Path(os.path.relpath(p,cwd)).as_posix()
        q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
        assert(q.returncode==0)==(n=='positive'),(label,n,(q.stdout+q.stderr)[-3000:])
        if n=='positive':assert not(q.stdout or q.stderr),q.stdout+q.stderr
        results.append(dict(compiler=label,case=n,exit=q.returncode))
    row=dict(passed=True,SDK_pins=len(pins),effective_rejects=2*(len(cases)-1),SDK_long32_not_int=True,actual_44_byte_emitter_layout=True,actual_struct115_52_byte_primary_update_slot=True,descriptor_index7_at_8008B614_literal=True,actual_74_word_parent_current_linked_literal=True,retire_declaration_from_actual_C_definition=True,local_17_word_contract_preserves_full_scaled_vertical_arguments=True,historical_unused_parameter_type_and_return_not_proved=True,compiles=results,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
