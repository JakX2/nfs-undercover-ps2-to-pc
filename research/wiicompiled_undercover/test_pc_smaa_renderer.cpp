// Exercise the real renderer helper against a strict synthetic GL state model.
#include "pc_smaa_shader.h"
#include <cassert>
#include <array>
#include <cstring>
#include <unordered_map>
using GLuint=unsigned;using GLint=int;
constexpr unsigned GL_TEXTURE_MIN_FILTER=1,GL_TEXTURE_MAG_FILTER=2,GL_LINEAR=3,GL_TEXTURE_WRAP_S=4,GL_TEXTURE_WRAP_T=5,GL_CLAMP_TO_EDGE=6,GL_BLEND=7,GL_COLOR_LOGIC_OP=8,GL_DEPTH_TEST=9,GL_CULL_FACE=10,GL_TRIANGLES=11,GL_COLOR_ATTACHMENT0=12,GL_COLOR_BUFFER_BIT=13,GL_SCISSOR_TEST=14,GL_STENCIL_TEST=15,GL_FRAMEBUFFER_SRGB=16,GL_TEXTURE_2D=17,GL_RG8=18,GL_R8=19,GL_RGBA8=20,GL_RG=21,GL_RED=22,GL_UNSIGNED_BYTE=23,GL_UNPACK_ALIGNMENT=24,GL_FRAMEBUFFER=25,GL_FRAMEBUFFER_COMPLETE=26,GL_NO_ERROR=0;
struct {bool smaa=false;int brightness=100;} uc_pc_settings;
const char* FULLSCREEN_VS="vertex",*uc_smaa_reference="// reference\n";
const unsigned char areaTexBytes[160*560*2]{},searchTexBytes[64*16]{};
GLuint copy_fbo=1,vao=2,empty_vao=3,next_id=10,framebuffer=0,active_vao=vao,program=0;
std::unordered_map<GLuint,GLuint> attachment;
std::unordered_map<GLuint,std::array<int,2>> textures;
std::array<GLuint,3> bound{},samplers{};
std::array<int,4> viewport{},rect{};
int links=0,draws=0,blits=0,clears=0,uploads=0,allocations=0,fail_link=0;
bool fail_fbo=false,fail_draw=false,gl_error=false;
GLuint link(const char*,const std::string& s){assert(s.find("#define SMAA_GLSL_4 1")!=s.npos&&s.find("#define SMAA_PRESET_HIGH 1")!=s.npos);++links;return fail_link==links?0:next_id++;}
GLint glGetUniformLocation(GLuint,const char* s){assert(std::strcmp(s,"uc_rect")==0);return 1;}
void glCreateSamplers(int n,GLuint* p){while(n--) *p++=next_id++;}
void glSamplerParameteri(GLuint,unsigned,unsigned){}
void glCreateTextures(unsigned,int n,GLuint* p){while(n--) *p++=next_id++;}
void glCreateFramebuffers(int n,GLuint* p){while(n--) *p++=next_id++;}
void glPixelStorei(unsigned,int){}
void glTextureStorage2D(GLuint t,int n,unsigned,int w,int h){assert(t&&n==1&&w>0&&h>0&&!textures.count(t));textures[t]={w,h};++allocations;}
void glTextureSubImage2D(GLuint t,int,int,int,int w,int h,unsigned,unsigned,const void*){assert(textures.at(t)[0]==w&&textures.at(t)[1]==h);++uploads;}
void glNamedFramebufferTexture(GLuint f,unsigned,GLuint t,int){attachment[f]=t;}
void glDeleteTextures(int n,GLuint* p){while(n--) {if(*p){assert(attachment[framebuffer]!=*p);textures.erase(*p);}++p;}}
unsigned glCheckNamedFramebufferStatus(GLuint f,unsigned){return !fail_fbo&&textures.count(attachment.at(f))?GL_FRAMEBUFFER_COMPLETE:0;}
unsigned glGetError(){bool e=gl_error;gl_error=false;return unsigned(e);}
void glDisable(unsigned){}
void glColorMask(int,int,int,int){}
void glBindFramebuffer(unsigned,GLuint f){framebuffer=f;}
void glBindVertexArray(GLuint a){active_vao=a;}
void glBindSampler(unsigned u,GLuint s){samplers.at(u)=s;}
void glBindTextureUnit(unsigned u,GLuint t){bound.at(u)=t;}
void glViewport(int x,int y,int w,int h){viewport={x,y,w,h};}
void glUseProgram(GLuint p){program=p;}
void glProgramUniform1i(GLuint p,GLint loc,int value){assert(p==program&&loc==15&&value==uc_pc_settings.brightness);}
void glProgramUniform4i(GLuint p,GLint loc,int x,int y,int w,int h){assert(p==program&&loc==1);rect={x,y,w,h};}
void glClearColor(float,float,float,float){}
void glClear(unsigned){assert(framebuffer&&attachment[framebuffer]);++clears;}
void glBlitNamedFramebuffer(GLuint a,GLuint b,int,int,int sw,int sh,int x,int y,int w,int h,unsigned,unsigned){assert(a==copy_fbo&&attachment[a]==100&&b&&sw==64&&sh==48&&x==0&&y==0&&textures.at(attachment[b])[0]==w&&textures.at(attachment[b])[1]==h);++blits;}
void glDrawArrays(unsigned mode,int first,int count){assert(mode==GL_TRIANGLES&&first==0&&count==3&&active_vao==empty_vao&&program&&viewport==rect);for(unsigned u=0;u<3;++u){assert(samplers[u]);if(framebuffer&&bound[u])assert(bound[u]!=attachment[framebuffer]);}++draws;if(fail_draw)gl_error=true;}
template<class... T> void rt_log(const char*,T...){}
#include "pc_smaa_renderer.h"
int main(int argc,char** argv){assert(argc==2);auto mode=std::string(argv[1]);
    assert(!uc_smaa_init());assert(!uc_smaa_present(100,64,48,8,10,80,60));assert(!allocations&&!links);
    uc_pc_settings.smaa=true;if(mode=="link")fail_link=2;
    uc_smaa_ready=uc_smaa_init();
    if(mode=="link"){assert(!uc_smaa_ready&&!uc_smaa_present(100,64,48,8,10,80,60));return 0;}
    assert(uc_smaa_ready&&links==3&&uploads==2&&allocations==2);
    if(mode=="fbo")fail_fbo=true;
    if(mode=="draw")fail_draw=true;
    bool ok=uc_smaa_present(100,64,48,8,10,80,60);
    if(mode=="fbo"||mode=="draw"){assert(!ok&&uc_smaa_failed&&!framebuffer&&active_vao==vao);assert(!uc_smaa_present(100,64,48,8,10,80,60));return 0;}
    assert(ok&&draws==3&&blits==1&&clears==2&&allocations==5&&framebuffer==0&&active_vao==vao);
    assert((viewport==std::array<int,4>{8,10,80,60}));for(unsigned u=0;u<3;++u)assert(!bound[u]&&!samplers[u]);
    assert(uc_smaa_present(100,64,48,8,10,80,60)&&allocations==5&&draws==6);
    assert(uc_smaa_present(100,64,48,2,3,100,70)&&allocations==8&&draws==9&&textures.size()==5);
    assert(!uc_smaa_present(100,64,48,0,0,0,70));
}
