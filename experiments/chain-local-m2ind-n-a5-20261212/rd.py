from prepare import *
d=read(R/'PROBES.json')
def result(a,k,p):
    t,s=k.split('.')
    src={'b1':A0,'b2':A0,'b4':A1/'C4'}.get(a,R/a)
    return read(src/'RAW_M2IND'/('pass'+str(p))/('new20c_'+t)/('S'+s.zfill(2)+'_c'+a[1]+'.json'))['content']
if __name__=='__main__':
    for a in sys.argv[1].split(','):
        for k in sys.argv[2:]:
            print(a,k,result(a,k,1)[:850])
