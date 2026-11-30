from tools.experiments import game_record_actor_spawn_150130b4_packet as target_packet
"""Fail-closed inventory and CFG checks before proposing schedule normalization."""
import collections,json,struct
from tools.experiments import game_record_actor_spawn_150130b4_compile as m
from tools.experiments.game_record_actor_spawn_150130b4_shape import inventory
O=m.O;FN=m.FN

def signature(w,rr=()):
    return next(iter(inventory(struct.pack('>I',w),{0:rr}if rr else{})))

def transformed(data,refs):
    w=list(struct.unpack('>'+str(len(data)//4)+'I',data));r={p:list(v)for p,v in refs.items()}
    # The two source forms index the same SP+0x68 copied-code array:
    # (SP + kind*4) + 0x54 == ((SP+0x68) + kind*4) - 0x14.
    hits=[i for i,v in enumerate(w)if v==0x03b8c821];assert len(hits)==1;index=hits[0]
    assert w[index-5]==0x27ab0068 and w[index-1]==0x0008c080 and w[index+3]==0x8f390054
    w[index]=(w[index]&~(31<<21))|(11<<21)
    w[index+3]=(w[index+3]&0xffff0000)|((0x54-0x68)&65535)
    return w,r,index

def blocks(words,refs,pool):
    starts={0,*pool};control=[]
    for i,w in enumerate(words):
        op=w>>26;fn=w&63
        if op in(1,4,5,6,7,20,21,22,23):
            target=i+1+(((w&65535)^32768)-32768);starts.update((target,i+2));control.append((i,op,target))
        elif op==3 or(op==0 and fn==8):
            if i+2<len(words):starts.add(i+2)
            control.append((i,op,'call'if op==3 else'jr'))
    boundaries=sorted(starts);index={v:i for i,v in enumerate(boundaries)}
    graph=[(next(j for j,z in reversed(list(enumerate(boundaries)))if z<=i),op,index[t]if isinstance(t,int)else t)for i,op,t in control]
    inv=[]
    for a,z in zip(boundaries,boundaries[1:]+[len(words)]):
        c=collections.Counter(signature(words[i],refs.get(i*4,()))for i in range(a,z));inv.append(c)
    return boundaries,graph,inv
