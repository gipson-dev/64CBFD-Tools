"""Complete bounded wrapper protocol, two literal callers and effective controls."""
from tools.tests.game_entity_point_scan_150a64c8_match_callers import *

def reject(action):
    try:action()
    except (AssertionError,ValueError):return True
    raise AssertionError('Ineffective negative control')

def prefix(words,call):
    s=core.State();s.r[29]=core.addr('frame')
    for i in range(call):s.step(words[i],i)
    assert words[call]>>26==3;s.r[31]=core.sym('call-return-continuation');s.step(words[call+1],call+1)
    args=tuple(s.r[4:8])+tuple(s.memory.load(core.at(s.r[29],4*i),4)for i in range(4,8))
    assert args==(core.sym('r4'),core.sym('r5'),core.sym('r6'),0,core.sym('r4'),core.sym('r5'),0xffffd8f0,core.sym('r7'))
    for i in range(call+2,len(words)):
        if words[i]!=0x03e00008:s.step(words[i],i)
    assert s.r[29]==core.addr('frame')and s.r[31]==core.sym('r31')

def main():
    assert not(O/'ABI-qualification-v5.json').exists()
    proof=certify();assert json.loads((O/'caller-first-use-v4.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();edges=[];pointers=[]
    for i,(w,)in enumerate(struct.iter_unpack('>I',rom)):
        if w==ENTRY:pointers.append(hex(4*i))
        if w>>26 in(2,3)and(0x10000000|((w&0x3ffffff)<<2))==ENTRY:edges.append(hex(4*i))
    assert edges==['0xd87c8','0x13cb58']and not pointers
    callers=[]
    for name,master,at,n,start,site,a2 in(
        ('func_1510F648','13BB20',0x13caf8,54,0x1510f648,24,40),
        ('func_150AB1F0','D86A0',0xd86a0,113,0x150ab1f0,74,460)):
        # Caller 2 has multiple nested labels/endlabels. Freeze the exact entry
        # and target call window, then independently audit its continuation.
        code=master_code('conker/asm/'+master+'.s');words=tuple(code[start+4*i]for i in range(n))
        assert rom[at:at+4*n]==struct.pack('>'+str(n)+'I',*words)
        callsites=[i for i,w in enumerate(words)if w>>26==3 and(0x10000000|((w&0x3ffffff)<<2))==ENTRY]
        assert callsites==[site],callsites
        offsets=[((w&65535)^32768)-32768 for w in words[:site+2]if w>>16==0x27a6]
        assert offsets[-1]==a2 and offsets==([40] if name=='func_1510F648' else [344,460]),offsets
        assert all(not(lo<a2+4 and a2<lo+length)for lo,length in proof['precise_private_cells_relative_to_incoming_SP'])
        (O/('original-caller-v5-'+name+'.bin')).write_bytes(struct.pack('>'+str(n)+'I',*words))
        # No direct read or formed pointer into the raw-only incoming home is
        # present in either complete original caller body. General arbitrary
        # object aliases into ABI scratch are outside the qualified contract.
        end=start+216 if name=='func_1510F648' else 0x150ac344
        body={pc:w for pc,w in code.items()if start<=pc<end}
        home_reads=[hex(pc)for pc,w in body.items()if ((w>>21)&31)==29 and (w&65535)==12 and w>>26 in(32,33,35,36,37,49,53)]
        home_pointers=[hex(pc)for pc,w in body.items()if w>>26 in(8,9)and((w>>21)&31)==29 and(w&65535)==12]
        assert not home_reads and not home_pointers,(home_reads,home_pointers)
        callers.append(dict(function=name,target_ROM_call=hex(at+4*site),A2_relative_to_call_SP=a2,frozen_entry_window_words=n,source_XZ_sign_narrowed_to_16_bits=name=='func_1510F648',continuation_first_use_receipt='caller-first-use-v4.json'))
    words=list(struct.unpack('>14I',(O/'original-target.bin').read_bytes()));prefix(words,8);controls=[]
    for label,index,value in(('upper-bound',6,0xafa4001c),('selector',7,0x24070001),('lower-bound',1,0x2408d8f1),('wrong-RA-home',10,0x8fbf0024)):
        bad=words[:];bad[index]=value;assert reject(lambda:prefix(bad,8));controls.append(label)
    code={}
    for name in('D0F20','D86A0','DAC30','13BB20'):code.update(master_code('conker/asm/'+name+'.s'))
    for start in(0x1510f6b0,0x150ab320):
        for reg in(8,15):
            bad=dict(code);bad[start]=(reg<<21)|(25<<16)|(25<<11)|33
            assert reject(lambda:first_use(bad,start,reg));controls.append('caller-scratch-read-'+hex(start)+'-r'+str(reg))
    # Exercise the exact cell-disjointness guard used for actual A2 values.
    def pointer_contract(at):assert all(not(lo<at+4 and at<lo+n)for lo,n in proof['precise_private_cells_relative_to_incoming_SP'])
    assert reject(lambda:pointer_contract(12));controls.append('escaped-A2-into-incoming-home')
    provider=provider_code();truth=master_code('conker/asm/D3040.s');assert all(w==truth[pc]for pc,w in provider.items())
    proof.update(literal_ROM_edges=edges,exact_word_pointers=pointers,computed_callers_not_excluded=True,callers=callers,provider_all_130_words_equal_original_master=True,effective_controls=controls,all_parameter_register_probes_equal_base_payload=all(payload(O/'candidate-base-v3-owner.o',FN)==payload(O/('candidate-v2-'+name+'-owner.o'),FN)for name in('register-upper','register-arguments')),qualification_scope='C ABI and valid objects disjoint from the exact three scratch cells; no arbitrary escaped-stack alias, raw fault-prefix or volatile-return identity claim')
    (O/'ABI-qualification-v5.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof),flush=True)
if __name__=='__main__':main()
