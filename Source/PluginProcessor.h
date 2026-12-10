#pragma once
#include <juce_audio_processors/juce_audio_processors.h>
#include "TapeEngine.h"
class CassetteProcessor final : public juce::AudioProcessor {
public:
    CassetteProcessor();
    void prepareToPlay(double,int) override;
    void releaseResources() override {}
    void processBlock(juce::AudioBuffer<float>&,juce::MidiBuffer&) override;
    void processBlockBypassed(juce::AudioBuffer<float>&,juce::MidiBuffer&) override;
    bool isBusesLayoutSupported(const BusesLayout&) const override;
    juce::AudioProcessorEditor* createEditor() override;
    bool hasEditor() const override{return true;}
    const juce::String getName() const override{return "Cassette 90";}
    bool acceptsMidi() const override{return false;} bool producesMidi() const override{return false;}
    bool isMidiEffect() const override{return false;} double getTailLengthSeconds() const override{return .03;}
    int getNumPrograms() override{return 1;} int getCurrentProgram() override{return 0;}
    void setCurrentProgram(int) override {} const juce::String getProgramName(int) override{return "Default";}
    void changeProgramName(int,const juce::String&) override{}
    void getStateInformation(juce::MemoryBlock&) override; void setStateInformation(const void*,int) override;
    juce::AudioProcessorValueTreeState parameters;
    std::atomic<float> inputActivity{0}; std::atomic<bool> transportPlaying{false};
private:
    static juce::AudioProcessorValueTreeState::ParameterLayout makeLayout();
    cassette::TapeEngine engine;
    std::atomic<float>* wear=nullptr;std::atomic<float>* warmth=nullptr;std::atomic<float>* mix=nullptr;
    void render(juce::AudioBuffer<float>&,bool);
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(CassetteProcessor)
};
