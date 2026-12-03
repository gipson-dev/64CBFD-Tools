"""Complete literal transport, input-register contract and effective corruption checks."""
import json,struct
from tools.experiments import game_vertical_motion_1505a770_compile as q
from tools.experiments import game_vertical_motion_1505a770_abi as abi
def inputs(words):
    work=[(0,frozenset((0,4,31)),frozenset(),False)];seen=set();ops=set();returns=0
    def step(i,g,f,cc):
        gr,gw,fr,fw,cr,cw=abi.effects(words[i]);assert gr<=g,(i,'undefined GPR',gr-g);assert fr<=f,(i,'undefined FPR',fr-f);assert not cr or cc,(i,'undefined FCC')
        ops.add(i);assert not (gw&set((*range(16,24),28,29,30,31))) and not (fw&set(range(20,32)))
        assert words[i]>>26 not in (3,40,41,43) # no call/stack/GPR stores
        return g|gw,f|fw,cc or cw
    while work:
        i,g,f,cc=work.pop();key=(i,g,f,cc)
        if key in seen:continue
        seen.add(key);assert 0<=i<143;g,f,cc=step(i,g,f,cc);w=words[i];op=w>>26;rs=w>>21&31;fn=w&63
        if op==0 and fn==8:
            assert rs==31;step(i+1,g,f,cc);returns+=1;continue
        cond=op in (1,4,5,6,7,20,21,22,23) or op==17 and rs==8
        if cond:
            rt=w>>16&31;likely=op in (20,21,22,23) or op==1 and rt&2 or op==17 and rt&2
            a=step(i+1,g,f,cc);target=i+1+(((w&65535)^32768)-32768);work.append((target,*a));work.append((i+2,*( (g,f,cc) if likely else a)))
        else:work.append((i+1,g,f,cc))
        assert len(seen)<10000
    assert len(ops)==143 and returns>=2
    return dict(CFG_states=len(seen),all_words_visited=len(ops),return_contexts=returns,incoming_GPRs=['zero','actor_A0','RA'],incoming_FPR_arguments=0,all_saved_GPR_FPR_and_SP_fixed=True,no_outgoing_calls_or_GPR_memory_stores=True)
def main():
    pool=q.literal_audit(q.O/'actual-selected-owner.o');data,refs=q.payload(q.O/'original-target.o',q.FN);raw,rrefs=q.payload(q.O/'actual-selected-owner.o',q.FN)
    assert q.canonical(data,refs)==q.canonical(*q.payload(q.O/'selected-generic-owner.o',q.FN))
    words=struct.unpack('>143I',data);proof=inputs(words);controls=[]
    bad=list(words);bad[0]=0x46000106 # MOV.S F4,F0 before any F0 definition
    try:inputs(tuple(bad))
    except AssertionError as error:assert 'undefined FPR' in str(error);controls.append('unexpected-floating-argument')
    else:raise AssertionError('Undefined input accepted')
    first=json.loads((q.O/'original-callers.json').read_bytes())[0];blob=(q.O/('original-caller-'+first['function']+'.bin')).read_bytes();offset=int(first['call_VA'],16)+8-int(first['entry'],16)
    for label,w in [('V0',0xafa20000),('F0',0xe7a00000),('FCC',0x4443f800)]:
        changed=bytearray(blob);struct.pack_into('>I',changed,offset,w);row=dict(first,function='control_'+label);(q.O/('original-caller-'+row['function']+'.bin')).write_bytes(changed)
        try:abi.one(row)
        except AssertionError as error:assert label in str(error);controls.append('post-call-'+label+'-read')
        else:raise AssertionError('Caller carrier read accepted')
    wrong=q.pc.emit_padded_assembly(q.O/'actual-selected-owner.o',q.B/'conker/retail_layout.us.txt',q.OWNER,word_patches_path=q.B/'conker/retail_word_patches.us.csv',rodata_symbol='D_800994E4')
    wrong_obj=q.assemble(wrong,'wrong-literal-parent-owner')
    rejected=False
    try:rejected=q.canonical(*q.payload(wrong_obj,q.FN))!=q.canonical(data,refs)
    except AssertionError:rejected=True
    assert rejected;controls.append('wrong-literal-parent')
    mapped={at:[(kind,'D_800994E0' if name=='.rodata' else name) for kind,name in rows] for at,rows in rrefs.items()}
    positive=q.canonical(raw,mapped);assert positive==q.canonical(data,refs)
    for i in (0,14,29,50,112,142):
        changed=bytearray(raw);changed[i*4+3]^=1
        assert q.canonical(bytes(changed),mapped)!=positive
        controls.append('word-drift-'+str(i))
    return q.report('direct-proof',dict(function=q.FN,all143_instructions_emit_directly_from_C=True,guard_rows=0,insertions=0,omissions=0,only_literal_parent_relocation_mapping=True,retail_eight_literal_bytes_equal_generated_values=True,literal_pool=pool,input_register_contract=proof,effective_controls=controls,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
