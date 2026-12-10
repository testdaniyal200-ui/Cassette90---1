#include "PluginProcessor.h"
#include "PluginEditor.h"
using namespace juce;
AudioProcessorValueTreeState::ParameterLayout CassetteProcessor::makeLayout(){
    AudioProcessorValueTreeState::ParameterLayout l;
    auto add=[&](const char* id,const char* name,float def,bool percent){
        auto attrs=AudioParameterFloatAttributes().withStringFromValueFunction([percent](float v,int){return String(v*(percent?100.f:10.f),1)+(percent?" %":"");}).withValueFromStringFunction([percent](const String& s){return s.getFloatValue()/(percent?100.f:10.f);});
        l.add(std::make_unique<AudioParameterFloat>(ParameterID{id,1},name,NormalisableRange<float>(0,1,.001f),def,attrs));};
    add("wear","Wear",.25f,false);add("warmth","Warmth",.35f,false);add("mix","Mix",.70f,true);return l;
}
CassetteProcessor::CassetteProcessor():AudioProcessor(BusesProperties().withInput("Input",AudioChannelSet::stereo(),true).withOutput("Output",AudioChannelSet::stereo(),true)),parameters(*this,nullptr,"CASSETTE90_STATE",makeLayout()){
    wear=parameters.getRawParameterValue("wear");warmth=parameters.getRawParameterValue("warmth");mix=parameters.getRawParameterValue("mix");}
void CassetteProcessor::prepareToPlay(double sr,int){engine.prepare(sr,wear->load(),warmth->load(),mix->load());setLatencySamples(engine.latencySamples());inputActivity.store(0);transportPlaying.store(false);}
bool CassetteProcessor::isBusesLayoutSupported(const BusesLayout& l)const{auto out=l.getMainOutputChannelSet();return (out==AudioChannelSet::mono()||out==AudioChannelSet::stereo())&&out==l.getMainInputChannelSet();}
void CassetteProcessor::render(AudioBuffer<float>& b,bool bypass){ScopedNoDenormals no;for(int c=getTotalNumInputChannels();c<b.getNumChannels();++c)b.clear(c,0,b.getNumSamples());engine.process(b.getArrayOfWritePointers(),b.getNumChannels(),b.getNumSamples(),wear->load(),warmth->load(),mix->load(),bypass);inputActivity.store(engine.level(),std::memory_order_relaxed);bool playing=false;if(auto* p=getPlayHead())if(auto pos=p->getPosition())playing=pos->getIsPlaying();transportPlaying.store(playing,std::memory_order_relaxed);}
void CassetteProcessor::processBlock(AudioBuffer<float>& b,MidiBuffer&){render(b,false);}void CassetteProcessor::processBlockBypassed(AudioBuffer<float>& b,MidiBuffer&){render(b,true);}
void CassetteProcessor::getStateInformation(MemoryBlock& b){if(auto xml=parameters.copyState().createXml())copyXmlToBinary(*xml,b);}
void CassetteProcessor::setStateInformation(const void* data,int n){if(auto xml=getXmlFromBinary(data,n))if(xml->hasTagName(parameters.state.getType()))parameters.replaceState(ValueTree::fromXml(*xml));}
AudioProcessorEditor* CassetteProcessor::createEditor(){return new CassetteEditor(*this);}
AudioProcessor* JUCE_CALLTYPE createPluginFilter(){return new CassetteProcessor();}
