"""Derive the retail schedule and closed scalar roles from the complete C body."""
from tools.experiments.game_radial_sprite_update_151b9964_match import *
from tools import pad_generated_object as pg, pad_c_object as pc
import io

def fields(w,rs=None,rt=None,rd=None):
    for shift,value in ((21,rs),(16,rt),(11,rd)):
        if value is not None:w=(w&~(31<<shift))|(value<<shift)
    return w

def rename(w,mapping):
    op=w>>26
    if op in (2,3):return w
    if op==17:
        shifts=(16,) if (w>>21&31) in (0,4) else ()
    elif op in (49,57):shifts=(21,)
    elif op==0:shifts=(21,16,11)
    elif op==15:shifts=(16,)
    else:shifts=(21,16)
    for shift in shifts:
        old=w>>shift&31;w=(w&~(31<<shift))|(mapping.get(old,old)<<shift)
    return w

def derive(raw,refs):
    assert hashlib.sha256(raw).hexdigest()=='386593c0f8c25592e800fbb100c0c4883e1ab3a434471a94510b2d0540d43792','Unqualified raw function'
    a=list(struct.unpack('>163I',raw));assert a[0]==0x27BDFF90
    assert a[7]==0x54C1003B and a[21]==0 and a[30]==0x93A4004F and a[62]==0
    # Every input instruction has one output position. The two stack-byte
    # operations are replaced by the equivalent low-byte register preparation;
    # a latency NOP becomes its MOVE, and the height latency NOP becomes the
    # common packed-word copy. No instruction is omitted or inserted.
    order=list(range(9))+[18,9,10,20,12,13,14,22,15,30,16,11,19,21]+list(range(23,30))+[17]+list(range(31,57))
    order += [65,57,58,59,60,61,64,63,66]+list(range(67,83))+[62]+list(range(83,163))
    assert len(order)==163 and sorted(order)==list(range(163))
    mappings={
      6:{3:2},9:{9:8},10:{3:2},11:{14:4},12:{9:8},
      13:{3:2,15:14},14:{3:2,25:24},15:{14:4,15:14,24:15},
      17:{24:15,25:24,8:4},19:{8:25},25:{11:10},27:{11:10},28:{12:11},
      30:{8:25},31:{12:11},47:{14:13},49:{14:13},62:{24:15},64:{24:15},
      67:{25:24},70:{5:2},71:{25:24},72:{25:24,8:25},73:{8:25},81:{5:2},
    }
    result=[];newrefs={}
    for j,i in enumerate(order):
        word=rename(a[i],mappings.get(j,{}))
        if j==7:word=(word&0xffff0000)|0x3A
        elif j==18:
            assert a[i]==0x93A4004F
            word=(12<<26)|(4<<21)|(25<<16)|255
        elif j==22:
            assert a[i]==0
            word=(25<<21)|(4<<11)|37
        elif j==69:word=fields(word,rs=4,rt=5)
        elif j==82:
            assert a[i]==0
            word=(3<<21)|(4<<11)|37
        elif j==83:word=fields(word,rt=4,rd=8)
        elif j==84:word=fields(word,rt=8)
        elif j==85:word=fields(word,rt=2)
        elif j==87:word=fields(word,rd=4)
        elif j==151:word=fields(word,rs=2,rt=4)
        result.append(word)
        if i*4 in refs:newrefs[j*4]=refs[i*4]
    return struct.pack('>163I',*result),newrefs,order

def assemble(text,label):
    source=O/(label+'.s');obj=source.with_suffix('.o');assert not source.exists()and not obj.exists()
    source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',relative(obj),relative(source)],cwd=C,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3000:]
    return obj
