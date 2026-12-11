"""Derive only closed GPR roles, one affine address and two independent words."""
from tools.experiments.game_scaled_point_endpoints_151b9408_match import *
from tools import pad_generated_object as pg,pad_c_object as pc
import io
RAW_FUNCTION_SHA256='e81f3b6e9eb9320d3b44337a333e805739bac36538f6c39d9db056cf66d66777'

def rename(word,mapping):
    op=word>>26
    if op in (2,3):return word
    if op==17:shifts=(16,)if(word>>21&31)in(0,4)else()
    elif op in(49,57):shifts=(21,)
    elif op==0:shifts=(21,16,11)
    elif op==15:shifts=(16,)
    else:shifts=(21,16)
    for shift in shifts:
        old=word>>shift&31;word=(word&~(31<<shift))|(mapping.get(old,old)<<shift)
    return word

def derive(raw,refs):
    assert hashlib.sha256(raw).hexdigest()==RAW_FUNCTION_SHA256,'Unqualified raw function'
    words=struct.unpack('>150I',raw)
    assert words[71:73]==(0x3c014282,0x26030018)and words[88]==0x8e04001c
    order=list(range(150));order[71],order[72]=72,71
    result=[];bindings={}
    for j,i in enumerate(order):
        mapping={3:4,4:3}if 71<=j<130 else{3:4,2:3}if 130<=j<=143 else{}
        word=rename(words[i],mapping)
        if j==88:
            # The immutable component address is root+18. Its segment member
            # at +4 is the same word as root+1C, including 32-bit carry.
            word=(35<<26)|(4<<21)|(3<<16)|4
        result.append(word)
        if i*4 in refs:bindings[j*4]=refs[i*4]
    assert sorted(order)==list(range(150))
    return struct.pack('>150I',*result),bindings,order

def assemble(text,label):
    source=O/(label+'.s');obj=source.with_suffix('.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',relative(obj),relative(source)],cwd=C,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3000:]
    return obj
