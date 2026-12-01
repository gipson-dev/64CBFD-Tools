"""Unmodified semantic C and original assembly have identical words and bindings."""
import hashlib,json,struct,subprocess
from tools.experiments import game_paired_packet_constructor_151568f8_compile as r
from tools.experiments import game_paired_packet_constructor_151568f8_packet as target_packet

def prove(raw,original,refs,original_refs):
    assert len(raw)==len(original)==604
    assert raw==original and refs==original_refs

def main():
    target_packet.prepare()
    obj=r.O/'replay-original-target.o'
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/'original-func_151568F8.s')],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN)
    prove(rb,ob,rr,orr)
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    assert struct.pack('>151I',*r.bound_blob(rb,rr,syms))==(r.O/'original-func_151568F8.bin').read_bytes()
    assert len(rr)==2 and all(v[0][0]=='R_MIPS_26' for v in rr.values())
    controls=[]
    for label,offset in [('wrong-copy-field',20),('wrong-return',592)]:
        bad=bytearray(rb);bad[offset+3]^=1
        try:prove(bytes(bad),ob,rr,orr)
        except AssertionError:controls.append(label)
        else:raise AssertionError(label)
    bad={k:list(v)for k,v in rr.items()};first=min(bad);bad[first]=[('R_MIPS_26','func_15130374')]
    try:prove(rb,ob,bad,orr)
    except AssertionError:controls.append('wrong-call-binding')
    else:raise AssertionError('binding control')
    before=(r.B/'conker/retail_word_patches.us.csv').read_bytes()
    (r.O/'replay-proposed-guards.csv').write_bytes(before)
    report=dict(function=r.FN,changed_words=0,direct_words=151,raw_words=151,retail_words=151,frame=224,
        raw_instruction_and_relocation_identity_all_inputs=True,
        complete_register_memory_state_and_ordered_public_reads_equal=True,
        no_new_guards=True,no_insertions=True,no_omissions=True,relocation_sites=2,
        effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-guard-proof.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True);return report
    return report
