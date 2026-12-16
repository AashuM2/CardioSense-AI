"""Experimental extraction of a single, manually cropped dark trace on light paper."""
import io
import numpy as np
from PIL import Image, ImageOps
from scipy.signal import resample_poly
from fractions import Fraction

def image_from_bytes(data, kind, page=1):
    if kind=='pdf':
        import fitz
        with fitz.open(stream=data,filetype='pdf') as doc:
            if not 1<=page<=len(doc): raise ValueError('Invalid PDF page')
            p=doc[page-1]; scale=min(3,4000/max(p.rect.width,p.rect.height)); pix=p.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False)
            return Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
    Image.MAX_IMAGE_PIXELS=20_000_000
    with Image.open(io.BytesIO(data)) as im:
        if im.width*im.height>20_000_000: raise ValueError('Image too large')
        return ImageOps.exif_transpose(im).convert('RGB')

def reconstruct(im, crop, seconds, mv_per_pixel):
    if not 10<=seconds<=120 or not 0<mv_per_pixel<=1: raise ValueError('Specify 10–120 seconds and positive mV per pixel')
    x0,y0,x1,y1=map(int,crop)
    if not (0<=x0<x1<=im.width and 0<=y0<y1<=im.height): raise ValueError('Invalid crop')
    a=np.asarray(im.crop((x0,y0,x1,y1)),dtype=float); h,w=a.shape[:2]
    if w/seconds<100 or h<30: raise ValueError('Insufficient image resolution (need at least 100 pixels/second)')
    # Dark neutral trace only; excludes typical red/pink grids.
    mask=(a.max(axis=2)<150)&(np.ptp(a,axis=2)<45)
    counts=mask.sum(axis=0); valid=(counts>0)&(counts<max(5,h*.35))
    if valid.mean()<.95: raise ValueError('Trace coverage below 95%; crop a clean isolated waveform')
    xx=np.arange(w); yy=np.array([np.median(np.flatnonzero(mask[:,i])) for i in xx[valid]])
    gaps=np.diff(xx[valid]);
    if gaps.size and gaps.max()>w/seconds*.08: raise ValueError('Trace contains a gap over 80 ms')
    y=np.interp(xx,xx[valid],yy); signal=(np.median(y)-y)*mv_per_pixel
    ratio=Fraction(360*seconds/w).limit_denominator(10000)
    out=resample_poly(signal,ratio.numerator,ratio.denominator)
    return out, {'trace_coverage':float(valid.mean()),'pixels_per_second':w/seconds,'experimental':True,'baseline':'median-centered; absolute DC baseline not recovered'}
