from tools.experiments import game_segment_child_constructor_151c8fcc_packet as target_packet
"""Check the real owner snapshot: equal absolute objects despite 8 extra frame bytes."""
import json, struct
from tools.tests import game_segment_child_constructor_151c8fcc_boundary as g

class SnapshotOracle(g.Oracle):
    def __init__(self,*args,**kwargs):
        self.argument_calls=[]
        super().__init__(*args,**kwargs)
    def record_call(self,t):
        n={g.FACTORY:10,g.LOWER:9,g.COPY:3}[t]
        self.argument_calls.append((t,tuple(self.arguments(n))))
        super().record_call(t)

def main():
    target_packet.prepare()
    original,_,helpers=g.load()
    elf=(g.O/"baseline/conker/build/conker.us.elf").read_bytes()
    symbols={n:row[1]for _,n,row,_ in g.symbol_rows(elf)if n}
    data,refs=g.payload(g.O/"selected-snapshot-owner.o","func_151C8FCC")
    raw=tuple(g.bound_blob(data,refs,symbols))
    assert len(raw)==115 and 0x27BDFF08 in raw
    cases=0;coverage=[set(),set()];tail_checks=0
    for c in g.cases():
        initial=g.fixture(c)
        expected=g.reference(initial,c,False)
        previous=None
        for i,words in enumerate((original,raw)):
            m=SnapshotOracle(words,c,helpers).run()
            assert (g.public(m.memory),m.r[2])==(expected[0],expected[4]),(c,i,"public")
            assert m.calls[0][2:]==expected[1:3],(c,i,"all descriptor/source bytes")
            assert m.r[29]==g.STACK+c.phase and m.f[20:]==m.initial_fpr[20:]
            frame=g.STACK+c.phase-240
            assert m.argument_calls[0][1][0]==frame+0x90
            assert m.argument_calls[0][1][2]==frame+0x38
            if c.success:assert m.argument_calls[-1][1][1]==frame+0x34
            if previous is not None:
                assert previous.calls==m.calls,(c,"all call buffers")
                assert previous.argument_calls==m.argument_calls,(c,"all argument words")
            previous=m;coverage[i].update(m.visits)
        cases+=1
    for phase,pattern,alias in g.itertools.product((0,8),range(6),range(4)):
        c=g.Case(phase=phase,pattern=pattern,alias=alias)
        a=SnapshotOracle(original,c,helpers,unsafe_tail=True).run()
        b=SnapshotOracle(raw,c,helpers,unsafe_tail=True).run()
        assert g.public(a.memory)==g.public(b.memory)
        assert a.calls==b.calls and a.argument_calls==b.argument_calls
        assert g.get(a.memory,g.OBJECT+0x170)==c.values[0]
        assert g.get(b.memory,g.OBJECT+0x170)==c.values[0]
        tail_checks+=1
    q=dict(cases=cases,executions=2*cases,all88_descriptor_bytes_equal=True,
        all100_source_bytes_equal=True,all_call_buffers_and_argument_words_equal=True,
        public_final_bytes_and_return_equal=True,source_tail_mutation_pairs=tail_checks,
        source_tail_mutation_executions=2*tail_checks,
        owner_snapshot_immune_to_passed_source_tail_mutation=True,
        raw_frame=248,retail_frame=240,raw_words=115,retail_words=115,
        named_object_absolute_addresses_identical=True,
        named_objects=dict(owner="entry_SP-188",descriptor="entry_SP-184",
                          source="entry_SP-96",result_spill="entry_SP-4"),
        target_words_reached=[len({p for p in v if g.ENTRY<=p<g.ENTRY+460})for v in coverage],
        factory_words_reached=[len({p for p in v if g.FACTORY<=p<g.FACTORY+212})for v in coverage],
        copy_words_reached=[len({p for p in v if g.COPY<=p<g.COPY+44})for v in coverage],
        expected_reference_computed_once_per_case=True,
        lower_allocator_remains_explicit_provider=True,
        no_private_frame_or_incoming_home_input_alias_claim=True,
        source_installed=target_packet.installed(),matching_credit=0)
    (g.O/"replay-guest-snapshot-screen.json").write_text(json.dumps(q,indent=2)+"\n")
    print(json.dumps(q),flush=True)
    return q
