"""contact sheets of a PDF for checking. usage: pages.py file.pdf first last out.png [columns] [zoom]"""
import sys,fitz; from PIL import Image
p,a,b,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; n=int(sys.argv[5]) if len(sys.argv)>5 else 5; z=float(sys.argv[6]) if len(sys.argv)>6 else .62; d=fitz.open(p); P=[d[i].get_pixmap(matrix=fitz.Matrix(z,z)) for i in range(a-1,min(b,len(d)))]; w,h=P[0].width,P[0].height; m=-(-len(P)//n); S=Image.new('RGB',(n*(w+6),m*(h+6)),'#888')
for i,q in enumerate(P): S.paste(Image.frombytes('RGB',(q.width,q.height),q.samples),((i%n)*(w+6),(i//n)*(h+6)))
S.save(o); print(o,S.size,len(d))
