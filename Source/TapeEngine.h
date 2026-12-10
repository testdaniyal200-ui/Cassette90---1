#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <vector>
namespace cassette {
class TapeEngine {
    static constexpr double pi = 3.14159265358979323846;
    struct Channel { std::vector<float> ring; float low=0, head=0, hpX=0,hpY=0, noiseLP=0; uint32_t rng=1; };
    std::array<Channel,2> ch; int pos=0, length=0, latency=0; double sr=48000, phase1=0,phase2=0, phase3=0;
    float wear=.25f,warm=.35f,mix=.7f, smooth=0, dropout=0, activity=0;
    uint32_t randomState=0x9e3779b9u; int remaining=0; float dropoutTarget=0;
    static float random(uint32_t& s) noexcept { s^=s<<13; s^=s>>17; s^=s<<5; return float(s>>8)*(1.0f/16777216.0f); }
    float read(const Channel& c,double delay) const noexcept {
        double p=double(pos)-delay; if(p<0) p+=length; int i=int(p); float t=float(p-i);
        int a=(i+length-1)%length,b=i,c1=(i+1)%length,d=(i+2)%length;
        float y0=c.ring[a],y1=c.ring[b],y2=c.ring[c1],y3=c.ring[d];
        return y1+.5f*t*(y2-y0+t*(2*y0-5*y1+4*y2-y3+t*(3*(y1-y2)+y3-y0)));
    }
    static float finite(float x) noexcept { return std::isfinite(x)?x:0.f; }
    static float clamp(float x) noexcept {return std::clamp(finite(x),0.f,1.f);}
public:
    void prepare(double sampleRate,float w,float h,float m) {
        sr=sampleRate>0?sampleRate:48000; latency=int(std::ceil(sr*.009)); length=latency*3+16;
        for(int i=0;i<2;++i){ch[i]=Channel{};ch[i].ring.assign(size_t(length),0);ch[i].rng=0x12345678u+unsigned(i)*0x3141592u;}
        pos=0;phase1=phase2=phase3=0;dropout=activity=dropoutTarget=0;remaining=0;randomState=0x9e3779b9u;
        wear=clamp(w);warm=clamp(h);mix=clamp(m);smooth=float(1-std::exp(-1/(.025*sr)));
    }
    int latencySamples() const noexcept {return latency;}
    float level() const noexcept {return activity;}
    void process(float* const* data,int channels,int samples,float w,float h,float m,bool bypass=false) noexcept {
        if(length==0) return; w=clamp(w);h=clamp(h);m=bypass?0:clamp(m);
        const float envelopeCoeff=float(1-std::exp(-1/(sr*.035)));
        const float dropCoeff=float(1-std::exp(-1/(sr*.004)));
        const float dcCoeff=float(std::exp(-2*pi*22/sr));
        for(int i=0;i<samples;++i){
            wear+=smooth*(w-wear);warm+=smooth*(h-warm);mix+=smooth*(m-mix);
            phase1+=2*pi*.57/sr;phase2+=2*pi*7.1/sr;phase3+=2*pi*1.83/sr;
            if(phase1>2*pi)phase1-=2*pi;if(phase2>2*pi)phase2-=2*pi;if(phase3>2*pi)phase3-=2*pi;
            const float ww=wear*wear;
            const double mod=sr*(.0038*ww*std::sin(phase1)+.00060*wear*std::sin(phase2)+.0008*ww*std::sin(phase3));
            if(remaining>0){--remaining;if(remaining==0)dropoutTarget=0;}
            else if(random(randomState)<ww*.8/sr){remaining=int(sr*(.018+.12*random(randomState)));dropoutTarget=ww*(.2f+.62f*random(randomState));}
            dropout+=dropCoeff*(dropoutTarget-dropout);
            const float cutoff=float(std::min(sr*.43,18000.0-ww*13500.0-warm*1300.0));
            const float a=float(1-std::exp(-2*pi*cutoff/sr));
            const float headA=float(1-std::exp(-2*pi*125/sr));
            const float drive=1+3.1f*warm;
            float peak=0;
            for(int k=0;k<std::min(channels,2);++k){auto& c=ch[k];float x=finite(data[k][i]);peak=std::max(peak,std::abs(x));c.ring[pos]=x;
                const float dry=read(c,latency);float wet=read(c,latency+mod);
                c.head+=headA*(wet-c.head);wet+=c.head*(.13f*warm);
                // Soft saturation with near-unity small signal gain, interpolated from linear.
                const float sat=std::tanh(drive*wet)/drive;
                wet+=(sat-wet)*warm;
                c.low+=a*(wet-c.low);wet=c.low;
                float hp=wet-c.hpX+dcCoeff*c.hpY;c.hpX=wet;c.hpY=hp;
                float n=2*random(c.rng)-1;c.noiseLP+=.12f*(n-c.noiseLP);
                hp=hp*(1-dropout)+(n-c.noiseLP)*ww*.012f;
                data[k][i]=dry+(hp-dry)*mix;
                // Avoid denormal accumulation on systems without FTZ.
                if(std::abs(c.low)<1e-25f)c.low=0;if(std::abs(c.head)<1e-25f)c.head=0;if(std::abs(c.hpY)<1e-25f)c.hpY=0;
            }
            activity+=envelopeCoeff*(std::min(1.f,peak)-activity); if(++pos>=length)pos=0;
        }
    }
};
}
