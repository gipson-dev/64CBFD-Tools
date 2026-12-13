"""Guard the proven allocation/schedule change without changing extent or frame."""
from tools.tests.game_menu_frame_opacity_150b6e3c_match_model import *
import io

def main():
    dest=O/'normalization-v23.json';assert not dest.exists()
    for n in('selected-source-v16','model-v17','owner-sdk-v18','interface-v11','proof-v22'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    raw=O/'candidate-v35-owner.o';rb,rr=payload(raw,FN);assert len(rb)==608
    source=O/'original-reference-v23.s';obj=source.with_suffix('.o');assert not source.exists()and not obj.exists()
    source.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN))
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(source)],cwd=C,capture_output=True,text=True);source.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    tb,tr=payload(obj,FN);assert len(tb)==608 and struct.pack('>152I',*bound_blob(tb,tr,SYMBOLS))==(O/'original-target.bin').read_bytes()
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();assert before.endswith(b'\n');columns=next(csv.reader(io.StringIO(before.decode())));prior=list(csv.DictReader(io.StringIO(before.decode())))
    assert sum(r['filename']==OWNER for r in prior)==632 and not any(r['function']==FN for r in prior)
    encode=lambda values:';'.join(kind+':'+name for kind,name in values)or'-'
    rows=[];raw_words=struct.unpack('>152I',rb);retail_words=struct.unpack('>152I',tb)
    assert not any(w>>21&31==29 and w>>26 in(32,33,35,36,37,40,41,43,49,57)for w in raw_words+retail_words)
    for i,(a,b)in enumerate(zip(raw_words,retail_words)):
        ar,br=rr.get(4*i,[]),tr.get(4*i,[])
        if a!=b or ar!=br:
            rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize proven menu callback register allocation and branch-delay scheduling; body extent and zero frame unchanged',insert_after='',insert_after_relocations='',omit='false'))
    assert rows and not any(r['insert_after']or r['omit']!='false'for r in rows)
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);suffix=stream.getvalue().encode();(O/'guard-additions-v23.csv').write_bytes(suffix);(O/'selected-guards-v23.csv').write_bytes(before+suffix)
    proof=json.loads((O/'proof-v22.json').read_bytes())
    row=dict(passed=True,raw_words=152,retail_words=152,raw_frame=0,retail_frame=0,original_and_raw_have_no_SP_memory_accesses=True,guard_rows=len(rows),raw_words_unmodified=152-len(rows),prior_owner_guards_preserved=632,owner_guards_after=632+len(rows),prior_manifest_exact_byte_prefix=True,insertions=0,omissions=0,retired_placeholder_guards=0,net_growth_words=0,source_semantics_independent_11378_cases_and39_symbolic_paths_qualified=True,predicate_inputs_and_every_memory_expression_and_float_order_equal=proof['all_predicate_inputs_ordered_memory_expressions_final_public_bits_equal'],original_unbound_SHA256=hashlib.sha256(tb).hexdigest(),selected_C_SHA256=sha(O/'candidate-v35.c'),CSV_SHA256=sha(O/'selected-guards-v23.csv'),whole_owner_padders_literal_and_native_gates_pending=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
