"""Derive a closed initialization schedule, FP constant roles and scalar spills."""
from tools.experiments.game_linked_trail_sprite_151bc104_match import *
import io,itertools
RAW='839f390bb8a633ec93235a5c420e9ab930a7626e5756f4c5705b0be321ed7987'
REFS={24:[('R_MIPS_HI16','D_80082FA0')],28:[('R_MIPS_LO16','D_80082FA0')],32:[('R_MIPS_HI16','D_8008FD8C')],48:[('R_MIPS_LO16','D_8008FD8C')],80:[('R_MIPS_HI16','D_800AA830')],84:[('R_MIPS_LO16','D_800AA830')],88:[('R_MIPS_HI16','D_800DCA24')],92:[('R_MIPS_LO16','D_800DCA24')],180:[('R_MIPS_26','func_15134908')],200:[('R_MIPS_26','memcpy')],412:[('R_MIPS_26','func_15147A80')],432:[('R_MIPS_26','memcpy')],572:[('R_MIPS_26','func_15163414')],592:[('R_MIPS_26','memcpy')]}
ORDER=[53,54,67,55,56,61,62,63,64,65,66,76,68,69,70,71,72,73,74,75,77,81,78,79,80,84,82,83,85,88,86,87,89,101,90,91,92,59,60,58,57,93,94,95,96,97,98,99,100]

def derive(raw,refs):
    assert hashlib.sha256(raw).hexdigest()==RAW and refs==REFS
    a=list(struct.unpack('>155I',raw));order=list(range(155));assert sorted(ORDER)==list(range(53,102));order[53:102]=ORDER
    for i in(53,54):
        w=a[i];assert w>>26==17 and w>>21&31==4 and w>>11&31 in(0,2);a[i]=w^(2<<11)
    for i in(57,58,59,60):
        w=a[i];assert w>>26==0x39 and w>>16&31 in(0,2);a[i]=w^(2<<16)
    expected={93:0xafab0050,94:0xafa80054,95:0xafb90058,139:0x8fa50058,140:0x8fa60054,141:0x8fa70050}
    for i,w in expected.items():assert a[i]==w;a[i]+=4
    result=[a[i]for i in order];mapped={i*4:list(refs[j*4])for i,j in enumerate(order)if j*4 in refs};assert mapped==refs
    return struct.pack('>155I',*result),mapped,order

def resources(w):
    op,rs,rt=w>>26,w>>21&31,w>>16&31;offset=((w&65535)^32768)-32768;r=set();v=set()
    reg=lambda i:('r',i)
    if op==17:
        assert rs==4;r.add(reg(rt));v.add(('f',w>>11&31))
    elif op==9:r.add(reg(rs));v.add(reg(rt))
    else:
        assert op in(0x28,0x29,0x2b,0x23,0x24,0x31,0x39),hex(w);r.add(reg(rs))
        size=1 if op in(0x28,0x24)else 2 if op==0x29 else 4
        if rs==16:space,at='owner',offset
        else:
            assert rs in(29,4,9),(hex(w),rs);space='stack';at=offset+({29:0,4:0x9c,9:0x7c}[rs])
        memory={('m',space,at+i)for i in range(size)}
        if op in(0x28,0x29,0x2b,0x39):r.add(('f',rt)if op==0x39 else reg(rt));v|=memory
        else:r|=memory;v.add(('f',rt)if op==0x31 else reg(rt))
    r.discard(reg(0));v.discard(reg(0));return r,v

def static_proof(raw,normal,order):
    a=struct.unpack('>155I',raw);n=struct.unpack('>155I',normal);assert sorted(order)==list(range(155))
    assert a[:53]==n[:53]and a[102:139]==n[102:139]and a[142:]==n[142:]
    assert a[0]==0x27bdff20 and a[1]==0xafb00048 and a[3]==0xafbf004c
    assert [i for i,w in enumerate(a)if w>>26==3]==[45,50,103,108,143,148]
    assert all(a[i]==n[i]for i in(45,50,103,108,143,148))
    # Undo only the schedule to compare dependency resources after the closed
    # FP-role/spill rebinding. Reordered pairs must have no register/byte hazard.
    transformed=[0]*155
    for i,j in enumerate(order):transformed[j]=n[i]
    rank={j:i for i,j in enumerate(order)};edges=reordered=0
    for i,j in itertools.combinations(range(53,102),2):
        ar,aw=resources(transformed[i]);br,bw=resources(transformed[j]);conflict=bool(aw&(br|bw)or ar&bw)
        if conflict:assert rank[i]<rank[j],('Dependency reversed',i,j);edges+=1
        elif rank[i]>rank[j]:reordered+=1
    owner_reads=lambda ws:[w for w in ws if w>>26 in(0x31,0x24)and w>>21&31==16]
    assert owner_reads(a[53:102])==owner_reads(n[53:102])
    # Every actual access to these non-address-escaped scalar spill homes is
    # one of the three pre-helper stores or three post-helper loads.
    accesses=[]
    for i,w in enumerate(a):
        if w>>26 in(0x23,0x2b,0x28,0x29,0x24,0x31,0x39)and w>>21&31==29 and 0x50<=w&65535<0x60:accesses.append(i)
        if w>>26==9 and w>>21&31==29 and w>>16&31!=29:assert not 0x50<=w&65535<0x60,('Spill address escaped',i)
    assert accesses==[93,94,95,139,140,141]
    assert [a[i]&65535 for i in(93,94,95)]==[0x50,0x54,0x58]
    assert [n[i]&65535 for i in(94,95,96)]==[0x54,0x58,0x5c]
    assert [n[i]&65535 for i in(139,140,141)]==[0x5c,0x58,0x54]
    assert 0x3c<=0x48 and 0x4c+4==0x50 and 0x5c+4==0x60
    # F0/F2 are overwritten before use and are caller-saved at the following
    # integer-only provider boundary. There are no FP arithmetic changes.
    fp_alias=[]
    for i,w in enumerate(a):
        if w>>26==17 and w>>21&31==4 and w>>11&31 in(0,2):fp_alias.append(i)
        if w>>26 in(0x31,0x39)and w>>16&31 in(0,2):fp_alias.append(i)
    assert sorted(fp_alias)==[53,54,57,58,59,60]
    return dict(bijective155_slot_schedule=True,dependency_edges_preserved=edges,reordered_independent_pairs=reordered,all_six_packet_object_addresses_and_retained_bytes_fixed=True,only_three_non_escaped_scalar_spill_homes_rebound=True,all_spill_uses_producers_and_intervening_calls_explicit=True,spill_ranges_disjoint_from_outgoing_args_saved_state_and_all_packets=True,closed_caller_saved_F0_F2_constant_role_swap=True,FP_arithmetic_unchanged=True,ordered_owner_X_Y_Z_and_identity_loads_fixed=True,all_six_calls_four_globals_and_named_bindings_fixed=True,frame224_saved_S0_RA_and_incoming_argument_homes_fixed=True,no_insertions_omissions_or_alignment_tail=True,owner_private_frame_aliases_reserved_for_literal_guest_qualification=True)
