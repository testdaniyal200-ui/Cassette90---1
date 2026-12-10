#include "TapeEngine.h"
#include <iostream>
#include <cstdlib>
#include <limits>
using cassette::TapeEngine;
void check(bool x,const char* m){if(!x){std::cerr<<"FAIL: "<<m<<'\n';std::exit(1);}std::cout<<"PASS: "<<m<<'\n';}
std::vector<float> render(double sr,float w,float h,float m,int kind){TapeEngine e;e.prepare(sr,w,h,m);std::vector<float> x(size_t(sr*3));for(size_t i=0;i<x.size();++i)x[i]=kind==0?(i==0?.5f:0.f):kind==1?.3f*std::sin(float(2*3.141592653589793*1000*i/sr)):0;float* p[]={x.data()};e.process(p,1,int(x.size()),w,h,m);return x;}
double rms(const std::vector<float>& x,size_t start){double v=0;for(size_t i=start;i<x.size();++i)v+=double(x[i])*x[i];return std::sqrt(v/(x.size()-start));}
int main(){for(double sr:{44100.,48000.,96000.,192000.}){TapeEngine e;e.prepare(sr,1,1,0);auto x=render(sr,1,1,0,0);bool aligned=true;for(size_t i=0;i<x.size();++i)aligned&=std::abs(x[i]-(i==size_t(e.latencySamples())?.5f:0.f))<1e-6f;check(aligned,"dry impulse latency and null");auto clean=render(sr,0,.2f,1,1),worn=render(sr,1,.2f,1,1);double diff=0;for(size_t i=size_t(sr);i<clean.size();++i)diff+=std::abs(clean[i]-worn[i]);check(diff/(clean.size()-size_t(sr))>.02,"wear changes sustained tone");auto noise=render(sr,1,0,1,2),quiet=render(sr,0,0,1,2);check(rms(noise,size_t(sr))>.001&&rms(quiet,size_t(sr))<1e-7,"wear controls tape hiss");auto cold=render(sr,0,0,1,1),hot=render(sr,0,1,1,1);check(rms(hot,size_t(sr))<rms(cold,size_t(sr))*.95,"warmth changes saturation");
    e.prepare(sr,.25f,.35f,.7f);std::vector<float> a(513),b(513);float* p[]={a.data(),b.data()};bool finite=true;float maxJump=0,last=0;for(int k=0;k<200;++k){for(size_t i=0;i<a.size();++i){a[i]=.3f*std::sin(float(2*3.141592653589793*120*(k*513+i)/sr));b[i]=-a[i];}if(k==5)b[33]=std::numeric_limits<float>::quiet_NaN();e.process(p,2,513,k%2,1-k%2,k%2);for(size_t i=0;i<a.size();++i){finite&=std::isfinite(a[i])&&std::isfinite(b[i])&&std::abs(a[i])<2&&std::abs(b[i])<2;maxJump=std::max(maxJump,std::abs(a[i]-last));last=a[i];}}check(finite,"stereo automation and nonfinite recovery");check(maxJump<.3f,"bounded adjacent samples under rapid automation");}
return 0;}
