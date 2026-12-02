from tools.experiments import game_ground_ring_spawner_1515af90_packet as target_packet
"""Prove source equivalence and qualify the small length delta explicitly."""
import csv,io,json,struct
from tools.experiments import game_ground_ring_spawner_1515af90_semantics as p
r=p.r

def main():
    target_packet.prepare()
    raw,truth,rb,rr,ob,orr=p.inputs();paths=p.compare(raw,truth);assert paths==6
    controls=[]
    tests=[]
    def once(name,predicate,xor):
        indices=[i for i,w in enumerate(raw)if predicate(w)];assert indices,name
        i=indices[0];tests.append((name,i,raw[i]^xor))
    once('wrong-ring-radius',lambda w:w==0x3C0142D6,1)
    once('wrong-player-stride',lambda w:w==0x0018C140,0x40)
    once('wrong-angular-modulus',lambda w:w==0x24010029,1)
    once('wrong-query-pointer',lambda w:w==0x27A4006C,4)
    once('wrong-result-pointer',lambda w:w==0x27A70078,4)
    once('wrong-query-initializer',lambda w:w==0xAFA00090,4)
    once('wrong-copied-payload',lambda w:w==0x27A500B4,4)
    once('wrong-allocation-size',lambda w:w==0x240E0018,4)
    once('wrong-duration-range',lambda w:w==0x2401003D,1)
    calls=[i for i,w in enumerate(raw)if w==0x0D42B69A];assert len(calls)==2
    tests.append(('missing-unused-RNG-call',calls[1],0))
    for name,i,w in tests:
        bad=list(raw);bad[i]=w
        try:p.compare(bad,truth)
        except(AssertionError,KeyError,TypeError,StopIteration):controls.append(name)
        else:raise AssertionError(('Ineffective proof control',name))
    # Two actual NOPs restore the heading-store/call schedule. The two actual
    # payload reloads restore retail's private copy schedule; the C cosine
    # spill is dead and unescaped. All raw/public/call values were proved above.
    inserts={28:29,30:32,67:69,71:74};omit={56};assert raw[56]==0xE7A0009C
    assert tuple(truth[j]for j in inserts.values())==(0,0,0xC7AA00B4,0xC7A400BC)
    fields=next(csv.reader(io.StringIO((r.B/'conker/retail_word_patches.us.csv').read_text())))
    rw,ow=struct.unpack('>160I',rb),struct.unpack('>163I',ob)
    encode=lambda refs:';'.join(k+':'+n for k,n in refs)or'-'
    rows=[];out=bytearray();refs={};j=0;direct=0
    for i,a in enumerate(rw):
        off=i*4;before=rr.get(off,[])
        if i in omit:b=a;after=before
        else:b=ow[j];after=orr.get(j*4,[])
        inserted=inserts.get(i)
        if a!=b or before!=after or inserted is not None or i in omit:
            rows.append(dict(filename='generated_188440',function=r.FN,offset=hex(off),expected=hex(a),replacement=hex(b),expected_relocations=encode(before),replacement_relocations=encode(after),
                note='Restore proved ground-ring register and independent schedule roles; retain retail NOPs and payload reloads, omit dead cosine spill',insert_after=hex(ow[inserted])if inserted is not None else'',insert_after_relocations=encode(orr.get(inserted*4,[]))if inserted is not None else'',omit='true'if i in omit else'false'))
        if i in omit:continue
        direct+=a==b and before==after
        if after:refs[len(out)]=after
        out.extend(b.to_bytes(4,'big'));j+=1
        if inserted is not None:
            assert inserted==j
            if orr.get(j*4):refs[len(out)]=orr[j*4]
            out.extend(ow[j].to_bytes(4,'big'));j+=1
    assert j==163 and bytes(out)==ob and refs==orr
    prior=(r.B/'conker/retail_word_patches.us.csv').read_bytes();s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(rows)
    (r.O/'replay-ground-proposed-guards.csv').write_bytes(prior+s.getvalue().encode())
    q=dict(function=r.FN,normalization_proved=True,paths=paths,raw_words=160,retail_words=163,frame=208,guard_rows=len(rows),direct_aligned_words=direct,insertions=4,omissions=1,
        inserted_NOPS=2,inserted_payload_reloads=2,omitted_dead_cosine_spill=56,all_escaped_query_bytes_observed_at_exact_physical_addresses=True,
        all_later_helpers_may_observe_and_rewrite_escaped_queries=True,helper_arguments_calls_and_final_payload_equal=True,
        per_address_public_read_multisets_and_FP_expression_multisets_equal_between_calls=True,FP_operand_order_preserved=True,
        six_original_constant_values_and_bindings_required=True,raw_relocation_sites=len(rr),original_relocation_sites=len(orr),effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,scope=p.__doc__)
    (r.O/'replay-ground-guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
