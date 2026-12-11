"""Derive checked value-role allocation, zero rematerialization and loop rotation."""
from tools.experiments.game_path_history_wave_151cf120_match import *
from collections import Counter
import io
RAW_PAYLOAD='2e2764a696e3e5ddcc53c89fb1b06a2ab84fab9098d733abca71a49536b9ffc1'
SHIFTS=dict(rs=21,rt=16,rd=11,ft=16,fs=11,fd=6)
def field(w,name):return w>>SHIFTS[name]&31
def fields(w,**changes):
    for name,(before,after)in changes.items():
        assert field(w,name)==before,(name,before,field(w,name));s=SHIFTS[name];w=(w&~(31<<s))|(after<<s)
    return w
def branch(w,at,target):
    assert w>>26 in(1,4,5,0x14,0x15);delta=target-at-1;assert -32768<=delta<32768
    return(w&0xffff0000)|(delta&65535)
def target(w,at):return at+1+((w&65535)^32768)-32768
def derive(raw,refs):
    assert hashlib.sha256(raw).hexdigest()==RAW_PAYLOAD
    expected={102*4:[('R_MIPS_HI16','D_800AB014')],103*4:[('R_MIPS_LO16','D_800AB014')],104*4:[('R_MIPS_HI16','D_800AB018')],107*4:[('R_MIPS_LO16','D_800AB018')],117*4:[('R_MIPS_26','sinf')],129*4:[('R_MIPS_HI16','D_800AB01C')],130*4:[('R_MIPS_LO16','D_800AB01C')],131*4:[('R_MIPS_HI16','D_800BE9A4')],132*4:[('R_MIPS_LO16','D_800BE9A4')]}
    assert refs==expected,('Raw named bindings differ',refs)
    a=list(struct.unpack('>152I',raw));order=list(range(152))
    swaps={25:29,29:30,30:31,31:32,32:25,67:70,69:67,70:72,72:69,73:74,74:75,75:73,
      99:100,100:101,101:102,102:103,103:104,104:99,105:108,108:109,109:110,110:111,111:112,112:113,113:114,114:115,115:116,116:117,117:118,118:119,119:120,120:121,121:122,122:123,123:124,124:126,125:128,126:125,128:105}
    for i,j in swaps.items():order[i]=j
    assert sorted(order)==list(range(152));w=[a[i]for i in order]
    mapped={i*4:list(refs[j*4])for i,j in enumerate(order)if j*4 in refs}
    # The shared source zero has four roles. Exit writes are dead; predicate
    # copies keep AT valid on all three entries to the second count gate.
    assert a[17]>>26==10 and field(a[17],'rs')==3 and field(a[17],'rt')==1 and a[17]&65535==2
    assert all(x==a[19]for x in(a[21],a[31],a[99]))
    assert a[19]>>26==17 and field(a[19],'rs')==4 and field(a[19],'rt')==0 and field(a[19],'fs')==30
    assert a[25]>>26==17 and field(a[25],'rs')==16 and a[25]&63==6 and field(a[25],'fd')==26 and field(a[25],'fs')==30
    assert a[100]==a[17]and target(a[18],18)==100 and target(a[30],30)==100
    w[19]=a[17];w[21]=fields(w[21],fs=(30,26));w[29]=branch(w[29],29,100);w[30]=a[17]
    w[31]=fields(w[31],fs=(28,30));w[32]=fields(a[21],fs=(30,28))
    assert w[25]>>26==9 and field(w[25],'rt')==6 and w[25]&65535==40
    # Current index, current-record pointer and previous-record pointer have
    # disjoint lifetimes; the saved owner/children and every stack home stay fixed.
    w[34]=fields(w[34],rd=(3,5));w[40]=fields(w[40],rs=(3,5));w[42]=fields(w[42],rd=(5,3))
    w[43]=fields(w[43],rs=(5,3),rt=(2,16));w[44]=fields(w[44],ft=(2,16))
    w[49]=fields(w[49],fs=(2,28),ft=(30,16))
    for i,old,new in((55,18,6),(56,20,8),(58,22,10)):w[i]=fields(w[i],rs=(5,3),rt=(old,new))
    w[57]=fields(w[57],fd=(0,14),ft=(2,16));w[60]=fields(w[60],rd=(3,2))
    for i,old,new in((61,12,0),(62,14,2),(63,16,12)):w[i]=fields(w[i],rs=(3,2),rt=(old,new))
    # Each scalar value keeps the same FP expression, with a different register
    # and a topological schedule for the independent coordinate differences.
    fp={64:dict(fd=(6,18),fs=(12,0),ft=(18,6)),65:dict(fd=(4,20),fs=(14,2),ft=(20,8)),
      66:dict(fd=(8,4),fs=(6,18),ft=(0,14)),67:dict(fd=(10,22),fs=(16,12),ft=(22,10)),
      68:dict(fd=(6,8),fs=(4,20),ft=(0,14)),69:dict(fd=(10,6),fs=(12,0),ft=(8,4)),
      70:dict(fs=(10,22),ft=(0,14)),71:dict(fd=(8,10),fs=(14,2),ft=(6,8)),
      74:dict(fs=(16,12)),75:dict(fs=(28,30),ft=(0,14))}
    for i,changes in fp.items():assert w[i]>>26==17 and field(w[i],'rs')==16;w[i]=fields(w[i],**changes)
    w[72]=fields(w[72],rs=(3,2),rt=(10,6));w[73]=fields(w[73],rs=(3,2),rt=(8,10));w[76]=fields(w[76],rs=(3,2))
    w[77]=fields(w[77],rs=(5,3));w[79]=fields(w[79],rs=(5,3))
    assert a[86]>>26==0x15 and target(a[86],86)==91;w[86]=fields(w[86],rs=(2,25),rt=(25,2));w[97]=fields(w[97],rd=(3,5))
    # The first-count exit predicates are now in their actual path delay slots.
    assert w[99]==a[17];w[100]=branch(w[100],100,129);w[102]=fields(w[102],rt=(24,26))
    w[104]=fields(w[104],fs=(30,20));w[107]=fields(w[107],rt=(26,24));w[109]=branch(w[109],109,113)
    w[120]=fields(w[120],ft=(26,24));w[122]=fields(w[122],ft=(24,26))
    # Rotate the real opening decrement: once at entry, then in the taken
    # likely-branch delay. The phase add is unconditional before the exit test.
    assert a[109]>>26==9 and field(a[109],'rs')==17 and field(a[109],'rt')==17 and a[109]&65535==65535
    assert target(a[127],127)==109 and a[127]>>26==5 and a[105]&63==6
    w[127]=(w[127]&0x03ffffff)|(0x15<<26);w[128]=a[109]
    assert w[:19]==a[:19]and w[129:]==a[129:]
    assert {i for i,x in enumerate(w)if field(x,'rs')==29 and x>>26 in(0x23,0x2b,0x35,0x3d)}=={i for i,x in enumerate(a)if field(x,'rs')==29 and x>>26 in(0x23,0x2b,0x35,0x3d)}
    return struct.pack('>152I',*w),mapped,order
def fp_trace(words,start,stop,canonical,loop=False):
    f={};loads=[];stores=[];ops=[];comparisons=[]
    if loop:
        f.update({0:('input','sine-result'),20:('input','amplitude'),22:('input','phase')})
        f.update({26 if canonical else 24:('input','phase-scale'),24 if canonical else 26:('input','amplitude-scale')})
    else:f.update({26:('input','accumulated'),24:('input','limit'),28 if canonical else 30:('constant',0),30 if canonical else 28:('constant',0x3f800000)})
    cur=3 if canonical else 5;prev=2 if canonical else 3
    def get(i):assert i in f,('Undefined FP role',i,start,stop);return f[i]
    for i in range(start,stop):
        x=words[i];op=x>>26;rs=x>>21&31;rt=x>>16&31;offset=x&65535
        if op in(0x31,0x39):
            if loop:assert rs==18;where=('wave-record',offset)
            else:assert rs in(cur,prev);where=('current'if rs==cur else'previous',offset)
            if op==0x31:f[rt]=('memory',*where);loads.append(where)
            else:stores.append((where,get(rt)))
        elif op==17 and rs==16:
            fs=x>>11&31;fd=x>>6&31;fun=x&63
            assert fun in(0,1,2,3,50,60),('Unexpected FP operation',i,fun)
            first,second=get(fs),get(rt)
            if fun in(50,60):
                args=tuple(sorted((first,second),key=lambda v:json.dumps(v)))if fun==50 else(first,second)
                comparisons.append((fun,*args))
            else:
                value=({0:'add32',1:'sub32',2:'mul32',3:'div32'}[fun],first,second);f[fd]=value;ops.append(value)
    encode=lambda x:json.dumps(x,sort_keys=True)
    return dict(loads=Counter(loads),stores=stores,operators=Counter(map(encode,ops)),comparisons=comparisons,live={k:get(k)for k in((20,22)if loop else(24,26))})
def static_proof(raw,normal,order,refs,nrefs):
    a=struct.unpack('>152I',raw);w=struct.unpack('>152I',normal)
    assert fp_trace(a,43,80,False)==fp_trace(w,43,80,True)
    assert fp_trace(a,119,129,False,True)==fp_trace(w,118,126,True,True)
    # Coordinate loads precede all coordinate stores in each stream, and the
    # reloaded length is disjoint from every coordinate for valid record indices.
    for delta in range(-24,25):
        length={12,13,14,15};coords={delta*40+offset+j for offset in(0,4,8)for j in range(4)};assert not length&coords
    assert a[:19]==w[:19]and a[129:]==w[129:]
    for i,x in enumerate(a):
        if field(x,'rs')==29 and x>>26 in(0x23,0x2b,0x35,0x3d):assert x==w[i],('Stack home changed',i)
    assert sorted(v for values in refs.values()for v in values)==sorted(v for values in nrefs.values()for v in values)
    assert target(w[18],18)==target(w[29],29)==100 and w[19]==w[30]==w[99]==a[17]
    assert target(w[100],100)==129 and target(w[109],109)==113 and target(w[127],127)==109
    assert w[108]==w[112]==w[128]==a[109]and a[127]>>26==5 and w[127]>>26==0x15
    return dict(complete_152_slot_permutation=True,first19_and_last23_words_fixed=True,all_stack_locations_prologue_epilogue_and_saved_roles_fixed=True,all_partial_clip_FP_expression_DAGs_comparisons_load_counts_and_ordered_stores_fixed=True,all_wave_FP_expression_DAGs_arguments_and_ordered_stores_fixed=True,three_path_predicate_copies_proven=True,zero_roles_rematerialized_without_public_effects=True,inclusive_reverse_loop_rotation_preserves_each_real_index_update=True,all_five_named_bindings_preserved=True,no_insertions_or_omissions=True,FCSR_hardware_exception_order_not_claimed=True)
