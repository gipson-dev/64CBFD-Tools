"""Repeat the full aligned ROM census and verify each complete original parent."""
from tools.experiments.game_coordinate_window_1501ffe8_match import *
import re

def main():
    dest=O/'caller-inventory-v32.json';assert not dest.exists()and json.loads((O/'baseline-qualified-v3.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();asm=(B/'conker/asm/49D30.s').read_text();calls=[]
    jal=0x0D407FFA
    aligned=[hex(4*i)for i,(word,)in enumerate(struct.iter_unpack('>I',rom))if word==jal]
    literals=[hex(4*i)for i,(word,)in enumerate(struct.iter_unpack('>I',rom))if word==0x1501FFE8]
    assert aligned==['0x4cd90','0x4d44c','0x4d950','0x4ddfc']and not literals
    expected={'func_1501F72C':(344,136),'func_1501FE68':(96,136),'func_15020388':(316,352),'func_15020878':(403,288)}
    for name,text in re.findall(r'glabel (func_[0-9A-F]+)\n([\s\S]*?)endlabel \1',asm):
        rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',text)
        for i,(where,pc,word)in enumerate(rows):
            if int(word,16)!=jal:continue
            assert name in expected;data=b''.join(struct.pack('>I',int(w,16))for _,_,w in rows);first=int(rows[0][0],16)
            assert data==rom[first:first+len(data)]
            frame=(-int(rows[0][2],16))&65535;assert(len(rows),frame)==expected[name]
            source=O/('original-parent-'+name+'-v32.s');binary=O/('original-parent-'+name+'-v32.bin')
            assert not source.exists()and not binary.exists();source.write_text('glabel '+name+'\n'+text+'endlabel '+name+'\n');binary.write_bytes(data)
            calls.append(dict(parent=name,frame=frame,parent_words=len(rows),parent_original_SHA256=sha(binary),whole_parent_image_ROM_verified=True,JAL_ROM=hex(int(where,16)),JAL_VA=hex(int(pc,16))))
    assert len(calls)==4 and [row['JAL_ROM']for row in calls]==aligned
    result=dict(passed=True,actual_direct_call_sites=aligned,aligned_pointer_literals=literals,original_caller_images=calls,full_ROM_census_repeated=True,whole_parent_execution_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
