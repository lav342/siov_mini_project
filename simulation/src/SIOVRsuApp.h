#pragma once

#include "veins/modules/application/ieee80211p/DemoBaseApplLayer.h"
#include "SIOVMessage_m.h"
#include "SIOVCoordinator.h"

#include <set>

namespace veins {

class SIOVRsuApp : public DemoBaseApplLayer {
public:
    void initialize(int stage) override;

protected:
    void onWSM(BaseFrame1609_4* frame) override;

private:
    SIOVCoordinator* coordinator = nullptr;
    std::set<std::string> seenAlertIds;
};

} // namespace veins
