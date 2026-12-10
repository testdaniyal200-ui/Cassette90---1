#include "PluginEditor.h"
#include "CassetteArtwork.h"
using namespace juce;
namespace {Image asset(const void* p,int n){return ImageFileFormat::loadFrom(p,size_t(n));}
void draw(Graphics& g,const Image& im,float x,float y,float w,float h){g.drawImage(im,Rectangle<float>(x,y,w,h));}
void rotate(Graphics& g,const Image& im,float cx,float cy,float size,float radians){float s=size/float(im.getWidth());g.drawImageTransformed(im,AffineTransform::scale(s).translated(cx-size*.5f,cy-size*.5f).rotated(radians,cx,cy));}}
CassetteEditor::CassetteEditor(CassetteProcessor& p):AudioProcessorEditor(&p),processor(p){
    using namespace CassetteArtwork;
    panel=asset(panel_png,panel_pngSize);reel=asset(reel_png,reel_pngSize);glass=asset(glass_png,glass_pngSize);
    knobShadow=asset(knob_shadow_png,knob_shadow_pngSize);knobBody=asset(knob_body_png,knob_body_pngSize);pointer=asset(knob_pointer_png,knob_pointer_pngSize);thumbShadow=asset(thumb_shadow_png,thumb_shadow_pngSize);thumb=asset(thumb_png,thumb_pngSize);
    auto setup=[this](Slider& s,const String& name,Slider::SliderStyle style,double def){s.setLookAndFeel(&look);s.setSliderStyle(style);s.setTextBoxStyle(Slider::NoTextBox,false,0,0);s.setRange(0,1,.001);s.setDoubleClickReturnValue(true,def);s.setName(name);s.setTitle(name);s.setWantsKeyboardFocus(true);s.setMouseDragSensitivity(200);s.onValueChange=[this]{repaint();};addAndMakeVisible(s);};
    setup(warmth,"Warmth",Slider::RotaryVerticalDrag,.35);setup(mix,"Mix",Slider::RotaryVerticalDrag,.70);setup(wear,"Wear",Slider::LinearHorizontal,.25);
    wa=std::make_unique<Attachment>(p.parameters,"warmth",warmth);ma=std::make_unique<Attachment>(p.parameters,"mix",mix);sa=std::make_unique<Attachment>(p.parameters,"wear",wear);
    setResizable(true,true);setResizeLimits(576,384,1536,1024);if(auto* c=getConstrainer())c->setFixedAspectRatio(1.5);setSize(960,640);startTimerHz(30);
}
CassetteEditor::~CassetteEditor(){stopTimer();wa.reset();ma.reset();sa.reset();warmth.setLookAndFeel(nullptr);mix.setLookAndFeel(nullptr);wear.setLookAndFeel(nullptr);}
void CassetteEditor::resized(){float sx=getWidth()/1536.f,sy=getHeight()/1024.f;auto place=[&](Component& c,float x,float y,float w,float h){c.setBounds(Rectangle<float>(x*sx,y*sy,w*sx,h*sy).toNearestInt());};
    // Hit areas are aligned with what paint() draws (Documentation/layout.json): knob centres at
    // (247,438) and (1291,438), thumb centre travelling 527..1114 at y=666. Placing the controls a
    // few pixels off made the invisible thumb lag the drawn one and offset the rotary centres.
    place(warmth,109,304,276,268);place(mix,1153,304,276,268);place(wear,527,624,587,84);}
void CassetteEditor::paint(Graphics& g){g.fillAll(Colours::black);g.addTransform(AffineTransform::scale(getWidth()/1536.f,getHeight()/1024.f));g.setImageResamplingQuality(Graphics::highResamplingQuality);
    draw(g,panel,0,0,1536,1024);rotate(g,reel,558,449,208,angle);rotate(g,reel,979,449,208,angle*1.12f);draw(g,glass,426,311,690,274);
    auto knob=[&](float x,float v){draw(g,knobShadow,x-140,298,280,280);draw(g,knobBody,x-128,310,256,256);rotate(g,pointer,x,438,256,MathConstants<float>::pi*(-.75f+1.5f*v));};knob(247,float(warmth.getValue()));knob(1291,float(mix.getValue()));
    float x=527+587*float(wear.getValue());draw(g,thumbShadow,x-63,610,126,112);draw(g,thumb,x-48,624,96,84);
}
void CassetteEditor::timerCallback(){float input=processor.inputActivity.load(std::memory_order_relaxed);float target=(processor.transportPlaying.load(std::memory_order_relaxed)||input>.0003f)?(.025f+.07f*std::min(1.f,input*4)):0.f;velocity+=(target-velocity)*.18f;
    // Re-compositing the 3072x2048 panel at 30 Hz while the reels are parked wastes CPU inside a
    // DAW; skip the repaint only once the reels have fully stopped and resume on the next movement.
    if(target<=0.f&&velocity<1e-6f){velocity=0.f;return;}
    angle=std::fmod(angle+velocity,MathConstants<float>::twoPi);repaint();}
