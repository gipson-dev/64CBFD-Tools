"""Append only the 25 instruction substitutions derived by the closed proof."""
from tools.tests.game_coordinate_window_1501ffe8_match_proof import *
import io

def main():
    dest=O/'normalization-v15.json';assert not dest.exists()and json.loads((O/'proof-v14.json').read_bytes())['passed']
    source=O/'original-reference-v15.s';obj=O/'original-reference-v15.o';assert not source.exists()and not obj.exists()
    source.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN))
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(source)],cwd=C,capture_output=True,text=True);(O/'original-reference-v15.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    rb,rr=payload(O/'candidate-v12c-owner.o',FN);ob,orr=payload(obj,FN);assert not rr and not orr
    raw=struct.unpack('>232I',rb);truth=struct.unpack('>232I',ob);assert ob==(O/'original-target.bin').read_bytes();compare(raw,truth)
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())))
    old=list(csv.DictReader(io.StringIO(before.decode())));assert not any(r['function']==FN for r in old);old_owner=sum(r['filename']==OWNER for r in old);assert old_owner==777
    derived=derive(raw);rows=[]
    for i,(a,b)in enumerate(zip(raw,derived)):
        if a!=b:rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations='-',replacement_relocations='-',note='Normalize proved coordinate-window closed register lifetimes, independent updates and equivalent saved-S0 epilogue',insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==25
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);added=stream.getvalue().encode()
    (O/'guard-additions-v15.csv').write_bytes(added);(O/'selected-guards-v15.csv').write_bytes(before+added);(O/'derived-v15.bin').write_bytes(struct.pack('>232I',*derived));(O/'derived-v15-relocations.json').write_text('{}\n')
    row=dict(passed=True,function=FN,raw_words=232,retail_words=232,frame=8,guard_rows=25,direct_same_slot_words=207,insertions=0,omissions=0,retired_rows=0,slot_growth=0,prior_owner_guards=777,all_prior_CSV_bytes_unchanged_prefix=True,external_relocations=0,source_SHA256=sha(O/'candidate-v12c.c'),raw_SHA256=sha(O/'candidate-v12c-owner.o'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
