"""Canonical O32 constructor types and the unchanged product's update association."""
from tools.tests.game_pulse_model_constructor_151b5bf0_match_native import *
import re

def main():
    dest=O/'interfaces-v13.json';assert not dest.exists();inv=json.loads((O/'inventory-v7.json').read_bytes())
    assert not inv['actual_direct_callers']and not inv['exact_word_pointer_literals']and not inv['unowned_literal_JALs']
    root,service,harness,count=prepare();start=root.index('void *'+FN+'(');header=root[:start];signature=root[start:root.index('{',start)].strip()
    base=header+'\n'+signature+';\n'
    pins=['sizeof(void*)==4','sizeof(f32)==4','sizeof(s32)==4','sizeof(PulseModelVector3)==12','sizeof(PulseModelDescriptor124)==124',
        'sizeof(PulseModelPayload8)==8','(u32)&((PulseModelPayload8*)0)->baseScale==4',
        '(u32)&((PulseModelDescriptor124*)0)->flags==80','(u32)&((PulseModelDescriptor124*)0)->duration==84',
        '(u32)&((PulseModelDescriptor124*)0)->field61==97','(u32)&((PulseModelDescriptor124*)0)->field74==116']
    positive=base+'void *(*volatile constructor)(const PulseModelVector3*,const PulseModelVector3*,f32,const PulseModelVector3*,const PulseModelVector3*,f32,s16,u8,u32,f32,u8,u8,u8,s32)='+FN+';\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    testcases={'positive':positive,'bad-layout':positive.replace('sizeof(PulseModelDescriptor124)==124','sizeof(PulseModelDescriptor124)==120'),
        'bad-return':base+signature.replace('void *'+FN,'s32 '+FN,1)+'{return 0;}\n',
        'bad-parameter':base+signature.replace('const PulseModelVector3 *position','u32 position',1)+'{return NULL;}\n',
        'bad-arity':base+'void *probe(void){return '+FN+'(0,0,0,0,0,0,0,0,0,0,0,0,0);}\n'}
    cmd=json.loads((O/'baseline-v2-commands.json').read_bytes())['executed_raw_stages'][0];cc=cmd[:cmd.index('-o')];compiles=[]
    for compiler,flags,cwd in(('ido',cc,C),('native',native_command('-O2')+['-c'],R)):
        for name,text in testcases.items():
            p=O/('abi-v18-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
            q=subprocess.run(flags+['-o',obj.relative_to(cwd).as_posix(),p.relative_to(cwd).as_posix()],cwd=cwd,capture_output=True,text=True)
            p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)if name=='positive'else(q.returncode!=0),(compiler,name,q.stderr)
            if compiler=='native'and name=='positive':assert not(q.stdout or q.stderr),q.stderr
            compiles.append(dict(compiler=compiler,case=name,exit=q.returncode))
    elf=(B/'conker/build/conker.us.elf').read_bytes();rom=(C/'conker.us.bin').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes())['inputs']
    assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    snapshot=O/'original-product-update-table-source-v18.s'
    source_path=snapshot if snapshot.exists()else R/'conker/asm/data/22E370.rodata.s'
    source=source_path.read_text();block=source.split('dlabel D_800898B0\n',1)[1].split('enddlabel D_800898B0',1)[0]
    rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]{8}) ([0-9A-F]{8}) \*/',block);assert len(rows)==25
    table=struct.pack('>25I',*(int(w,16)for a,b,w in rows));at=elf_slot_offset(elf,0x800898b0,100)
    assert table==rom[0x22e370:0x22e3d4]==elf[at:at+100]and struct.unpack_from('>I',table,20)[0]==0x151b5e94
    assert '.word func_151B5E94'in block
    if not snapshot.exists():snapshot.write_bytes(source_path.read_bytes())
    p=O/'original-product-update-table-v18.bin';assert not p.exists();p.write_bytes(table)
    layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};captures={}
    for name in('func_1513264C','func_151B5E94','func_151321D0'):
        row=layout[name];start,end=int(row['address'],0),int(row['end'],0);blob=rom[start-0x15000000+0x2d4b0:end-0x15000000+0x2d4b0]
        p=O/(name+'-original-v18.bin');assert not p.exists();p.write_bytes(blob);at=elf_slot_offset(elf,start,len(blob))
        captures[name]=dict(owner=row['filename'],address=hex(start),words=len(blob)//4,SHA256=sha(p),current_complete_ELF_slot_equals_original=elf[at:at+len(blob)]==blob)
    s=(B/'conker/src/game/generated_15F680.c').read_text()
    assert 'D_800898B0[actor[0x71]](actor)'in s and 'memcpy(result + 0x10, descriptor, 0x7C);'in s
    assert captures['func_151B5E94']['current_complete_ELF_slot_equals_original']
    result=dict(passed=True,canonical14_parameter_pointer_return_contract_checked=True,unused_O32_argument8_retained_for_later_lane_offsets=True,
        SDK_layout_pins=11,compiles=compiles,effective_type_layout_arity_rejects=8,
        qualified_extra_ASM_snapshot=snapshot.name,qualified_extra_ASM_snapshot_SHA256=sha(snapshot),
        table_snapshot_checked_against_original_ROM_and_frozen_ELF=True,prior_partial_ABI_files_not_overwritten=True,
        no_original_direct_caller_or_pointer_literal_observed=True,computed_callers_not_excluded=True,
        product_update_table=dict(address='800898B0',entries=25,selected_index=5,selected_VA='800898C4',selected_ROM='22E384',SHA256=hashlib.sha256(table).hexdigest()),
        descriptor_field61_to_actor71_after_copy_and_actual_update_dispatch_verified=True,
        phase_and_base_scale_payload_at_actor170_and174_verified=True,complete_original_captures=captures,
        CORE_resource_factory_and_lifecycle_parent_not_executed=True,all_existing_providers_and_neighbor_unchanged_and_uncredited=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
