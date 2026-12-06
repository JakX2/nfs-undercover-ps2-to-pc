#!/usr/bin/env python3
"""Standalone Linux SMAA reference GL diagnostic; needs C++17, EGL, Mesa/GL 4.5 and NumPy.
Uses the actual C++ shader assembly and reference tables in the checkout.
"""
import ctypes as C
import pathlib
import re
import subprocess
import tempfile
import os

ROOT=pathlib.Path(__file__).resolve().parent

def main():
    with tempfile.TemporaryDirectory(prefix='uc-smaa-gl-') as tmp:
        work=pathlib.Path(tmp)
        reference=ROOT/'third_party'/'smaa'
        emit=work/'emit.cpp'
        emit.write_text(r'''#include "pc_smaa_shader.h"
#include <fstream>
#include <iterator>
int main(int argc,char** argv){if(argc!=2)return 1;std::ifstream in(argv[1]);std::string ref((std::istreambuf_iterator<char>(in)),{});if(ref.empty())return 2;for(int i=0;i<3;++i){std::ofstream o("pass"+std::to_string(i)+".glsl");o<<uc_smaa::fragment(ref.c_str(),i);}}
''')
        subprocess.run([os.environ.get('CXX','clang++'),'-std=c++17','-Wall','-Wextra','-Werror','-I',str(ROOT),str(emit),'-o',str(work/'emit')],check=True)
        subprocess.run([str(work/'emit'),str(reference/'SMAA.hlsl')],cwd=work,check=True)
        render_tests(work,reference)

def render_tests(work,reference):
    import numpy as np
    E=C.CDLL('libEGL.so.1'); G=C.CDLL('libGL.so.1'); P=C.c_void_p; I=C.c_int; U=C.c_uint; F=C.c_float

    def fn(lib,n,restype,*argtypes):
     f=getattr(lib,n); f.restype=restype; f.argtypes=argtypes; return f
    get=fn(E,'eglGetProcAddress',P,C.c_char_p)
    platform=C.CFUNCTYPE(P,U,P,P)(get(b'eglGetPlatformDisplayEXT'))
    d=platform(0x31DD,None,None); major=I(); minor=I(); assert fn(E,'eglInitialize',U,P,C.POINTER(I),C.POINTER(I))(d,C.byref(major),C.byref(minor))
    assert fn(E,'eglBindAPI',U,U)(0x30A2)
    attrs=(I*13)(0x3033,1,0x3040,8,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3038)
    config=P(); count=I(); assert fn(E,'eglChooseConfig',U,P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I))(d,attrs,C.byref(config),1,C.byref(count)) and count.value
    surface=fn(E,'eglCreatePbufferSurface',P,P,P,C.POINTER(I))(d,config,(I*5)(0x3057,80,0x3056,80,0x3038)); assert surface
    ctx=fn(E,'eglCreateContext',P,P,P,P,C.POINTER(I))(d,config,None,(I*7)(0x3098,4,0x30FB,5,0x30FD,1,0x3038)); assert ctx
    assert fn(E,'eglMakeCurrent',U,P,P,P,P)(d,surface,surface,ctx)
    print(fn(G,'glGetString',C.c_char_p,U)(0x1F02).decode())

    def gl(n,ret,*args): return fn(G,n,ret,*args)
    def shader(kind,src):
     s=gl('glCreateShader',U,U)(kind); code=C.c_char_p(src.encode()); gl('glShaderSource',None,U,I,C.POINTER(C.c_char_p),P)(s,1,C.byref(code),None); gl('glCompileShader',None,U)(s); status=I(); gl('glGetShaderiv',None,U,U,C.POINTER(I))(s,0x8B81,C.byref(status)); log=C.create_string_buffer(8192); gl('glGetShaderInfoLog',None,U,I,P,P)(s,8192,None,log); assert status.value,log.value; return s
    vs=shader(0x8B31,'#version 450 core\nvoid main(){ vec2 p=vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position=vec4(p*2.0-1.0,0.0,1.0); }')

    programs=[]
    for i in range(3):
     fs=shader(0x8B30,(work/f'pass{i}.glsl').read_text())
     p=gl('glCreateProgram',U)(); gl('glAttachShader',None,U,U)(p,vs); gl('glAttachShader',None,U,U)(p,fs); gl('glLinkProgram',None,U)(p); status=I(); gl('glGetProgramiv',None,U,U,C.POINTER(I))(p,0x8B82,C.byref(status)); log=C.create_string_buffer(8192); gl('glGetProgramInfoLog',None,U,I,P,P)(p,8192,None,log); assert status.value,log.value
     assert gl('glGetUniformLocation',I,U,C.c_char_p)(p,b'uc_rect')>=0
     print('SMAA pass',i,'linked')
     programs.append(p)

    vao=U(); gl('glCreateVertexArrays',None,I,C.POINTER(U))(1,C.byref(vao)); gl('glBindVertexArray',None,U)(vao)
    def texture(w,h,fmt):
     t=U(); gl('glCreateTextures',None,U,I,C.POINTER(U))(0x0DE1,1,C.byref(t));gl('glTextureStorage2D',None,U,I,U,I,I)(t,1,fmt,w,h);return t
    src=texture(64,64,0x8058); color=texture(64,64,0x8058); edges=texture(64,64,0x8058); weights=texture(64,64,0x8058); area=texture(160,560,0x822B); search=texture(64,16,0x8229)
    upload=gl('glTextureSubImage2D',None,U,I,I,I,I,I,U,U,P)
    for t,w,h,fmt,file in [(area,160,560,0x8227,'AreaTex.h'),(search,64,16,0x1903,'SearchTex.h')]:
     data=bytes(int(v,16) for v in re.findall(r'0x[0-9a-fA-F]{2}',(reference/'Textures'/file).read_text())); assert len(data)==w*h*(2 if fmt==0x8227 else 1); a=C.create_string_buffer(data);upload(t,0,0,0,w,h,fmt,0x1401,a)
    fbo=U(); copy=U();gl('glCreateFramebuffers',None,I,C.POINTER(U))(1,C.byref(fbo));gl('glCreateFramebuffers',None,I,C.POINTER(U))(1,C.byref(copy));att=gl('glNamedFramebufferTexture',None,U,U,U,I);att(copy,0x8CE0,src,0)
    samp=U();gl('glCreateSamplers',None,I,C.POINTER(U))(1,C.byref(samp));par=gl('glSamplerParameteri',None,U,U,I)
    for k,v in [(0x2801,0x2601),(0x2800,0x2601),(0x2802,0x812F),(0x2803,0x812F)]:par(samp,k,v)
    for u in range(3):gl('glBindSampler',None,U,U)(u,samp)
    clearcolor=gl('glClearColor',None,F,F,F,F);clear=gl('glClear',None,U);bind=gl('glBindFramebuffer',None,U,U)
    def render(image, reuse=False):
     upload(src,0,0,0,64,64,0x1908,0x1401,image.ctypes.data)
     if not reuse: att(fbo,0x8CE0,color,0);gl('glBlitNamedFramebuffer',None,U,U,I,I,I,I,I,I,I,I,U,U)(copy,fbo,0,0,64,64,0,0,64,64,0x4000,0x2601)
     bind(0x8D40,0);clearcolor(0,0,0,1);clear(0x4000)
     for i,(target,inputs) in enumerate([(edges,[color,0,0]),(weights,[edges,area,search]),(None,[color,weights,0])]):
      if reuse and i<2: continue
      if target:
       bind(0x8D40,fbo);att(fbo,0x8CE0,target,0);assert gl('glCheckNamedFramebufferStatus',U,U,U)(fbo,0x8D40)==0x8CD5;clearcolor(0,0,0,0);clear(0x4000);x=y=0
      else:bind(0x8D40,0);x=y=8
      gl('glViewport',None,I,I,I,I)(x,y,64,64);p=programs[i];gl('glUseProgram',None,U)(p);loc=gl('glGetUniformLocation',I,U,C.c_char_p)(p,b'uc_rect');gl('glProgramUniform4i',None,U,I,I,I,I,I)(p,loc,x,y,64,64)
      for u,t in enumerate(inputs):gl('glBindTextureUnit',None,U,U)(u,t)
      gl('glDrawArrays',None,U,I,I)(4,0,3)
     out=np.empty((80,80,4),np.uint8);gl('glReadPixels',None,I,I,I,I,U,U,P)(0,0,80,80,0x1908,0x1401,out.ctypes.data);assert gl('glGetError',U)()==0;assert not out[:8,:,:3].any() and not out[72:,:,:3].any() and not out[:,:8,:3].any() and not out[:,72:,:3].any();return out[8:72,8:72][::-1].copy()
    a=np.zeros((64,64,4),np.uint8);a[:]=(71,125,198,255);b=render(a);assert np.array_equal(a,b)
    a[:32]=(255,0,0,255);a[32:]=(0,0,255,255);b=render(a);assert np.array_equal(b[5,32],a[5,32]) and np.array_equal(b[58,32],a[58,32]);assert np.array_equal(a,b)
    y,x=np.indices((64,64));a[:,:,:3]=np.where((2*x>y+24)[:,:,None],255,0);b=render(a);changed=np.count_nonzero(a[:,:,0]!=b[:,:,0]);assert changed>0 and changed<500;assert ((b[:,:,0]>0)&(b[:,:,0]<255)).any();print('SMAA GL passed flat, straight edge, orientation, letterbox, diagonal; changed pixels',changed)

    assert gl('glGetUniformLocation',I,U,C.c_char_p)(programs[2],b'uc_brightness')==15
    for level in (70,100,150):
     gl('glProgramUniform1i',None,U,I,I)(programs[2],15,level)
     a[:]=(71,125,198,255);b=render(a)
     expected=np.rint((np.array([71,125,198])/255)**(100/level)*255).astype(np.int32)
     assert np.max(np.abs(b[:,:,:3].astype(np.int32)-expected))<=1
     a[:32]=(0,0,0,255);a[32:]=(255,255,255,255);assert np.array_equal(a,render(a))
    print('SMAA brightness pass at 70,100,150')

    # Retain exactly the resampled color and blend weights, then redraw
    # the final window buffer rather than assuming it survived a swap.
    y,x=np.indices((64,64));a[:,:,:3]=np.where((2*x>y+24)[:,:,None],255,20)
    for level in (70,100,150):
     gl('glProgramUniform1i',None,U,I,I)(programs[2],15,level)
     full=render(a);repeat=render(a,True)
     assert np.array_equal(full,repeat)
    print('SMAA retained intermediates pixel-identical for all three brightness levels')

if __name__=="__main__":
    main()
