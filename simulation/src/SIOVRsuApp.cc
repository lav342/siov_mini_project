#include "SIOVRsuApp.h"

using namespace veins;

Define_Module(veins::SIOVRsuApp);

void SIOVRsuApp::initialize(int stage)
{
    DemoBaseApplLayer::initialize(stage);
    if (stage == 0) {
        coordinator = dynamic_cast<SIOVCoordinator*>(getSimulation()->getModuleByPath("coordinator"));
    }
}

void SIOVRsuApp::onWSM(BaseFrame1609_4* frame)
{
    SIOVMessage* msg = dynamic_cast<SIOVMessage*>(frame);
    if (!msg) return;

    if (msg->getMsgCategory() == VERIFIED_EVENT_ALERT) {
        std::string evId = msg->getEventId();
        if (seenAlertIds.find(evId) == seenAlertIds.end()) {
            seenAlertIds.insert(evId);
            SIOVMessage* fwd = msg->dup();
            fwd->setSenderSumoId("RSU_0");
            sendDelayedDown(fwd, uniform(0.05, 0.25));
        }
    }
}
