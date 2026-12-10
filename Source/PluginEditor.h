#pragma once
#include "PluginProcessor.h"
#include <juce_gui_basics/juce_gui_basics.h>
class CassetteEditor final:public juce::AudioProcessorEditor,private juce::Timer {
public:
    explicit CassetteEditor(CassetteProcessor&);~CassetteEditor() override;
    void paint(juce::Graphics&) override;void resized() override;
private:
    // Invisible standard JUCE controls receive mouse, keyboard and accessibility events.
    struct ControlLook final:juce::LookAndFeel_V4 {
        void drawRotarySlider(juce::Graphics&,int,int,int,int,float,float,float,juce::Slider&) override{}
        void drawLinearSlider(juce::Graphics&,int,int,int,int,float,float,float,const juce::Slider::SliderStyle,juce::Slider&) override{}
    } look;
    CassetteProcessor& processor;juce::Slider warmth,mix,wear;
    using Attachment=juce::AudioProcessorValueTreeState::SliderAttachment;
    std::unique_ptr<Attachment> wa,ma,sa;
    juce::Image panel,reel,glass,knobShadow,knobBody,pointer,thumbShadow,thumb;
    float angle=0,velocity=0;
    void timerCallback() override;
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(CassetteEditor)
};
