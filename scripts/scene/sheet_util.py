import cv2,numpy as np
def tile(files,out,cols=None): I=[cv2.imread(f) for f in files]; c=cols or len(I); I+=[np.zeros_like(I[0])]*(-len(I)%c); cv2.imwrite(out,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
