"""All-state local proof of the closed constant-initialization schedule."""
import csv,io,json,struct,subprocess
from tools.experiments import game_point_effect_descriptor_15156d24_compile as r
from tools.experiments import game_point_effect_descriptor_15156d24_packet as target_packet
from tools.experiments.game_timed_point_effect_15156b54_block import Symbolic
def sequence(words):
    m=Symbolic((),())
    for w in words:m.instruction(w)
    return tuple(m.r),tuple(m.f),m.hi,m.lo,m.stack,m.public,tuple(m.events)
def prove(raw,truth,refs,original_refs):
    assert len(raw)==len(truth)==156 and refs==original_refs
    changes=[i for i,(a,b)in enumerate(zip(raw,truth))if a!=b]
    assert len(changes)==16 and min(changes)>=14 and max(changes)<=44
    assert sequence(raw[14:45])==sequence(truth[14:45])
    assert raw[:14]==truth[:14]and raw[45:]==truth[45:]
    return changes
def main():
    target_packet.prepare()
    original=r.O/'replay-original-target.o'
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(original),str(r.O/'original-func_15156D24.s')],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(original,r.FN)
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms))
    assert struct.pack('>156I',*truth)==(r.O/'original-func_15156D24.bin').read_bytes()
    changes=prove(raw,truth,rr,orr);controls=[]
    for label,index,word in(('wrong-count-initializer',15,0x240F000B),('wrong-tail-byte-field',19,0xA3AD00A4),('wrong-color-initializer',22,0x240E00FE)):
        bad=list(raw);bad[index]=word
        try:prove(tuple(bad),truth,rr,orr)
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective proof control',label))
    bad={k:list(v)for k,v in rr.items()};bad[80]=[('R_MIPS_HI16','D_800A6048')]
    try:prove(raw,truth,bad,orr)
    except AssertionError:controls.append('wrong-global-binding-with-same-current-high-literal')
    else:raise AssertionError('Ineffective binding control')
    before=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(before.decode())));rows=[]
    for i in changes:
        assert i*4 not in rr and i*4 not in orr
        rows.append(dict(filename='generated_183640',function=r.FN,offset=hex(i*4),expected=f'0x{raw[i]:08X}',replacement=f'0x{truth[i]:08X}',expected_relocations='-',replacement_relocations='-',note='Restore proved independent point-descriptor initializers and closed temporary-register schedule',insert_after='',insert_after_relocations='',omit='false'))
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(rows)
    (r.O/'replay-proposed-guards.csv').write_bytes(before+stream.getvalue().encode())
    report=dict(function=r.FN,changed_words=16,direct_words=140,raw_words=156,retail_words=156,frame=168,
        symbolic_all_initial_GPRs_FPRs_and_private_stack_bytes=True,closed_block=[14,44],
        complete_register_memory_state_and_ordered_public_reads_equal=True,
        unchanged_arithmetic_calls_branches_frame_and_bindings=True,no_insertions=True,no_omissions=True,
        no_intervening_calls_or_public_writes=True,all_later_flag_paths_covered_by_unchanged_suffix=True,
        exact_descriptor_address_relative_entry_SP=-144,descriptor_bytes=144,effective_controls=controls,
        scope='Ordinary valid stack and global storage; no asynchronous observer, MMIO or fault-prefix claim.',source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-guard-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
    return report
