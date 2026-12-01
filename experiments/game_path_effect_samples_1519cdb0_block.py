"""All-state local commutation proof covers every traversal count and FP payload.

Only LB and an independent integer move change schedule, including the taken
branch-likely delay slot. No assumptions about floating arithmetic, memory alias
patterns, callback values or loop bounds enter the proof. Ordinary valid memory
and standard function-entry control flow are required; no fault-prefix claim.
"""
import csv,io,json,struct,subprocess
from tools.experiments import game_path_effect_samples_1519cdb0_compile as r
from tools.experiments import game_path_effect_samples_1519cdb0_packet as target_packet
def sequence(words):
    g=[('GPR',i) for i in range(32)];g[0]=('CONST',0)
    f=[('FPR',i) for i in range(32)];events=[]
    for w in words:
        op,rs,rt,rd=w>>26,w>>21&31,w>>16&31,w>>11&31
        if op==32:
            imm=((w&65535)^32768)-32768;address=('ADD32',g[rs],imm)
            value=('READ8',address);events.append(('READ',address,1,value))
            g[rt]=('SIGN_EXTEND_8_TO_32',value)
        else:
            assert op==0 and w&63==37 and rt==0 and w>>6&31==0,hex(w)
            g[rd]=g[rs]
        g[0]=('CONST',0)
    return tuple(g),tuple(f),tuple(events)
def prove(raw,original,rr,orr):
    assert len(raw)==len(original)==110 and raw[0]==0x27BDFF88
    assert rr==orr,('Bindings differ',rr,orr)
    assert [i for i,(a,b) in enumerate(zip(raw,original)) if a!=b]==[48,89,90]
    assert raw[47]==original[47]==0x4502002A
    assert 47+1+(raw[47]&65535)==90
    assert raw[91]==original[91]==0x5629FFC8
    for path in ((48,90),(89,90)):
        assert sequence([raw[i] for i in path])==sequence([original[i] for i in path]),path
    return dict(all_symbolic_GPRs_FPRs_and_memory_reads_equal=True,branch_likely_taken_skip_path=[48,90],
        sample_return_path=[89,90],unchanged_words=107,changed_scheduling_words=3,
        arithmetic_calls_frame_and_all_branch_targets_identical=True,
        no_insertions=True,no_omissions=True,loop_count_independent=True)
def main():
    target_packet.prepare()
    original=r.O/'replay-original-target.o'
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include',
        '-o',str(original),str(r.O/'original-func_1519CDB0.s')],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(original,r.FN)
    raw=struct.unpack('>110I',rb);truth=struct.unpack('>110I',ob)
    report=prove(raw,truth,rr,orr);controls=[]
    for label,index,word in (('wrong-stop-byte',48,0x8249002E),
                             ('wrong-previous-point-source',90,0x02201825),
                             ('wrong-loaded-register',89,0x824A002D)):
        bad=list(raw);bad[index]=word
        try:prove(tuple(bad),truth,rr,orr)
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective proof control',label))
    bad={k:list(v) for k,v in rr.items()};bad[112]=[('R_MIPS_HI16','D_800CC2D4')]
    try:prove(raw,truth,bad,orr)
    except AssertionError:controls.append('wrong-high-binding-with-same-current-high-literal')
    else:raise AssertionError('Ineffective binding control')
    old=(r.B/'conker/retail_word_patches.us.csv').read_bytes()
    assert (r.R/'conker/retail_word_patches.us.csv').read_bytes()==((r.O/'proposed-guards.csv').read_bytes()if target_packet.installed()else old)
    fields=next(csv.reader(io.StringIO(old.decode())));rows=[]
    for i in (48,89,90):
        assert i*4 not in rr and i*4 not in orr
        rows.append(dict(filename='generated_1C2C60',function=r.FN,offset=hex(i*4),expected=f'0x{raw[i]:08X}',
            replacement=f'0x{truth[i]:08X}',expected_relocations='-',replacement_relocations='-',
            note='Restore proved independent stop-byte load and previous-point move schedule on both loop paths',
            insert_after='',insert_after_relocations='',omit='false'))
    stream=io.StringIO(newline='')
    csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(rows)
    (r.O/'replay-proposed-guards.csv').write_bytes(old+stream.getvalue().encode())
    report.update(function=r.FN,effective_controls=controls,scope=__doc__,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-scheduling-proof.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)
    return report
