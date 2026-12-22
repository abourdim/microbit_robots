import re,sys
def parse(s):
    out=[];st=[out]
    for m in re.finditer(r'"((?:\\.|[^"\\])*)"|([()])|([^\s()"]+)',s):
        if m.group(2)=='(':
            n=[];st[-1].append(n);st.append(n)
        elif m.group(2)==')': st.pop()
        else: st[-1].append(m.group(1) if m.group(1) is not None else m.group(3))
    return out[0]
def kids(n,k): return [c for c in n if isinstance(c,list) and c and c[0]==k]
