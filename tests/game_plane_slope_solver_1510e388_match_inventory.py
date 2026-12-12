"""Pin all three original call sites, one complete C parent and two call windows."""
from tools.experiments.game_plane_slope_solver_1510e388_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
import re
DIRECT=(0x13B150,0x13CCE4,0x16AC1C,0x16B9E0,0x19FB00)
WINDOWS=((0x1513D750,0x1513D784,(0x1513D784,0x1513DAEC),(0xBC,0xB8)),(0x1513E520,0x1513E548,(0x1513E548,0x1513E6C4),(0xC0,0xBC)),(0x1510DC8C,0x1510DCB4,(0x1510DCB4,0x1510E10C),(0x98,0x9C)),(0x15172620,0x15172668,(0x15172668,0x15172B08),(0x64,0x68)))
def original_function(path,name,rom):
    text=path.read_text();body=text.split('glabel '+name+'\n',1)[1].split('endlabel '+name,1)[0];rows=re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',body);assert rows
    data=b''.join(bytes.fromhex(r[2])for r in rows);at=int(rows[0][0],16);va=int(rows[0][1],16);assert rom[at:at+len(data)]==data and all(int(r[1],16)==va+4*i for i,r in enumerate(rows))
    return data,va,at
def main():
    dest=O/'inventory-v20.json';assert not dest.exists();pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    call=0x0C000000|((0x1510E388>>2)&0x3FFFFFF);sites=[];literals=[]
    for i,(w,)in enumerate(struct.iter_unpack('>I',rom)):
        if w==call:sites.append(4*i)
        if w==0x1510E388:literals.append(4*i)
    assert tuple(sites)==DIRECT and not literals,(sites,literals)
    parent,va,at=original_function(B/'conker/asm/13BB20.s','func_1510F820',rom);assert(va,at,len(parent))==(0x1510F820,0x13CCD0,172)
    bp,refs=payload(B/'conker/build/src/game/generated_13BB20.c.o','func_1510F820');assert struct.pack('>43I',*bound_blob(bp,refs,SYMBOLS))==parent
    elf=(B/'conker/build/conker.us.elf').read_bytes();off=elf_slot_offset(elf,va,len(parent));assert elf[off:off+len(parent)]==parent
    (O/'original-parent-v20.bin').write_bytes(parent)
    source=(B/'conker/src/game/generated_13BB20.c').read_text();body=definition(source,'func_1510F820');assert 's32 func_1510E388(void *, void *, f32 *, f32 *);'in source and 'func_1510E388(indirectVertices, packedVertices, &first, &second);'in body
    rows=[]
    for entry,end,ends,outputs in WINDOWS:
        start=entry-0x15000000+0x2D4B0;words=rom[start:start+end-entry];assert len(words)==end-entry and len(words)in(40,52,72)
        p=O/('original-window-v20-%08X.bin'%entry);p.write_bytes(words)
        assert all(n>=16 and n%4==0 for n in outputs)
        rows.append(dict(entry=hex(entry),end=hex(end),ends=[hex(n)for n in ends],root_output_offsets=list(outputs),words=len(words)//4,SHA256=sha(p),actual_ROM_words_only=True))
    assert parent[16:28]==bytes.fromhex('27A600240D4438E227A70020')
    roots=[];snapshots={}
    sources=(('conker/asm/13AE20.s','func_1510DA84'),('conker/asm/19F150.s','func_151725FC'),('conker/asm/nonmatchings/game_169510/func_1513D6FC.s','func_1513D6FC'),('conker/asm/nonmatchings/game_169510/func_1513E2AC.s','func_1513E2AC'))
    for relative,name in sources:
        path=B/relative if (B/relative).exists()else R/relative
        if relative in pins:assert sha(path)==pins[relative],relative
        data,entry,at=original_function(path,name,rom);snapshot=O/('original-caller-v20-'+name+'.s');assert not snapshot.exists();snapshot.write_bytes(path.read_bytes());snapshots[relative]=dict(artifact=snapshot.name,SHA256=sha(snapshot),in_original_anchor=relative in pins,live_SHA256=sha(R/relative))
        assert snapshots[relative]['SHA256']==snapshots[relative]['live_SHA256']
        roots.append(dict(name=name,VA=hex(entry),ROM=hex(at),words=len(data)//4,SHA256=hashlib.sha256(data).hexdigest(),original_parent_not_fully_executed=True))
    row=dict(passed=True,direct_JAL_ROM_offsets=[hex(x)for x in sites],aligned_pointer_literals=literals,complete_matching_C_parent='func_1510F820',complete_parent_words=43,complete_parent_SHA256=hashlib.sha256(parent).hexdigest(),complete_parent_source_SHA256=hashlib.sha256(body.encode()).hexdigest(),complete_parent_raw_helper_API='s32(void*,void*,f32*,f32*)',four_other_original_parent_extents=roots,caller_ASM_snapshots=snapshots,original_call_windows=rows,complete_parent_child_output_offsets=[0x24,0x20],all5_callers_supply_two_distinct_aligned_outputs_beyond_the_child_parameter_homes=True,windows_not_full_other_parent_acceptance=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
