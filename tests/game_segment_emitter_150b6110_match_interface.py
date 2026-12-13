from tools.experiments.game_segment_emitter_150b6110_match import *
import os,re
from tools.experiments.game_segment_emitter_150b6110_match import original
dest=O/'interface-v36.json';assert not dest.exists()
prep=json.loads((O/'preparation-v3.json').read_bytes());assert prep['passed'] and prep['actual_aligned_direct_JAL_ROM']==[] and prep['aligned_pointer_literals']==['0x22f0c0']
rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes();layout=list(csv.reader((B/'conker/retail_layout.us.txt').read_text().splitlines()))[1:]
helpers={};supp={}
for name,nwords in [('func_1514373C',22),('func_15106F98',88),('func_15149264',45),('func_151494E0',None),('func_150ADA20',None),('func_150ADA68',None)]:
    rows=[r for r in layout if r[2]==name];assert len(rows)==1;row=rows[0];entry=int(row[3],0);size=int(row[4],0)-entry
    if nwords is not None:assert size==4*nwords,(name,size,nwords)
    start=entry-0x15000000+0x2D4B0;data=rom[start:start+size];assert len(data)==size
    at=elf_slot_offset(elf,entry,size);canonical=elf[at:at+size]==data
    if name in ('func_1514373C','func_15106F98','func_15149264'):assert canonical,(name,'original helper must be canonical')
    candidates=['conker/asm/'+row[1].removeprefix('generated_')+'.s','conker/asm/nonmatchings/'+row[1]+'/'+name+'.s'];asmname=None
    for n in candidates:
        p=B/n
        if not p.exists() and (R/n).is_file():
            text=(R/n).read_text()
            if 'glabel '+name+'\n' not in text:continue
            p.parent.mkdir(parents=True,exist_ok=True);os.link(R/n,p);supp[n]=sha(p)
        if p.is_file() and 'glabel '+name+'\n' in p.read_text():
            text,rs,blob=original(p.read_text(),name);assert blob==data;asmname=n;(O/('original-helper-'+name+'-v36.s')).write_text(text+'\n',newline='\n');break
    p=O/('original-helper-'+name+'-v36.bin');p.write_bytes(data);helpers[name]=dict(VA=hex(entry),ROM=hex(start),words=size//4,SHA256=sha(p),original_ASM=asmname,complete_original_ROM_equal=True,canonical_ELF_equal=canonical)
table=rom[0x22EFA8:0x22EFA8+73*4];assert struct.unpack_from('>I',table,70*4)[0]==0x150B6110
at=elf_slot_offset(elf,0x8008A4E8,len(table));assert elf[at:at+len(table)]==table
(O/'original-callback-table-v36.bin').write_bytes(table)
provider=struct.unpack('>88I',(O/'original-helper-func_15106F98-v36.bin').read_bytes());assert 0x250B0030 in provider and 0x240D0030 in provider and 0x93AC009F in provider and 0x93AA00A3 in provider and 0x8FA900A4 in provider
point=struct.unpack('>22I',(O/'original-helper-func_1514373C-v36.bin').read_bytes());assert [((v&0x3ffffff)<<2)|0x10000000 for v in point if v>>26==3]==[0x15047C00,0x15047D60]
row=dict(passed=True,function='func_150B6110',root_API='void(struct260 *)',callback_table='D_8008A4E8',slot=70,table_VA='0x8008A4E8',pointer_VA='0x8008A600',pointer_ROM='0x22F0C0',complete_original45_word_dispatcher_and_pinned_table=True,direct_JAL_and_tail_J_census_empty=True,sole_aligned_pointer_census=True,creator_API='void *(point *, point *, s32, packet48 *, f32, u8, u8, s32)',creator_full88_words_pinned=True,creator_packet_copy_bytes=48,creator_sixth_and_seventh_narrow_to_u8=True,creator_eighth_full32=True,point_helper_API='void(f32,f32,f32*,f32*)',point_helper22_words_pinned=True,point_helper_original_trig_children=['0x15047C00','0x15047D60'],packet_SP=0x8C,first_point_SP=0x80,second_point_SP=0x74,frame=200,helpers=helpers,supplemental_original_inputs=supp,source_installed=False,new_matching_credit=0)
dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row))
