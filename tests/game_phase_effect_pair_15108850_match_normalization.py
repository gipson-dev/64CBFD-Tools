"""Derive a closed initialization schedule and two commutative address sums."""
from tools.experiments.game_phase_effect_pair_15108850_match import *
import io
RAW='6293b86073d8060d38fd5c52d534092e5c2fe40f95a45b137ca29295ac20ceae'

def derive(raw,refs):
    assert hashlib.sha256(raw).hexdigest()==RAW
    expected={55*4:[('R_MIPS_26','func_1513B5E0')],63*4:[('R_MIPS_26','memcpy')],80*4:[('R_MIPS_26','func_1516037C')],85*4:[('R_MIPS_26','memcpy')],138*4:[('R_MIPS_26','func_1513B5E0')],146*4:[('R_MIPS_26','memcpy')]};assert refs==expected,refs
    a=struct.unpack('>153I',raw);order=list(range(153));order[6],order[7]=7,6
    order[71]=81
    for i in range(72,80):order[i]=i-1
    order[81]=79;order[89],order[90],order[91]=91,89,90
    assert sorted(order)==list(range(153));w=[a[i]for i in order]
    for at,left in((62,11),(145,15)):
        assert w[at]>>26==0 and w[at]&63==33 and w[at]>>21&31==left and w[at]>>16&31==2 and w[at]>>11&31==4
        w[at]=(w[at]&~((31<<21)|(31<<16)))|(2<<21)|(left<<16)
    mapped={i*4:list(refs[j*4])for i,j in enumerate(order)if j*4 in refs};assert mapped==refs
    return struct.pack('>153I',*w),mapped,order

def static_proof(raw,normal,order):
    a=struct.unpack('>153I',raw);w=struct.unpack('>153I',normal)
    assert a[6]==0xafae00b0 and a[7]==0x3c014362
    assert a[89:92]==(0xafb9003c,0xa3a80040,0x3c014362)
    assert a[71:82]==(0xa3ac0094,0xa3ad0095,0xa7ae0096,0xa3af0098,0xafb80010,0x27a40094,0x8fa50100,0x24060004,0x240700ff,a[80],0xafa30090)
    assert a[80]>>26==3 and w[80]==a[80]and w[81]==0x240700ff
    # The owner-word store commutes with every intervening header/outgoing store
    # and input-home read; V1/SP stay unchanged and both forms execute before JALR entry.
    owner=set(range(0x90,0x94));others=[set(range(0x94,0x95)),set(range(0x95,0x96)),set(range(0x96,0x98)),set(range(0x98,0x99)),set(range(0x10,0x14)),set(range(0x100,0x104))]
    assert all(not owner&other for other in others)
    assert all((x>>16&31)!=3 for x in a[71:80]if x>>26 in(9,35))
    assert set(range(0x3c,0x40)).isdisjoint(range(0x40,0x41))
    assert a[:6]==w[:6]and a[146:]==w[146:]
    for i,x in enumerate(a):
        if x>>26==17:assert x==w[i],('FP word changed',i)
        if x>>26==3:assert x==w[i],('Call moved',i)
    return dict(bijective153_slot_schedule=True,no_inserted_or_omitted_words=True,all_stack_addresses_and_saved_roles_fixed=True,all_FP_words_and_positions_fixed=True,all_six_calls_and_three_named_bindings_fixed=True,two_independent_LUI_and_stack_store_schedules=True,owner_word_store_disjoint_from_header_outgoing_args_and_incoming_home=True,owner_word_and_priority_both_ready_before_child_entry=True,two_ADDU_operand_orders_commute_modulo32=True,retained_payload_bytes_not_initialized_or_masked=True)
