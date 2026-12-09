"""Prove the closed constructor prefix, layout map and control-flow map."""
from tools.experiments.game_cash_label_constructor_151d6bfc_match import *
from collections import Counter
from tools.tests.game_actor_pulse_callback_151332dc_match_static import Symbolic, bytes4, join

ENTRY=0x151d6bfc
STACK=0x70000

class Prefix(Symbolic):
    def __init__(self, words):
        super().__init__(words, (), False, SYMBOLS)
        self.r[5]=('input-channel-word',)
        self.r[6]=('input-owner-word',)
    def private(self,p): return STACK-168 <= p < STACK+32
    def read_byte(self,p):
        return self.memory[p] if p in self.memory else ('initial-byte',p)
    def store(self,p,v,n):
        assert isinstance(p,int) and all(self.private(p+i) for i in range(n)), (p,n)
        for i,b in enumerate(bytes4(v)[4-n:]):
            self.memory[p+i]=b; self.written.add(p+i)
    def execute(self,i):
        w=self.words[i]
        if w>>26 == 41:
            rs,rt=w>>21&31,w>>16&31
            imm=((w&65535)^32768)-32768
            self.store((self.r[rs]+imm)&0xffffffff,self.r[rt],2)
        else: super().execute(i)

def stack_word(w):
    op,rs,rt=w>>26,w>>21&31,w>>16&31
    imm=((w&65535)^32768)-32768
    if rs==rt==29 and op==9:
        assert imm in (-160,160)
        return (w&~65535)|((-168 if imm<0 else 168)&65535), 'private-frame'
    if rs==29 and op in (9,32,33,35,36,37,40,41,43,49,57):
        if 52<=imm<72: return (w&~65535)|(imm+4), 'text20-layout'
        if imm>=72:
            assert imm<=176
            return (w&~65535)|(imm+8), 'model88-or-incoming-home'
    return w, 'identity'

def positions(i): return i+(i>=128)

def plan():
    raw=list(bound_blob(*payload(O/'candidate-v18-owner.o',FN),SYMBOLS))
    truth=list(struct.unpack('>153I',(O/'original-target.bin').read_bytes()))
    assert len(raw)==152
    lowered=[];operations=[]
    for i,word in enumerate(raw):
        w,kind=stack_word(word)
        if w>>26 in (1,4,5,6,7,20,21,22,23):
            target=i+1+(((w&65535)^32768)-32768)
            assert 0<=target<len(raw)
            new=positions(target)-(positions(i)+1)
            w=(w&~65535)|(new&65535)
            kind='same-control-destination'
        if i==120:
            assert w==0x00780019
            w=0x03030019
            kind='commutative-unsigned64-product'
        lowered.append(w)
        if w!=word: operations.append(dict(raw_index=i,kind=kind,before=hex(word),after=hex(w)))
    assert lowered[127]>>26==43 and lowered[128]>>26==4
    lowered.insert(128,0)
    assert len(lowered)==len(truth)==153
    # Full symbolic byte memory and all GP/FP values agree at the end of the
    # initializer region. All inputs, saved values and untouched bytes are free.
    machines=[Prefix(w) for w in (lowered,truth)]
    for x in machines:
        for i in range(47): x.execute(i)
    a,b=machines
    assert a.memory==b.memory and a.r==b.r and a.f==b.f
    assert a.written==b.written
    initializer_written=len(a.written)
    for x in machines:
        x.r=[('post-call-GP',i)for i in range(32)];x.r[0]=0;x.r[29]=STACK-168
        x.memory={STACK-168+i:('private-byte',i)for i in range(168+32)}
        x.memory.update({STACK+i:v for i,v in enumerate(bytes4(0x50000))})
        for i in range(87,94):x.execute(i)
    assert a.memory==b.memory and a.r==b.r and a.f==b.f
    different={i for i,(u,v)in enumerate(zip(lowered,truth))if u!=v}
    assert different<=set(range(47))|set(range(87,94)), sorted(different)
    assert not any(w>>26==3 for w in lowered[:47]+lowered[87:94])
    for i,w in enumerate(lowered):
        if w>>26 in (1,4,5,6,7,20,21,22,23):
            target=i+1+(((w&65535)^32768)-32768)
            assert not 1<=target<47 and not 88<=target<94
    assert [(i,((ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2))for i,w in enumerate(lowered)if w>>26==3] == [(85,0x15157010),(99,0x150859ac),(102,0x1509b570),(142,0x150cff10),(147,0x10022ec0)]
    return raw,truth,lowered,operations,dict(symbolic_initializer_words=47,
        symbolic_second_region_words=7,initializer_private_written_bytes=initializer_written,
        all_GP_FP_memory_equal_at_closed_region_exits=True,
        arbitrary_channel_owner_saved_values_and_initial_bytes=True,
        all_other_instructions_literal_after_layout_control_product_and_nop_map=True,
        model_entry_relative=[-88,0],text_raw_entry_relative=[-108,-88],text_retail_entry_relative=[-112,-92],
        text_object_identity_preserved_by_closed20_byte_mapping=True,
        raw_text_pointer_escape_requires_actual_provider_qualification=True,
        domain='Ordinary disjoint O32 actor, private locals and fixed globals; no raw physical private/fault/hardware parity claim')

def shape_main():
    dest=O/'shape-v15.json'; assert not dest.exists()
    raw,truth,lowered,operations,proof=plan()
    result=dict(passed=True,raw_words=152,retail_words=153,raw_frame=160,retail_frame=168,
                inserted_timing_nops=1,operations=operations,proof=proof,
                source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k!='operations'}),flush=True)

"""Recover the cash constructor's arguments and ignored return in the caller."""
from tools.experiments.game_cash_label_constructor_151d6bfc_match import *

def interfaces_main():
    dest=O/'interfaces-v27.json';assert not dest.exists()
    inv=json.loads((O/'inventory-v3.json').read_bytes())
    assert len(inv['actual_direct_callers'])==1 and not inv['unowned_literal_JALs'] and not inv['exact_word_pointer_literals']
    row=inv['actual_direct_callers'][0]
    blob=(O/'inventory-v3'/(row['function']+'.bin')).read_bytes()
    assert hashlib.sha256(blob).hexdigest()==row['SHA256']
    words=struct.unpack('>2146I',blob);base=int(row['address'],0);site=row['call_index']
    assert row['function']=='func_15097A8C' and base+4*site==0x150997e8
    assert words[site-2:site+2]==(0x02202025,0x240500ff,0x0d475aff,0x24060001)
    assert words[site+2]>>26==4 and words[site+3]==0x24020001
    target=site+3+(((words[site+2]&65535)^32768)-32768)
    tail=words[target:]
    # The selected command assigns success before the common saved-register
    # epilogue. No caller-volatile result is used after the constructor.
    assert tail==(0x8fbf0044,0x8fb0003c,0x8fb10040,0x03e00008,0x27bd0128),tuple(hex(w)for w in tail)
    text=(O/'candidate-v18.c').read_text()
    for signature in ('void func_151D6BFC(u8 *actor, u8 channel, s32 owner)',
                      's32 func_15157010(s32, s32, f32, s32, s32, s32, u8, s32);',
                      's32 func_150859AC(s16, s16);','u16 *func_1509B570(s32);',
                      'void *func_150CFF10(u8, u8 *, s16, s32, s8, u8, u8, s32);'):
        assert signature in text
    result=dict(passed=True,complete_caller=row['function'],caller_words=2146,call_VA='0x150997E8',
                actor_S1_channel255_owner1_interface=True,void_constructor_result_ignored=True,
                complete_common_epilogue_examined_words=len(tail),all_volatile_GP_FP_outputs_dead_on_selected_route=True,
                existing5_provider_APIs_preserved=True,no_header_or_caller_edits=True,
                computed_callers_not_excluded=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

def main():
    shape_main();interfaces_main()

if __name__=="__main__":main()
