import ctypes as C, pathlib, re, numpy as np
# Linux diagnostic: requires NumPy and EGL/OpenGL 4.5.
# Run from the repository directory alongside efb_gather.h.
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
cs=shader(0x91B9,re.search(r'R"GLSL\((.*?)\)GLSL"',pathlib.Path(__file__).with_name('efb_gather.h').read_text(),re.S)[1])
p=gl('glCreateProgram',U)(); gl('glAttachShader',None,U,U)(p,cs); gl('glLinkProgram',None,U)(p); status=I(); gl('glGetProgramiv',None,U,U,C.POINTER(I))(p,0x8B82,C.byref(status)); assert status.value
for scale in (2,3,4):
 w,h=640*scale,528*scale
 tex=(U*2)(); gl('glCreateTextures',None,U,I,C.POINTER(U))(0x0DE1,2,tex)
 storage=gl('glTextureStorage2D',None,U,I,U,I,I); storage(tex[0],1,0x8058,w,h); storage(tex[1],1,0x8CAC,w,h)
 yy,xx=np.indices((h,w),dtype=np.uint32)
 colors=np.empty((h,w,4),dtype=np.uint8); colors[:,:,0]=xx%256; colors[:,:,1]=yy%256; colors[:,:,2]=(xx+yy)%256; colors[:,:,3]=255-((xx+2*yy)%256)
 depths=((xx+yy*3)%1024).astype(np.float32)/1023
 upload=gl('glTextureSubImage2D',None,U,I,I,I,I,I,U,U,P); upload(tex[0],0,0,0,w,h,0x1908,0x1401,colors.ctypes.data); upload(tex[1],0,0,0,w,h,0x1902,0x1406,depths.ctypes.data)
 fbo=U(); gl('glCreateFramebuffers',None,I,C.POINTER(U))(1,C.byref(fbo)); att=gl('glNamedFramebufferTexture',None,U,U,U,I); att(fbo,0x8CE0,tex[0],0); att(fbo,0x8D00,tex[1],0)
 assert gl('glCheckNamedFramebufferStatus',U,U,U)(fbo,0x8D40)==0x8CD5
 gl('glBindFramebuffer',None,U,U)(0x8CA8,fbo); gl('glPixelStorei',None,U,I)(0x0D05,1)
 ref_color=np.empty_like(colors); ref_depth=np.empty_like(depths); read=gl('glReadPixels',None,I,I,I,I,U,U,P); read(0,0,w,h,0x1908,0x1401,ref_color.ctypes.data); read(0,0,w,h,0x1902,0x1406,ref_depth.ctypes.data)
 r=ref_color[::scale,::scale].astype(np.uint32); expected=np.empty((528,640,2),np.uint32); expected[:,:,0]=(r[:,:,3]<<24)|(r[:,:,0]<<16)|(r[:,:,1]<<8)|r[:,:,2]; expected[:,:,1]=ref_depth[::scale,::scale].view(np.uint32)
 buffer=U(); gl('glCreateBuffers',None,I,C.POINTER(U))(1,C.byref(buffer)); gl('glNamedBufferStorage',None,U,C.c_ssize_t,P,U)(buffer,expected.nbytes,None,0)
 gl('glUseProgram',None,U)(p); gl('glProgramUniform1i',None,U,I,I)(p,0,scale)
 gl('glBindTextureUnit',None,U,U)(8,tex[0]); gl('glBindTextureUnit',None,U,U)(9,tex[1]); gl('glBindBufferBase',None,U,U,U)(0x90D2,0,buffer)
 gl('glDispatchCompute',None,U,U,U)(40,33,1); gl('glMemoryBarrier',None,U)(0x200)
 transfer=gl('glGetNamedBufferSubData',None,U,C.c_ssize_t,C.c_ssize_t,P)
 for y in (0,1,7,123,527):
  first=max(0,y-7); last=min(528,y+8); stripe=np.empty((last-first,640,2),np.uint32); transfer(buffer,first*640*8,stripe.nbytes,stripe.ctypes.data); assert np.array_equal(stripe,expected[first:last]),(scale,y)
 # Mutate both live textures, then expand the original captured SSBO.
 colors[:]=0; depths[:]=0; upload(tex[0],0,0,0,w,h,0x1908,0x1401,colors.ctypes.data); upload(tex[1],0,0,0,w,h,0x1902,0x1406,depths.ctypes.data)
 full=np.empty_like(expected); transfer(buffer,0,full.nbytes,full.ctypes.data); assert np.array_equal(full,expected),scale
 assert gl('glGetError',U)()==0
 print('scale',scale,': all 5 stripes and retained full snapshot matched GL reference exactly')
 gl('glDeleteBuffers',None,I,C.POINTER(U))(1,C.byref(buffer)); gl('glDeleteFramebuffers',None,I,C.POINTER(U))(1,C.byref(fbo)); gl('glDeleteTextures',None,I,C.POINTER(U))(2,tex)
