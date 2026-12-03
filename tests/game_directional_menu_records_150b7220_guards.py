"""Fresh bounded replay of the sealed qualification script."""
def main():
    """Derive relocation-aware rows after the full ordinary C/o32 relation closes."""
    import csv,io,json,struct
    from tools.tests import game_directional_menu_records_150b7220_ordinary_abi_proof as proof
    from tools.experiments import game_directional_menu_records_150b7220_match as p
    from tools.experiments.game_actor_state_tick_integration import symbol_rows
    from tools.experiments.game_path_heading_turn_roles import bound_blob
    proof.main()
    rb,rr=p.payload(p.O/'selected-owner.o',p.FN);ob,orr=p.payload(p.O/'original-target.o',p.FN)
    assert (rb,rr)==p.payload(p.O/'candidate52.o',p.FN) and len(rb)==len(ob)==464
    syms={n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
    assert struct.pack('>116I',*bound_blob(ob,orr,syms))==(p.O/'original-target.bin').read_bytes()
    placements=[]
    for bias in (0,0x7ff0,0x10010,0x18010):
        mapped=dict(syms,**{name:(syms[name]+bias)&0xffffffff for name in ('D_800BE638','D_80091924','func_15169900')})
        count,coverage=proof.prove(bound_blob(rb,rr,mapped),bound_blob(ob,orr,mapped),mapped['func_15169900'])
        placements.append(dict(bias=hex(bias),paths=count,coverage=coverage))
    encode=lambda refs:';'.join(kind+':'+name for kind,name in refs) or '-'
    rows=[]
    for i,(a,b) in enumerate(zip(struct.unpack('>116I',rb),struct.unpack('>116I',ob))):
        ar,br=rr.get(4*i,[]),orr.get(4*i,[])
        if a==b and ar==br:continue
        rows.append(dict(filename='generated_E4070',function=p.FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Restore proved directional descriptor register roles private homes and schedule',insert_after='',insert_after_relocations='',omit='false'))
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())))
    assert not any(row['function']==p.FN for row in csv.DictReader(io.StringIO(old.decode())))
    buf=io.StringIO(newline='');csv.DictWriter(buf,fieldnames=fields,lineterminator='\n').writerows(rows)
    (p.O/'guard-additions.csv').write_bytes(buf.getvalue().encode());(p.O/'proposed-guards.csv').write_bytes(old+buf.getvalue().encode())
    out=dict(function=p.FN,raw_words=116,retail_words=116,frame=128,guard_rows=len(rows),direct_bound_words=sum(a==b for a,b in zip(bound_blob(rb,rr,syms),bound_blob(ob,orr,syms))),insertions=0,omissions=0,binding_rows_derived_from_independent_original_ASM=True,ordinary_ABI_paths_at_four_placements=placements,raw_incoming_y_home_counterexample_preserved=True,raw_fault_and_private_frame_introspection_identity_unclaimed=True,source_installed=False,matching_credit=0)
    (p.O/'guard-proof.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)

if __name__=="__main__":main()
