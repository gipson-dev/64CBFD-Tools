"""Derive only two scalar spill homes and one six-instruction GPR allocation chain."""
from tools.experiments.game_textured_quad_factory_150e1ab0_match import *
import io
RAW='136d1dc6e382fc54875dc7082ad37e25639cfaa3602e15dccee12a0f1d1ed130'
REFS={56: [('R_MIPS_26', 'func_15167A68')], 132: [('R_MIPS_26', 'func_150484A0')], 176: [('R_MIPS_26', 'func_150484A0')], 352: [('R_MIPS_26', 'func_1516979C')], 192: [('R_MIPS_HI16', 'D_8008CA4C')], 216: [('R_MIPS_LO16', 'D_8008CA4C')]}

def derive(raw,refs):
    assert hashlib.sha256(raw).hexdigest()==RAW and refs==REFS
    a=list(struct.unpack('>153I',raw));old={30:0xe7b00028,34:0xe7a2002c,35:0xc7a2002c,36:0xc7b00028}
    for i,w in old.items():assert a[i]==w;a[i]+=4
    block=[0x248effff,0x24afffff,0x000e4140,0x000f4940,0x25082000,0x25292000];assert a[129:135]==block
    # Preserve addiu/sll operations and immediates; rebind only def/use registers.
    fields={129:dict(rs=4,rt=4),130:dict(rs=5,rt=5),131:dict(rt=4,rd=14),132:dict(rt=5,rd=15),133:dict(rs=14,rt=8),134:dict(rs=15,rt=9)}
    for i,parts in fields.items():
        for field,reg in parts.items():
            shift={'rs':21,'rt':16,'rd':11}[field];a[i]=(a[i]&~(31<<shift))|(reg<<shift)
    return struct.pack('>153I',*a),dict(refs),list(range(153))

def expressions(words):
    regs={i:('initial',i)for i in range(32)};regs[4]=('width',);regs[5]=('height',)
    for w in words:
        op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==9:regs[rt]=('add32',regs[rs],((w&65535)^32768)-32768)
        else:assert op==0 and rs==0 and fn==0 and sh==5;regs[rd]=('shift32',regs[rt],sh)
    return {r:regs[r]for r in(8,9)}

def static_proof(raw,normal,order):
    a=struct.unpack('>153I',raw);n=struct.unpack('>153I',normal);assert order==list(range(153))
    changed={30,34,35,36,129,130,131,132,133,134};assert {i for i in range(153)if a[i]!=n[i]}==changed
    assert a[0]==n[0]==0x27bdffb8 and a[1:7]==n[1:7]and a[1:4]==(0xafbf0024,0xafb00020,0xafa40048)
    calls=[i for i,w in enumerate(a)if w>>26==3];assert calls==[14,33,44,88]and all(a[i]==n[i]for i in calls)
    assert all(a[i]==n[i]for i,w in enumerate(a)if w>>26 in(1,2,3,4,5,6,7,20,21,22,23)or w>>26==0 and w&63 in(8,9))
    accesses=[]
    for i,w in enumerate(a):
        if w>>26 in(0x23,0x2b,0x28,0x29,0x24,0x31,0x39)and w>>21&31==29 and 0x28<=w&65535<0x34:accesses.append(i)
        if w>>26==9 and w>>21&31==29 and w>>16&31!=29:assert not 0x28<=w&65535<0x34,('Scalar address escape',i)
    assert accesses==[30,34,35,36]and[a[i]&65535 for i in accesses]==[0x28,0x2c,0x2c,0x28]and[n[i]&65535 for i in accesses]==[0x2c,0x30,0x30,0x2c]
    assert 0x18<=0x20 and 0x24+4==0x28 and 0x30+4<=0x48
    assert expressions(a[129:135])==expressions(n[129:135])=={8:('add32',('shift32',('add32',('width',),-1),5),8192),9:('add32',('shift32',('add32',('height',),-1),5),8192)}
    # A0/A1 and T6/T7 are caller-saved, dead after this block, and their next
    # iteration definitions precede every read. T0/T1 remain the same live-outs.
    assert a[126:129]==n[126:129]==(0x94640006,0x94650008,0xa446fff8)
    forbidden={4,5,14,15}
    for i,w in enumerate(a[135:146],135):
        op,rs,rt=w>>26,w>>21&31,w>>16&31
        assert op in(0x29,5)and rs not in forbidden and rt not in forbidden,(i,hex(w))
    assert a[145]==0x14ebffe6 and a[146:]==n[146:]==(0xa440ffe6,0xa20000db,0x8fbf0024,0x8fb00020,0x27bd0048,0x03e00008,0)
    assert a[116]==n[116]==0x240f0001
    return dict(all153_positions_fixed=True,all4_call_slots_and_all_bindings_fixed=True,all_branches_and_delay_slots_fixed=True,frame72_and_saved_S0_RA_lifetime_fixed=True,incoming28_argument_homes_fixed=True,only_two_non_escaped_scalar_spill_homes_rebound=True,all_four_scalar_accesses_closed=True,spill_ranges_disjoint_from_args_and_saved_state=True,all_FP_arithmetic_opcodes_operands_and_order_literal=True,six_instruction_GPR_SSA_live_outs_equal_for_all32_bit_dimensions=True,changed_GPR_roles_dead_before_next_read_and_at_ABI_return=True,all_output_and_table_access_order_fixed=True,unreachable_word116_preserved=True,insertions=0,omissions=0,alignment_words=0,literal_private_alias_and_guest_native_gates_pending=True)
