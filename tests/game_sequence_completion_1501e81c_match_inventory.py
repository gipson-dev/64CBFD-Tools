"""Locate every actual caller and preserve its complete original ROM image."""
from pathlib import Path
import hashlib,json,re,struct
from tools.experiments.game_sequence_completion_1501e81c_match import *
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    dest=O/'caller-inventory-v5.json';assert not dest.exists()and json.loads((O/'baseline-qualified-v3.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();asm=(B/'conker/asm/49D30.s').read_text();calls=[]
    aligned=[hex(i*4)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==0x0D407A07];literals=[hex(i*4)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==0x1501E81C]
    assert aligned==['0x4aee8','0x4b38c','0x4b830']and not literals
    for name,body in re.findall(r'glabel (func_[0-9A-F]+)\n([\s\S]*?)endlabel \1',asm):
        rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',body)
        if not rows:continue
        for i,(where,pc,word)in enumerate(rows):
            if int(word,16)!=0x0D407A07:continue
            first=int(rows[0][0],16);data=b''.join(struct.pack('>I',int(w,16))for _,_,w in rows);assert data==rom[first:first+len(data)]
            text='glabel '+name+'\n'+body+'endlabel '+name+'\n';source=O/('original-parent-'+name+'-v5.s');binary=O/('original-parent-'+name+'-v5.bin');assert not source.exists()and not binary.exists();source.write_text(text);binary.write_bytes(data)
            frame=65536-(int(rows[0][2],16)&65535);window=rows[max(0,i-4):i+5]
            calls.append(dict(parent=name,frame=frame,parent_words=len(rows),parent_original_SHA256=sha(binary),whole_parent_image_ROM_verified=True,JAL_ROM=hex(int(where,16)),JAL_VA=hex(int(pc,16)),surrounding_words=[dict(ROM='0x'+r,VA='0x'+v,word='0x'+w)for r,v,w in window],source_installed=False,new_matching_credit=0))
    assert len(calls)==3 and [r['JAL_ROM']for r in calls]==['0x4aee8','0x4b38c','0x4b830'],calls
    row=dict(passed=True,original_caller_images=calls,all3_real_call_sites_located=True,aligned_pointer_literals=0,whole_parent_execution_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
