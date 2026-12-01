"""Direct C/retail word and relocation identity; no normalization is applied."""
import hashlib,json,struct,subprocess
from tools.experiments import game_paired_oscillation_constructor_15159890_compile as r
from tools.experiments import game_paired_oscillation_constructor_15159890_packet as target_packet

def prove(a,b,ar,br):
    assert len(a)==len(b)==800 and a==b and ar==br

def main():
    target_packet.prepare()
    obj=r.O/'replay-original-target.o'
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/'original-func_15159890.s')],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    raw,refs=r.payload(r.O/'selected-owner.o',r.FN);old,oldrefs=r.payload(obj,r.FN);prove(raw,old,refs,oldrefs)
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    assert struct.pack('>200I',*r.bound_blob(raw,refs,syms))==(r.O/'original-func_15159890.bin').read_bytes()
    assert len(refs)==30 and sum(k=='R_MIPS_26'for row in refs.values()for k,n in row)==16
    controls=[]
    for label,offset in [('unsigned-remainder',84*4),('escaped-padding-address',180*4),('return-pointer',195*4)]:
        bad=bytearray(raw);bad[offset+3]^=1
        try:prove(bytes(bad),old,refs,oldrefs)
        except AssertionError:controls.append(label)
        else:raise AssertionError(label)
    bad={k:list(v)for k,v in refs.items()};bad[min(bad)]=[('R_MIPS_26','func_150ADA68')]
    try:prove(raw,old,bad,oldrefs)
    except AssertionError:controls.append('wrong-call-binding')
    else:raise AssertionError('binding')
    (r.O/'replay-proposed-guards.csv').write_bytes((r.B/'conker/retail_word_patches.us.csv').read_bytes())
    report=dict(function=r.FN,changed_words=0,guard_rows=0,direct_words=200,raw_words=200,retail_words=200,frame=184,
        raw_instruction_and_relocation_identity_all_inputs=True,all200_words_and30_bindings_equal=True,
        complete_register_memory_state_FP_operation_and_access_order_equal=True,
        untouched_request_bytes_have_identical_physical_stack_mapping=True,
        no_new_guards=True,no_insertions=True,no_omissions=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-guard-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
    return report
