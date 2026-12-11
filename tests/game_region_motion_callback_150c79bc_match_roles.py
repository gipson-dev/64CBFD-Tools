"""Derive only the closed scalar roles, private home and independent schedules.

No replacement body or literal algorithm is supplied by this transformation.
Every output instruction comes from one input instruction; all incoming/outgoing
ABI homes, saves, FP computations, constants and effect ordering stay fixed.
"""
from tools.experiments.game_region_motion_callback_150c79bc_match import *
SELECTED=O/'candidate-v22.c';RAW=O/'candidate-v22-owner.o';BASE=O/'baseline-v2-owner.o';ENTRY=0x150C79BC

def order():
    p=list(range(181));p[19]=64
    for i in range(20,65):p[i]=i-1
    p[45],p[46],p[47],p[48],p[49]=48,45,46,47,44
    p[67],p[71]=71,67
    assert sorted(p)==list(range(181));return p

def gpr(w,m):
    op=w>>26
    fields=[]
    if op==0:fields=[21,16,11]
    elif op in(1,6,7,22,23):fields=[21]
    elif op in(4,5,9,10,11,12,13,14,20,21,32,33,35,36,37,40,41,43):fields=[21,16]
    elif op==15:fields=[16]
    elif op in(49,57):fields=[21]
    elif op==17 and(w>>21&31)in(0,4):fields=[16]
    elif op in(2,3,17):pass
    else:raise AssertionError(('Unqualified opcode',hex(w)))
    for shift in fields:
        old=w>>shift&31;w=w&~(31<<shift)|m.get(old,old)<<shift
    return w

def normalize(data,refs):
    a=struct.unpack('>181I',data);p=order();inverse={r:i for i,r in enumerate(p)};w=[];outrefs={}
    for i,j in enumerate(p):
        value=a[j];mapping={}
        if i==19:mapping={10:9}
        elif 20<=i<=49:mapping={3:5,10:3,11:10,12:11,13:12,14:13,15:3}
        elif 50<=i<=62:mapping={24:15,25:24,15:14,8:25,3:5}
        elif i==64:mapping={3:5,15:3}
        elif 65<=i<=71:mapping={10:9,3:5,15:3}
        elif 76<=i<=86:mapping={11:10,12:11,13:12,3:5,15:3}
        elif i==87:mapping={15:3}
        elif 92<=i<=98:mapping={24:14,25:15,8:24}
        elif 103<=i<=104:mapping={9:25}
        elif 138<=i<=142:mapping={12:10,13:11}
        elif 151<=i<=173:mapping={24:14,25:15,8:24,9:25,10:8,11:9,12:10,13:11,14:12,15:13}
        value=gpr(value,mapping)
        if i in(13,55,78,123,129):
            assert value>>21&31==29 and value&65535==64 and value>>26 in(35,43,49,57)
            value=value&0xffff0000|68
        if value>>26 in(1,4,5,6,7,20,21,22,23):
            old_target=j+1+((a[j]&65535)^32768)-32768
            target=inverse[old_target]
            # The early-hoisted gate address leaves its old label pointing at
            # the flag load; all predicate/delay instructions still execute.
            if old_target==64:target=65
            value=value&0xffff0000|((target-i-1)&65535)
        if refs.get(j*4):outrefs[i*4]=list(refs[j*4])
        w.append(value)
    return struct.pack('>181I',*w),outrefs

def main():
    dest=O/'roles-v23.json';assert not dest.exists()
    a,refs=payload(RAW,FN);assert len(a)==724
    original=struct.unpack('>181I',(O/'original-target.bin').read_bytes());n,nrefs=normalize(a,refs)
    bound=tuple(bound_blob(n,nrefs,SYMBOLS));assert bound==original,[(i,hex(x),hex(y))for i,(x,y)in enumerate(zip(bound,original))if x!=y]
    result=dict(passed=True,words=181,frame=96,direct_words=sum(x==y for x,y in zip(bound_blob(a,refs,SYMBOLS),original)),closed_bijective_instruction_permutation=True,all_FP_operations_and_memory_access_widths_and_algorithm_constants_from_C=True,only_branch_displacements_follow_moved_LUI_and_argument_schedules=True,private_unescaped_word_home=[64,68],angle_byte_home=75,saved_and_outgoing_ABI_homes_fixed=True,raw_SHA256=sha(RAW),source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
