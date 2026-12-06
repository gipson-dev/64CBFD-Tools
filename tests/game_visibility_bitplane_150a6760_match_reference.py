"""Independent unsigned R4300-width decoder reference for valid backing objects."""
from tools.experiments.game_visibility_bitplane_150a6760_match import *
import itertools
from tools.tests import game_visibility_bitplane_150a6760_guest as g

def cases():
    return list(itertools.product((0,1,7,11,15,31,32,63),(0,1,7,8,9,17),range(3),(-32768,-1,0,1,7,8,31,32,32767),range(2)))

def reference(initial,args):
    memory=initial.copy();plane=args[0];shift=plane&31;trace=[]
    def load(address,size=4,signed=False):
        value=g.read(memory,address,size);trace.append(('R',address,size,value))
        return g.signed(value)if signed else value
    def store(address,value):
        g.put(memory,address,value,2);trace.append(('W',address,2,value&65535))
    stream=load(g.S['D_800BE5D0'])
    if not stream:return memory,trace
    clear=(~(1<<shift))&0xffffffff
    output=load(g.S['D_800DBE48']);bit=0
    cursor_index=load(g.S['D_800DBE30']+2*plane,2,True)
    cursor_table=load(g.S['D_800BE5D4'])
    entry=cursor_table+4*cursor_index
    stream+=load(entry,2);remaining=load(entry+2,2,True)&0xffffffff
    current=load(stream,1);tree=load(g.S['D_800BE5D8']);symbol=0;steps=0
    while output:
        if bit==0:
            tree_cursor=tree
            while True:
                symbol=load(tree_cursor,2,True)
                if symbol>=0:break
                old=remaining;remaining=(remaining-1)&0xffffffff
                if old==0:stream+=1;current=load(stream,1);remaining=7
                selector=(current>>(remaining&31))&1
                tree_cursor=tree+load(tree_cursor+2+2*selector,2,True)
        flags=load(output,2,True)
        store(output,(flags&clear)|(((symbol>>bit)&1)<<shift))
        bit=(bit+1)&7
        primary=load(output+12,2,True);alternate=load(output+4,2,True)
        delta=primary if primary else alternate
        if not delta:break
        output+=delta;steps+=1;assert steps<40
    return memory,trace
