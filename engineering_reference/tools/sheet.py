import sys; from PIL import Image,ImageOps
def sheet(names,out,cols=3,w=640):
    im=[ImageOps.expand(i.resize((w,int(i.height*w/i.width))),4,'#888') for i in (Image.open(f'figures/{n}.png').convert('RGB') for n in names)]; C=[[] for _ in range(cols)]; H=[0]*cols
    for i in im: k=H.index(min(H)); C[k].append(i); H[k]+=i.height
    S=Image.new('RGB',((w+8)*cols,max(H)),'white')
    for k,c in enumerate(C):
        y=0
        for i in c: S.paste(i,(k*(w+8),y)); y+=i.height
    S.save(out)
sheet(sys.argv[2:],'C:/Users/kadhi/AppData/Local/Temp/claude/53e11f4a8db2e933/c3aa3232-49b8-4fab-ba1f-0241e5899855/scratchpad/'+sys.argv[1])
