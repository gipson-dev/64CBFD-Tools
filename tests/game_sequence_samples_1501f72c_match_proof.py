"""Prove the changed suffix; the complete preceding searches/calls are literal.

Valid ordinary objects are disjoint from the private frame. Public bytes are
stable between calls. The complete original/raw prefix through word151 is
identical, including both binary searches, all provider calls and their exact
private matrix pointer. Thus every common terminating prefix reaches the same
state; this proof starts at its cubic or linear suffix. It retains ordered FP
expressions, public read multisets, stores, return bits and all saved ABI state.
No FP-expression commutation, FCSR/trap, asynchronous or portable undefined
return guarantee is introduced. The linear return and zero-count selected-key
value are binary-only when their corresponding C locals are uninitialized.
"""
from tools.experiments.game_sequence_samples_1501f72c_match import *
from collections import Counter
from tools.experiments.game_timed_point_effect_15156b54_block import Symbolic,add,mask,eq,s32

class NeedBranch(Exception):pass

class Linear(Symbolic):
    def __init__(self,words,decisions):
        super().__init__(words,());self.decisions=decisions;self.reads=[];self.visits=set();self.r[29]=('S',-136)
        self.initial=self.r[:];self.before_f=self.f[:]
        for reg,offset in ((16,0x14),(17,0x18),(31,0x1C)):
            self.put(add(self.r[29],offset),('SAVED',reg),4,False)
    def get(self,p,n,record=True):
        result=super().get(p,n,False)
        if record and not(isinstance(p,tuple)and p[0]=='S'):self.reads.append((p,n,result))
        return result
    def instruction(self,w):
        op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
        imm=((w&65535)^32768)-32768
        if op==57:self.put(add(self.r[rs],imm),self.f[rt],4)
        elif op==12:self.r[rt]=mask(self.r[rs],16)&(w&65535)if isinstance(self.r[rs],int)else('AND',self.r[rs],w&65535)
        elif op==14:
            assert isinstance(self.r[rs],int);self.r[rt]=self.r[rs]^(w&65535)
        elif op==0 and fn==25:
            assert isinstance(self.r[rs],int)and isinstance(self.r[rt],int)
            product=self.r[rs]*self.r[rt];self.lo=product&0xFFFFFFFF;self.hi=(product>>32)&0xFFFFFFFF
        elif op==0 and fn==18:self.r[rd]=self.lo
        elif op==17:
            fs=w>>11&31;fd=w>>6&31
            if rs==16 and fn in(0,1,2,3):self.f[fd]=({0:'ADD_S',1:'SUB_S',2:'MUL_S',3:'DIV_S'}[fn],self.f[fs],self.f[rt])
            elif rs==16 and fn==6:self.f[fd]=self.f[fs]
            elif rs==16 and fn==50:self.condition=('EQ_S',self.f[fs],self.f[rt])
            else:super().instruction(w)
        else:super().instruction(w)
        self.r[0]=0
    def decide(self,pred):
        if isinstance(pred,bool):return pred
        if pred not in self.decisions:raise NeedBranch(pred)
        return self.decisions[pred]
    def run(self):
        i=264;steps=0
        while i<len(self.words):
            steps+=1;assert steps<200
            w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
            def delay():self.visits.add(i+1);self.instruction(self.words[i+1])
            if op==0 and w&63==8:
                target=self.r[rs];delay()
                assert target==('SAVED',31)and self.r[29]==('S',0)
                assert self.r[16:18]==[('SAVED',16),('SAVED',17)]and self.r[18:24]==self.initial[18:24]
                assert self.r[28]==self.initial[28]and self.r[30]==self.initial[30]and self.f[20:]==self.before_f[20:]
                return self.r[2],tuple(self.events),Counter(self.reads),self.hi,self.lo
            if op in(4,5,20,21)or op==17 and rs==8:
                if op==17:pred=self.condition;taken=self.decide(pred)==bool(rt&1);likely=bool(rt&2)
                else:
                    a,b=self.r[rs],self.r[rt];pred=(a==b)if isinstance(a,int)and isinstance(b,int)else eq(a,b)
                    taken=self.decide(pred)==(op in(4,20));likely=op in(20,21)
                if taken or not likely:delay()
                i=i+1+(((w&65535)^32768)-32768)if taken else i+2
            else:self.instruction(w);i+=1
        raise AssertionError('No return')

def paths(words):
    pending=[{}];results={};visited=set()
    while pending:
        choices=pending.pop();m=Linear(words,choices)
        try:row=m.run()
        except NeedBranch as error:
            pred=error.args[0];pending.extend((choices|{pred:False},choices|{pred:True}))
        else:
            key=tuple(sorted(choices.items(),key=repr));assert key not in results
            results[key]=row;visited.update(m.visits)
    return results,visited

def compare(raw,truth):
    assert len(raw)==343 and len(truth)==344
    assert raw[:152]==truth[:152]
    checked=list(raw)
    for a,b in ((152,153),(227,228)):
        assert checked[a]==truth[b]and checked[b]==truth[a]
        checked[a],checked[b]=checked[b],checked[a]
    # Both original schedules merely commute an independent GPR update with
    # one other independent load/update. No address, store or FP operation moves.
    assert checked[152]>>26==0 and checked[152]>>11&31==4
    assert checked[153]>>26==49 and checked[153]>>16&31==12
    assert checked[227]>>26==9 and checked[227]>>21&31==checked[227]>>16&31==6
    assert checked[228]>>26==12 and checked[228]>>21&31==15 and checked[228]>>16&31==4
    assert checked[261]>>26==4 and checked[261]>>16&1023==0
    assert checked[261]+1==truth[261]
    checked[261]+=1
    assert tuple(checked[:264])==truth[:264]
    a,av=paths(raw);b,bv=paths(truth)
    assert a.keys()==b.keys(),'Linear path predicates differ'
    for key in a:
        for index,(left,right)in enumerate(zip(a[key],b[key])):
            if left!=right:
                def first(x,y,path=()):
                    if type(x)!=type(y):return path,type(x).__name__,type(y).__name__
                    if isinstance(x,tuple):
                        if len(x)!=len(y):return path,len(x),len(y)
                        for at,(xx,yy)in enumerate(zip(x,y)):
                            if xx!=yy:return first(xx,yy,path+(at,))
                    return path,repr(x)[:160],repr(y)[:160]
                raise AssertionError(('Linear observation',index,first(left,right)))
    assert len(a)==2
    return a,av,bv

def main():
    dest=O/'proof-v14.json';assert not dest.exists()
    raw=tuple(bound_blob(*payload(O/'candidate-v12c-owner.o',FN),SYMBOLS))
    truth=struct.unpack('>344I',(O/'original-target.bin').read_bytes())
    result,rv,tv=compare(raw,truth)
    row=dict(passed=True,function=FN,literal_prefix_words=152,raw_words=343,retail_words=344,raw_frame=136,retail_frame=136,independent_two_word_swaps=[[152,153],[227,228]],cubic_all_other_words_literal_except_return_displacement=True,linear_symbolic_zero_nonzero_paths=len(result),linear_raw_reachable_words=len(rv),linear_retail_reachable_words=len(tv),ordered_FP_expressions_identical=True,ordered_stores_read_multisets_return_bits_and_saved_ABI_equal=True,private_matrix_postprologue_offset=72,undefined_linear_return_word_postprologue_offset=120,scope=__doc__,source_SHA256=sha(O/'candidate-v12c.c'),raw_SHA256=sha(O/'candidate-v12c-owner.o'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
