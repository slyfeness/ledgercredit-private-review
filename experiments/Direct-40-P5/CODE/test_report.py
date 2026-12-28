from summarize import *
assert token_parts([2],5,False)==(2,2,1,0)
assert token_parts([],41,True)==(41,0,0,0)
assert token_parts([3,4],12,False)==(0,0,0,12)
assert repeated([8,9]*130)==2
assert not repeated(list(range(500)))
assert joined_intervals([(1,10),(2,8),(8,11),(20,30)])==20
assert len(HEAD.split('|'))==9
print("summary tests OK")
