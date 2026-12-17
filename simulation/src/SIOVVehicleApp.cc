#include "SIOVVehicleApp.h"

#include <algorithm>
#include <cmath>
#include <sstream>

using namespace veins;

Define_Module(veins::SIOVVehicleApp);

SIOVVehicleApp::~SIOVVehicleApp()
{
    cancelAndDelete(tickEvt);
}

void SIOVVehicleApp::omnetToSumoApprox(const Coord& pos, double& sumoX, double& sumoY)
{
    // Erlangen convBoundary: (644465.09, 5491786.25) to (647071.55, 5494795.98), margin=25m
    const double minX = 644465.09;
    const double minY = 5491786.25;
    const double dimY = 5494795.98 - 5491786.25;
    const double margin = 25.0;
    sumoX = pos.x + minX - margin;
    sumoY = dimY - (pos.y - minY) + margin;
}

std::string SIOVVehicleApp::categoryName(int cat)
{
    switch (cat) {
        case MEMBER_REPORT: return "MEMBER_REPORT";
        case TRUST_FEEDBACK: return "TRUST_FEEDBACK";
        case EVENT_REPORT: return "EVENT_REPORT";
        case EVENT_VERIFICATION: return "EVENT_VERIFICATION";
        case VERIFIED_EVENT_ALERT: return "VERIFIED_EVENT_ALERT";
        case CLUSTER_HEAD_ANNOUNCEMENT: return "CLUSTER_HEAD_ANNOUNCEMENT";
        case CLUSTER_JOIN_REQUEST: return "CLUSTER_JOIN_REQUEST";
        case CLUSTER_LEAVE_NOTIFICATION: return "CLUSTER_LEAVE_NOTIFICATION";
        case CLUSTER_STATUS_UPDATE: return "CLUSTER_STATUS_UPDATE";
        default: return "UNKNOWN";
    }
}

std::string SIOVVehicleApp::trustCategory(double score)
{
    if (score >= 0.80) return "Highly Trusted";
    if (score >= 0.60) return "Trusted";
    if (score >= 0.40) return "Suspicious";
    return "Untrusted";
}

double SIOVVehicleApp::angleDiffDeg(double a, double b)
{
    double d = std::fmod(std::abs(a - b), 360.0);
    return (d > 180.0) ? (360.0 - d) : d;
}

void SIOVVehicleApp::initialize(int stage)
{
    DemoBaseApplLayer::initialize(stage);
    if (stage == 0) {
        coordinator = dynamic_cast<SIOVCoordinator*>(getSimulation()->getModuleByPath("coordinator"));
        tickInterval = par("tickInterval").doubleValue();
        commRange = par("commRange").doubleValue();
        neighborTimeout = par("neighborTimeout").doubleValue();
        maxClusterSize = par("maxClusterSize").intValue();
        clusterHysteresis = par("clusterHysteresis").doubleValue();
        minClusterResidence = par("minClusterResidence").doubleValue();
        chHysteresis = par("chHysteresis").doubleValue();
        minLeadershipTime = par("minLeadershipTime").doubleValue();
        chTrustThreshold = par("chTrustThreshold").doubleValue();
        corroborationThreshold = par("corroborationThreshold").intValue();
        eventExpiryWindow = par("eventExpiryWindow").doubleValue();
        onOffCycleSeconds = par("onOffCycleSeconds").doubleValue();
        onOffDutyRatio = par("onOffDutyRatio").doubleValue();
        tickEvt = new cMessage("siov_tick");
    }
    else if (stage == 1) {
        mySumoId = mobility->getExternalId();
        spawnTime = simTime().dbl();
        if (coordinator) commRange = coordinator->getCommRange();
        scheduleAt(simTime() + uniform(0.05, 0.25), tickEvt);
    }
}

void SIOVVehicleApp::finish()
{
    if (myRole == "MEMBER" && !currentChId.empty()) {
        // Record graceful leave on arrival
        if (coordinator) {
            double now = simTime().dbl();
            coordinator->logMessage(now, now, 0.0, mySumoId, currentChId, myId, -1,
                                    "CLUSTER_LEAVE_NOTIFICATION", currentClusterId, "",
                                    "", "", "", 0.0, 0.0, "", 0.0, 0.0, false, "TX_LEAVE");
        }
    }
    DemoBaseApplLayer::finish();
}

void SIOVVehicleApp::handlePositionUpdate(cObject* obj)
{
    DemoBaseApplLayer::handlePositionUpdate(obj);
}

void SIOVVehicleApp::handleSelfMsg(cMessage* msg)
{
    if (msg == tickEvt) {
        runTick();
        scheduleAt(simTime() + tickInterval, tickEvt);
    }
    else {
        DemoBaseApplLayer::handleSelfMsg(msg);
    }
}

SIOVMessage* SIOVVehicleApp::createSIOVMsg(int category, const std::string& receiverSumoId, LAddress::L2Type l2Dest)
{
    SIOVMessage* m = new SIOVMessage(categoryName(category).c_str());
    populateWSM(m, l2Dest);
    m->setMsgCategory(category);
    m->setSenderSumoId(mySumoId.c_str());
    m->setReceiverSumoId(receiverSumoId.c_str());
    m->setSenderAddress(myId);
    m->setClusterId(currentClusterId.c_str());
    m->setSenderRole(myRole.c_str());
    m->setMemberCount(static_cast<int>(myMembers.size()));
    m->setChScore(myLastChScore);
    m->setCreationTime(simTime());
    m->setSeqNum(++seqCounter);
    return m;
}

void SIOVVehicleApp::transmitMsg(SIOVMessage* msg, double actualSpeed, const std::string& roadEdge, const Coord& pos)
{
    msg->setSenderPosX(pos.x);
    msg->setSenderPosY(pos.y);
    msg->setRoadEdge(roadEdge.c_str());
    appTxCount++;
    if (coordinator) {
        coordinator->logMessage(simTime().dbl(), simTime().dbl(), 0.0, mySumoId,
                                msg->getReceiverSumoId(), myId, -1,
                                categoryName(msg->getMsgCategory()),
                                msg->getClusterId(), msg->getTargetClusterId(),
                                msg->getEventId(), msg->getEventType(), msg->getEventState(),
                                msg->getReportedSpeed(), actualSpeed, roadEdge,
                                pos.x, pos.y, msg->isMaliciousTx(), "TX");
    }
    sendDown(msg);
}

void SIOVVehicleApp::pruneNeighbors(double now)
{
    for (auto it = neighbors.begin(); it != neighbors.end();) {
        if (now - it->second.lastSeen > neighborTimeout) {
            myMembers.erase(it->first);
            memberTrustTable.erase(it->first);
            it = neighbors.erase(it);
        }
        else {
            ++it;
        }
    }
    // Also clean stale members if not seen recently
    for (auto it = myMembers.begin(); it != myMembers.end();) {
        if (*it != mySumoId && neighbors.find(*it) == neighbors.end()) {
            memberTrustTable.erase(*it);
            it = myMembers.erase(it);
        }
        else {
            ++it;
        }
    }
}

double SIOVVehicleApp::computeNeighbourScore() const
{
    return std::min(1.0, static_cast<double>(neighbors.size()) / 10.0);
}

double SIOVVehicleApp::computeLinkQuality() const
{
    if (neighbors.empty()) return 0.5;
    double sum = 0.0;
    for (const auto& kv : neighbors) {
        int expCnt = std::max(1, kv.second.expectedCount);
        sum += std::min(1.0, static_cast<double>(kv.second.rxCount) / static_cast<double>(expCnt));
    }
    return sum / static_cast<double>(neighbors.size());
}

double SIOVVehicleApp::computeMobilityStability() const
{
    if (speedHistory.size() < 2) return 0.85;
    double meanV = 0.0;
    for (double v : speedHistory) meanV += v;
    meanV /= speedHistory.size();
    double varV = 0.0;
    for (double v : speedHistory) varV += (v - meanV) * (v - meanV);
    double stdV = std::sqrt(varV / speedHistory.size());
    double speedConsistency = std::max(0.0, 1.0 - stdV / 10.0);

    double maxHeadDiff = 0.0;
    for (size_t i = 1; i < headingHistory.size(); ++i) {
        maxHeadDiff = std::max(maxHeadDiff, angleDiffDeg(headingHistory[i], headingHistory[i - 1]));
    }
    double headingConsistency = std::max(0.0, 1.0 - maxHeadDiff / 90.0);
    return 0.5 * speedConsistency + 0.5 * headingConsistency;
}

double SIOVVehicleApp::computeMyChScore() const
{
    double nScore = computeNeighbourScore();
    double lQual = computeLinkQuality();
    double mStab = computeMobilityStability();
    double tScore = std::max(0.0, std::min(1.0, myOwnTrustEstimate));
    return 0.30 * nScore + 0.25 * lQual + 0.25 * mStab + 0.20 * tScore;
}

double SIOVVehicleApp::computeSuitabilityForCandidate(const NeighborInfo& ch) const
{
    Coord myPos = mobility->getPositionAt(simTime());
    double mySpeed = mobility->getSpeed();
    double myHeading = mobility->getHeading().getRad() * 180.0 / M_PI;

    double dist = myPos.distance(ch.pos);
    if (dist > commRange) return -1.0;
    if (ch.memberCount >= maxClusterSize && ch.clusterId != currentClusterId) return -1.0;

    double prox = std::max(0.0, 1.0 - dist / commRange);
    double reach = std::min(1.0, static_cast<double>(ch.rxCount) / std::max(1, ch.expectedCount));
    double speedSim = std::max(0.0, 1.0 - std::abs(mySpeed - ch.speed) / 20.0);
    double radDiff = angleDiffDeg(myHeading, ch.headingDeg) * M_PI / 180.0;
    double dirSim = (1.0 + std::cos(radDiff)) * 0.5;
    double linkStab = std::min(1.0, (simTime().dbl() - ch.firstSeen) / 10.0);

    return 0.25 * prox + 0.20 * reach + 0.20 * speedSim + 0.20 * dirSim + 0.15 * linkStab;
}

void SIOVVehicleApp::becomeClusterHead(double now, const std::string& reason, double oldScore)
{
    std::string oldCh = currentChId;
    if (currentClusterId.empty() || myRole != "CH") {
        currentClusterId = "CL_" + mySumoId;
    }
    myRole = "CH";
    currentChId = mySumoId;
    leadershipStartTime = now;
    clusterJoinTime = now;
    myMembers.clear();
    myMembers.insert(mySumoId);
    // Initialize member records for existing cluster neighbors if any
    if (coordinator) {
        coordinator->logElection(now, currentClusterId, oldCh, mySumoId, reason,
                                 myLastChScore, oldScore, computeNeighbourScore(),
                                 computeLinkQuality(), computeMobilityStability(), myOwnTrustEstimate);
    }
}

void SIOVVehicleApp::joinCluster(const NeighborInfo& ch, double now)
{
    Coord pos = mobility->getPositionAt(simTime());
    double actualSpeed = mobility->getSpeed();
    std::string roadEdge = mobility->getRoadId();

    if (myRole == "MEMBER" && !currentClusterId.empty() && currentClusterId != ch.clusterId) {
        leaveCurrentCluster(now, "SWITCH_CLUSTER");
    }

    currentClusterId = ch.clusterId;
    currentChId = ch.sumoId;
    myRole = "MEMBER";
    clusterJoinTime = now;
    myMembers.clear();
    memberTrustTable.clear();
    intraRecommendations.clear();

    SIOVMessage* joinMsg = createSIOVMsg(CLUSTER_JOIN_REQUEST, ch.sumoId);
    joinMsg->setTargetClusterId(ch.clusterId.c_str());
    joinMsg->setReportedSpeed(actualSpeed);
    joinMsg->setHeadingDeg(mobility->getHeading().getRad() * 180.0 / M_PI);
    transmitMsg(joinMsg, actualSpeed, roadEdge, pos);
}

void SIOVVehicleApp::leaveCurrentCluster(double now, const std::string& reason)
{
    if (currentChId.empty() || currentChId == mySumoId) return;
    Coord pos = mobility->getPositionAt(simTime());
    double actualSpeed = mobility->getSpeed();
    std::string roadEdge = mobility->getRoadId();

    SIOVMessage* leaveMsg = createSIOVMsg(CLUSTER_LEAVE_NOTIFICATION, currentChId);
    leaveMsg->setTargetClusterId(currentClusterId.c_str());
    leaveMsg->setEvidenceSummary(reason.c_str());
    transmitMsg(leaveMsg, actualSpeed, roadEdge, pos);
}

void SIOVVehicleApp::updateClusteringAndElection(double now)
{
    myLastChScore = computeMyChScore();

    // Find best reachable CH among neighbors
    bool foundBestCh = false;
    NeighborInfo bestCh;
    double bestSuit = -1.0;

    for (const auto& kv : neighbors) {
        if (kv.second.role == "CH") {
            double s = computeSuitabilityForCandidate(kv.second);
            if (s > bestSuit) {
                bestSuit = s;
                bestCh = kv.second;
                foundBestCh = true;
            }
        }
    }

    if (myRole == "CH") {
        // Check if CH should step down: low trust
        if (myOwnTrustEstimate < chTrustThreshold && foundBestCh) {
            std::string oldCid = currentClusterId;
            joinCluster(bestCh, now);
            if (coordinator) {
                coordinator->logElection(now, oldCid, mySumoId, bestCh.sumoId, "CH_LOW_TRUST",
                                         bestCh.chScore, myLastChScore, computeNeighbourScore(),
                                         computeLinkQuality(), computeMobilityStability(), myOwnTrustEstimate);
            }
            return;
        }
        // Merge singleton/small CH into a nearby stronger CH after leadership grace period
        if (foundBestCh && myMembers.size() <= 2 && (now - leadershipStartTime >= minLeadershipTime)) {
            double distToCh = mobility->getPositionAt(simTime()).distance(bestCh.pos);
            if (distToCh <= 0.85 * commRange &&
                (bestCh.memberCount > static_cast<int>(myMembers.size()) + 1 ||
                 (bestCh.memberCount == static_cast<int>(myMembers.size()) && bestCh.chScore > myLastChScore + 0.05))) {
                std::string oldCid = currentClusterId;
                joinCluster(bestCh, now);
                if (coordinator) {
                    coordinator->logElection(now, oldCid, mySumoId, bestCh.sumoId, "CH_CLUSTER_MERGE",
                                             bestCh.chScore, myLastChScore, computeNeighbourScore(),
                                             computeLinkQuality(), computeMobilityStability(), myOwnTrustEstimate);
                }
                return;
            }
        }
        // Check if an intra-cluster member clearly outscores current CH beyond hysteresis
        if (now - leadershipStartTime >= minLeadershipTime) {
            std::string bestMember;
            double bestMemberScore = myLastChScore + chHysteresis;
            for (const auto& mId : myMembers) {
                if (mId == mySumoId) continue;
                auto nit = neighbors.find(mId);
                auto tit = memberTrustTable.find(mId);
                double mTrust = (tit != memberTrustTable.end()) ? tit->second.temporalTrust : 0.75;
                if (nit != neighbors.end() && mTrust >= chTrustThreshold && nit->second.chScore > bestMemberScore) {
                    bestMemberScore = nit->second.chScore;
                    bestMember = mId;
                }
            }
            if (!bestMember.empty()) {
                if (coordinator) {
                    coordinator->logElection(now, currentClusterId, mySumoId, bestMember, "HYSTERESIS_HANDOFF",
                                             bestMemberScore, myLastChScore, computeNeighbourScore(),
                                             computeLinkQuality(), computeMobilityStability(), myOwnTrustEstimate);
                }
                auto nit = neighbors.find(bestMember);
                if (nit != neighbors.end()) {
                    myRole = "MEMBER";
                    currentChId = bestMember;
                    clusterJoinTime = now;
                    myMembers.clear();
                    memberTrustTable.clear();
                }
                return;
            }
        }
        return;
    }

    if (myRole == "MEMBER") {
        auto chIt = neighbors.find(currentChId);
        bool chLost = (chIt == neighbors.end());
        bool chOutOfRange = (!chLost && mobility->getPositionAt(simTime()).distance(chIt->second.pos) > commRange);
        bool chDemoted = (!chLost && chIt->second.role != "CH");

        if (chLost || chOutOfRange || chDemoted) {
            std::string reason = chLost ? "CH_TIMEOUT_OR_FAILURE" : (chOutOfRange ? "CH_OUT_OF_RANGE" : "CH_STEPPED_DOWN");
            std::string oldCid = currentClusterId;
            std::string oldCh = currentChId;

            if (foundBestCh) {
                joinCluster(bestCh, now);
                if (coordinator) {
                    coordinator->logElection(now, oldCid, oldCh, bestCh.sumoId, reason,
                                             bestCh.chScore, 0.0, computeNeighbourScore(),
                                             computeLinkQuality(), computeMobilityStability(), myOwnTrustEstimate);
                }
            }
            else if (myOwnTrustEstimate >= chTrustThreshold) {
                // Re-elect self (or highest-scoring eligible neighbor becomes CH via deterministic tie-break)
                bool higherNeighbor = false;
                for (const auto& kv : neighbors) {
                    if (kv.second.chScore > myLastChScore + 0.02 ||
                        (std::abs(kv.second.chScore - myLastChScore) <= 0.02 && kv.first < mySumoId)) {
                        higherNeighbor = true;
                        break;
                    }
                }
                if (!higherNeighbor) {
                    becomeClusterHead(now, reason, 0.0);
                }
                else {
                    myRole = "UNCLUSTERED";
                    currentClusterId.clear();
                    currentChId.clear();
                }
            }
            return;
        }

        // Hysteresis switch to a significantly better CH
        if (foundBestCh && bestCh.clusterId != currentClusterId && (now - clusterJoinTime >= minClusterResidence)) {
            double curSuit = computeSuitabilityForCandidate(chIt->second);
            if (bestSuit > curSuit + clusterHysteresis) {
                joinCluster(bestCh, now);
            }
        }
        return;
    }

    // UNCLUSTERED: join best CH or elect self after brief neighbor discovery window
    if (foundBestCh) {
        joinCluster(bestCh, now);
    }
    else if (now - spawnTime >= 1.5 && myOwnTrustEstimate >= chTrustThreshold) {
        bool higherNeighbor = false;
        for (const auto& kv : neighbors) {
            if (kv.second.chScore > myLastChScore + 0.02 ||
                (std::abs(kv.second.chScore - myLastChScore) <= 0.02 && kv.first < mySumoId)) {
                higherNeighbor = true;
                break;
            }
        }
        if (!higherNeighbor) {
            becomeClusterHead(now, "INITIAL_FORMATION", 0.0);
        }
    }
}

void SIOVVehicleApp::evaluateMemberTrustAndSendFeedback(double now)
{
    if (myRole != "CH") return;

    Coord myPos = mobility->getPositionAt(simTime());
    double actualSpeed = mobility->getSpeed();
    std::string roadEdge = mobility->getRoadId();

    // Compute neighbor median speed for corroborating legitimate congestion/braking
    std::vector<double> peerSpeeds;
    for (const auto& kv : neighbors) {
        if (myMembers.count(kv.first)) peerSpeeds.push_back(kv.second.speed);
    }
    double medianPeerSpeed = actualSpeed;
    if (!peerSpeeds.empty()) {
        std::sort(peerSpeeds.begin(), peerSpeeds.end());
        medianPeerSpeed = peerSpeeds[peerSpeeds.size() / 2];
    }

    // Step 1: Update Direct Trust (MC, CR, BC, DT) for all cluster members
    for (const auto& mId : myMembers) {
        if (mId == mySumoId) continue;
        auto& rec = memberTrustTable[mId];
        rec.vehicleId = mId;
        rec.reportsExpected += 1;

        // 1. Communication Reliability (CR)
        double cr = std::min(1.0, static_cast<double>(rec.reportsReceived) / std::max(1, rec.reportsExpected));
        rec.commReliability = cr;

        // 2. Message Consistency (MC)
        double mc = rec.messageConsistency;
        auto nit = neighbors.find(mId);
        if (nit != neighbors.end() && rec.hasLastPos) {
            double dtWindow = now - rec.lastReportTime;
            if (dtWindow <= 2.5) {
                double trajSpeed = nit->second.speed;
                double diff = std::abs(rec.lastReportedSpeed - trajSpeed);
                double speedPenalty = (diff > 3.0) ? std::min(1.0, (diff - 3.0) / 12.0) : 0.0;
                if (diff > 5.0 && std::abs(rec.lastReportedSpeed - medianPeerSpeed) > 8.0) {
                    speedPenalty = std::min(1.0, speedPenalty + 0.15);
                }
                mc = std::max(0.0, 1.0 - speedPenalty);
            }
        }
        if (rec.rejectedEventsCount > 0) {
            mc = std::max(0.0, mc - std::min(0.65, 0.35 * rec.rejectedEventsCount));
        }
        rec.messageConsistency = mc;
        rec.mcHistory.push_back(mc);
        if (rec.mcHistory.size() > 8) rec.mcHistory.pop_front();

        // 3. Behavioural Consistency (BC)
        double meanMc = 0.0;
        for (double x : rec.mcHistory) meanMc += x;
        meanMc /= std::max<size_t>(1, rec.mcHistory.size());
        double varMc = 0.0;
        for (double x : rec.mcHistory) varMc += (x - meanMc) * (x - meanMc);
        double stdMc = std::sqrt(varMc / std::max<size_t>(1, rec.mcHistory.size()));
        double baseBc = std::max(0.0, std::min(1.0, meanMc * (1.0 - stdMc)));
        // Penalize persistent extreme recommender inconsistency without penalizing single benign fluctuations
        if (rec.inconsistentRecCount >= 2 && rec.recCredibility < 0.70) {
            baseBc = std::max(0.0, baseBc * rec.recCredibility);
        }
        rec.behaviouralConsistency = baseBc;

        // Direct Trust: DT = 0.4*MC + 0.3*CR + 0.3*BC (kept distinct from indirect recommendations)
        rec.directTrust = std::max(0.0, std::min(1.0, 0.4 * rec.messageConsistency + 0.3 * rec.commReliability + 0.3 * rec.behaviouralConsistency));
    }

    // Step 2: Recommendation-Integrity Evaluation
    std::map<std::string, std::vector<double>> recsByTarget;
    for (const auto& rkv : intraRecommendations) {
        const std::string& kId = rkv.first.first;
        const std::string& jId = rkv.first.second;
        if (myMembers.count(kId) && myMembers.count(jId)) {
            recsByTarget[jId].push_back(rkv.second);
        }
    }

    for (const auto& kId : myMembers) {
        if (kId == mySumoId) continue;
        auto& kRec = memberTrustTable[kId];
        double sumDev = 0.0;
        int cnt = 0;
        for (const auto& rkv : intraRecommendations) {
            if (rkv.first.first != kId) continue;
            const std::string& jId = rkv.first.second;
            if (!myMembers.count(jId)) continue;
            double recVal = rkv.second;
            double chDt = memberTrustTable.count(jId) ? memberTrustTable[jId].directTrust : 0.85;
            double refVal = chDt;
            auto& peerList = recsByTarget[jId];
            if (peerList.size() >= 3) {
                std::vector<double> sortedPeers = peerList;
                std::sort(sortedPeers.begin(), sortedPeers.end());
                double peerMed = sortedPeers[sortedPeers.size() / 2];
                refVal = 0.5 * chDt + 0.5 * peerMed;
            }
            sumDev += std::abs(recVal - refVal);
            cnt++;
        }
        if (cnt > 0) {
            double meanDev = sumDev / static_cast<double>(cnt);
            kRec.recDeviation = meanDev;
            if (meanDev > 0.30) {
                kRec.inconsistentRecCount += 1;
                double instantCred = std::max(0.0, 1.0 - meanDev);
                kRec.recCredibility = std::max(0.0, std::min(1.0, 0.65 * kRec.recCredibility + 0.35 * instantCred));
            }
            else {
                kRec.recCredibility = std::max(0.0, std::min(1.0, 0.85 * kRec.recCredibility + 0.15 * 1.0));
            }
        }
        else {
            kRec.recDeviation = 0.0;
        }
    }

    // Step 3: Robust Indirect Trust (IT) & Dynamic Temporal Trust
    for (const auto& mId : myMembers) {
        if (mId == mySumoId) continue;
        auto& rec = memberTrustTable[mId];

        int extremeMismatchCount = 0;
        for (const auto& kId : myMembers) {
            if (kId == mySumoId || kId == mId) continue;
            auto recIt = intraRecommendations.find({kId, mId});
            if (recIt != intraRecommendations.end() && std::abs(recIt->second - rec.directTrust) > 0.35) {
                extremeMismatchCount++;
            }
        }

        double num = 0.0;
        double den = 0.0;
        for (const auto& kId : myMembers) {
            if (kId == mySumoId || kId == mId) continue;
            auto kTrustIt = memberTrustTable.find(kId);
            double tik = (kTrustIt != memberTrustTable.end()) ? kTrustIt->second.temporalTrust : 0.75;
            double kCred = (kTrustIt != memberTrustTable.end()) ? kTrustIt->second.recCredibility : 1.0;
            if (tik < 0.60 || kCred < 0.55) continue;
            auto recIt = intraRecommendations.find({kId, mId});
            if (recIt != intraRecommendations.end()) {
                // Prevent single malicious recommendation from poisoning an honest vehicle's trust
                if (std::abs(recIt->second - rec.directTrust) > 0.35 && extremeMismatchCount < 2) {
                    continue;
                }
                double w = tik * kCred;
                num += recIt->second * w;
                den += w;
            }
        }
        rec.indirectTrust = (den > 1e-6) ? std::max(0.0, std::min(1.0, num / den)) : rec.directTrust;

        rec.combinedTrust = std::max(0.0, std::min(1.0, 0.7 * rec.directTrust + 0.3 * rec.indirectTrust));
        rec.temporalTrust = std::max(0.0, std::min(1.0, 0.8 * rec.temporalTrust + 0.2 * rec.combinedTrust));

        std::string cat = trustCategory(rec.temporalTrust);

        if (coordinator) {
            coordinator->logTrustDecision(now, currentClusterId, mySumoId, mId,
                                          rec.directTrust, rec.indirectTrust, rec.combinedTrust,
                                          rec.temporalTrust, rec.messageConsistency,
                                          rec.commReliability, rec.behaviouralConsistency, cat,
                                          rec.recCredibility, rec.recDeviation);
        }

        // Send private TRUST_FEEDBACK ONLY to this member
        SIOVMessage* tf = createSIOVMsg(TRUST_FEEDBACK, mId);
        tf->setTargetClusterId(currentClusterId.c_str());
        tf->setTrustFeedbackScore(rec.temporalTrust);
        tf->setEvidenceSummary(cat.c_str());
        transmitMsg(tf, actualSpeed, roadEdge, myPos);
    }
}

void SIOVVehicleApp::evaluatePendingEvents(double now)
{
    if (myRole != "CH") return;

    Coord myPos = mobility->getPositionAt(simTime());
    double actualSpeed = mobility->getSpeed();
    std::string roadEdge = mobility->getRoadId();

    for (auto it = pendingEvents.begin(); it != pendingEvents.end();) {
        PendingEvent& ev = it->second;
        if (now > ev.expiryTime) {
            it = pendingEvents.erase(it);
            continue;
        }

        std::string oldState = ev.state;
        int nRep = static_cast<int>(ev.uniqueReporters.size());

        // Evidence-based decision:
        // Verify if >= corroborationThreshold unique reporters AND weightedSupport >= 1.15
        // Reject if single untrusted reporter (<0.45) after 4s without corroboration
        if (nRep >= corroborationThreshold && ev.weightedSupport >= 1.15) {
            ev.state = "VERIFIED";
        }
        else if (nRep == 1 && ev.weightedSupport < 0.45 && (now - ev.firstSeen >= 4.0)) {
            ev.state = "REJECTED";
        }
        else if (nRep == 1 && (now - ev.firstSeen >= 10.0)) {
            // Uncorroborated single report after 10s cannot stay verified -> reject false/unconfirmed report
            ev.state = "REJECTED";
        }

        if (ev.state == "REJECTED" && oldState != "REJECTED") {
            auto tit = memberTrustTable.find(ev.initialReporter);
            if (tit != memberTrustTable.end()) {
                tit->second.rejectedEventsCount += 1;
            }
        }

        if (ev.state != oldState || (!ev.disseminated && ev.state == "VERIFIED")) {
            std::ostringstream repList;
            bool first = true;
            for (const auto& r : ev.uniqueReporters) {
                if (!first) repList << ";";
                repList << r;
                first = false;
            }
            double sx, sy;
            omnetToSumoApprox(ev.pos, sx, sy);
            std::ostringstream evSum;
            evSum << "unique_reporters=" << nRep << ";weighted_support=" << ev.weightedSupport;

            if (coordinator) {
                coordinator->logEvent(now, ev.eventId, ev.eventType, ev.roadEdge,
                                      ev.pos.x, ev.pos.y, sx, sy, ev.severity,
                                      ev.initialReporter, currentClusterId, ev.state,
                                      nRep, repList.str(), ev.expiryTime, evSum.str());
            }

            // Send EVENT_VERIFICATION to own cluster members
            SIOVMessage* verMsg = createSIOVMsg(EVENT_VERIFICATION, currentClusterId);
            verMsg->setEventId(ev.eventId.c_str());
            verMsg->setEventType(ev.eventType.c_str());
            verMsg->setEventState(ev.state.c_str());
            verMsg->setRoadEdge(ev.roadEdge.c_str());
            verMsg->setEventPosX(ev.pos.x);
            verMsg->setEventPosY(ev.pos.y);
            verMsg->setSeverity(ev.severity);
            verMsg->setExpiryTime(ev.expiryTime);
            verMsg->setEvidenceSummary(evSum.str().c_str());
            transmitMsg(verMsg, actualSpeed, roadEdge, myPos);

            // If VERIFIED, disseminate VERIFIED_EVENT_ALERT to other CHs (NO private trust tables!)
            if (ev.state == "VERIFIED" && !ev.disseminated) {
                ev.disseminated = true;
                SIOVMessage* alert = createSIOVMsg(VERIFIED_EVENT_ALERT, "ALL_CHS");
                alert->setTargetClusterId("ALL_CLUSTERS");
                alert->setEventId(ev.eventId.c_str());
                alert->setEventType(ev.eventType.c_str());
                alert->setEventState("VERIFIED");
                alert->setRoadEdge(ev.roadEdge.c_str());
                alert->setEventPosX(ev.pos.x);
                alert->setEventPosY(ev.pos.y);
                alert->setSeverity(ev.severity);
                alert->setExpiryTime(ev.expiryTime);
                alert->setEvidenceSummary(evSum.str().c_str());
                alert->setTrustFeedbackScore(-1.0); // Enforce trust privacy rule
                relayedAlerts.insert(ev.eventId);
                transmitMsg(alert, actualSpeed, roadEdge, myPos);
            }
        }
        ++it;
    }
}

void SIOVVehicleApp::handleHazardInteractionsAndAttacks(double now, const Coord& pos, double actualSpeed, const std::string& roadEdge)
{
    if (!coordinator) return;

    // 1. Check SUMO Pothole physical interaction & genuine detection
    ActiveHazard potholeHaz;
    if (coordinator->checkPhysicalPothole(roadEdge, pos, now, potholeHaz)) {
        if (!inPotholeZone) {
            inPotholeZone = true;
            traciVehicle->slowDown(potholeHaz.speedLimit, 2.0);
            traciVehicle->setMaxSpeed(potholeHaz.speedLimit);
        }
        if (reportedPhysicalHazards.find(potholeHaz.id) == reportedPhysicalHazards.end() && !currentChId.empty()) {
            reportedPhysicalHazards.insert(potholeHaz.id);
            SIOVMessage* rep = createSIOVMsg(EVENT_REPORT, currentChId);
            rep->setEventId(potholeHaz.id.c_str());
            rep->setEventType("POTHOLE");
            rep->setEventState("PROVISIONAL");
            rep->setRoadEdge(potholeHaz.edge.c_str());
            rep->setEventPosX(potholeHaz.omnetPos.x);
            rep->setEventPosY(potholeHaz.omnetPos.y);
            rep->setSeverity(potholeHaz.severity);
            rep->setExpiryTime(potholeHaz.endTime);
            rep->setEvidenceSummary("physical_pothole_deceleration");
            transmitMsg(rep, actualSpeed, roadEdge, pos);
        }
    }
    else if (inPotholeZone) {
        inPotholeZone = false;
        traciVehicle->setMaxSpeed(15.0);
    }

    // 2. Check SUMO Accident trigger for involved vehicle
    double accDur = 0.0;
    std::string accId;
    double sx, sy;
    omnetToSumoApprox(pos, sx, sy);
    if (coordinator->shouldTriggerAccident(mySumoId, roadEdge, pos, sx, sy, now, accDur, accId)) {
        isAccidentVehicle = true;
        accidentEndTime = now + accDur;
        traciVehicle->setSpeed(0.0);
        findHost()->getDisplayString().setTagArg("i", 1, "red");
    }
    if (isAccidentVehicle && now >= accidentEndTime) {
        isAccidentVehicle = false;
        traciVehicle->setSpeed(-1.0);
    }

    // 3. Nearby vehicles detect physical accident & report
    ActiveHazard accHaz;
    if (!isAccidentVehicle && coordinator->checkPhysicalAccident(roadEdge, pos, now, accHaz)) {
        if (reportedPhysicalHazards.find(accHaz.id) == reportedPhysicalHazards.end() && !currentChId.empty()) {
            reportedPhysicalHazards.insert(accHaz.id);
            SIOVMessage* rep = createSIOVMsg(EVENT_REPORT, currentChId);
            rep->setEventId(accHaz.id.c_str());
            rep->setEventType("ACCIDENT");
            rep->setEventState("PROVISIONAL");
            rep->setRoadEdge(accHaz.edge.c_str());
            rep->setEventPosX(accHaz.omnetPos.x);
            rep->setEventPosY(accHaz.omnetPos.y);
            rep->setSeverity(accHaz.severity);
            rep->setExpiryTime(accHaz.endTime);
            rep->setEvidenceSummary("physical_stopped_vehicle_congestion");
            transmitMsg(rep, actualSpeed, roadEdge, pos);
        }
    }

    // 4. Attack injection (false event / false traffic rec)
    std::string atkType;
    double atkStart = 0.0, atkEnd = 0.0;
    if (coordinator->getActiveAttack(mySumoId, now, atkType, atkStart, atkEnd)) {
        bool onOffActive = true;
        if (atkType == "ON_OFF") {
            double phase = std::fmod(now - atkStart, onOffCycleSeconds);
            onOffActive = (phase >= onOffCycleSeconds * (1.0 - onOffDutyRatio));
        }

        if (onOffActive && (atkType == "FALSE_ACCIDENT" || atkType == "FALSE_POTHOLE" || atkType == "FALSE_ROAD_EVENT")) {
            if (now - lastFalseEventTxTime >= 6.0 && !currentChId.empty()) {
                lastFalseEventTxTime = now;
                std::string fakeType = (atkType == "FALSE_ACCIDENT") ? "ACCIDENT" :
                                       ((atkType == "FALSE_POTHOLE") ? "POTHOLE" : "ROAD_HAZARD");
                std::string fakeId = "FAKE_" + fakeType + "_" + mySumoId + "_" + std::to_string(static_cast<int>(now));
                SIOVMessage* fakeRep = createSIOVMsg(EVENT_REPORT, currentChId);
                fakeRep->setEventId(fakeId.c_str());
                fakeRep->setEventType(fakeType.c_str());
                fakeRep->setEventState("PROVISIONAL");
                fakeRep->setRoadEdge(roadEdge.c_str());
                fakeRep->setEventPosX(pos.x + 480.0);
                fakeRep->setEventPosY(pos.y - 480.0);
                fakeRep->setSeverity(3);
                fakeRep->setExpiryTime(now + 45.0);
                fakeRep->setEvidenceSummary("injected_false_event");
                fakeRep->setIsMaliciousTx(true);
                transmitMsg(fakeRep, actualSpeed, roadEdge, pos);

                coordinator->logAttack(now, mySumoId, atkType, atkStart, atkEnd, "NONE", fakeType + "@" + roadEdge);
            }
        }
        else if (onOffActive && atkType == "FALSE_TRAFFIC_REC" && !currentChId.empty() && !neighbors.empty()) {
            // Poisoned recommendation is attached on the single MEMBER_REPORT in runTick(); log attack ground truth here
            for (const auto& kv : neighbors) {
                if (kv.second.clusterId == currentClusterId && kv.first != currentChId && kv.first != mySumoId) {
                    coordinator->logAttack(now, mySumoId, atkType, atkStart, atkEnd, "0.85", "0.05");
                    break;
                }
            }
        }
    }
}

void SIOVVehicleApp::runTick()
{
    double now = simTime().dbl();
    Coord pos = mobility->getPositionAt(simTime());
    double actualSpeed = mobility->getSpeed();
    double headingDeg = mobility->getHeading().getRad() * 180.0 / M_PI;
    std::string roadEdge = mobility->getRoadId();

    speedHistory.push_back(actualSpeed);
    if (speedHistory.size() > 8) speedHistory.pop_front();
    headingHistory.push_back(headingDeg);
    if (headingHistory.size() > 8) headingHistory.pop_front();

    // Check simulated CH failure: if failed, stop transmitting beacons/announcements so cluster detects timeout!
    if (coordinator && coordinator->isVehicleFailedCH(mySumoId, myRole, now)) {
        double sx, sy;
        omnetToSumoApprox(pos, sx, sy);
        coordinator->logTelemetry(now, mySumoId, myId, pos.x, pos.y, sx, sy, actualSpeed, actualSpeed,
                                  headingDeg, roadEdge, currentClusterId, "CH_FAILED", currentChId,
                                  appTxCount, appRxCount, false, "");
        return;
    }

    pruneNeighbors(now);
    updateClusteringAndElection(now);

    // Determine reported speed (apply FALSE_SPEED / ON_OFF attack if active)
    double reportedSpeed = actualSpeed;
    bool isMalActive = false;
    std::string activeAtkType = "";
    if (coordinator) {
        std::string atkType;
        double atkStart = 0.0, atkEnd = 0.0;
        if (coordinator->getActiveAttack(mySumoId, now, atkType, atkStart, atkEnd)) {
            bool onOffActive = true;
            if (atkType == "ON_OFF") {
                double phase = std::fmod(now - atkStart, onOffCycleSeconds);
                onOffActive = (phase >= onOffCycleSeconds * (1.0 - onOffDutyRatio));
            }
            if (onOffActive) {
                isMalActive = true;
                activeAtkType = atkType;
                if (atkType == "FALSE_SPEED" || atkType == "ON_OFF") {
                    reportedSpeed = actualSpeed + 16.5;
                    coordinator->logAttack(now, mySumoId, atkType, atkStart, atkEnd,
                                           std::to_string(actualSpeed), std::to_string(reportedSpeed));
                }
            }
        }
    }

    // Increment expected beacon count for neighbors
    for (auto& kv : neighbors) {
        kv.second.expectedCount += 1;
    }

    // 1. Broadcast CLUSTER_STATUS_UPDATE
    SIOVMessage* status = createSIOVMsg(CLUSTER_STATUS_UPDATE, "ALL");
    status->setReportedSpeed(actualSpeed); // Physical kinematics observable by neighbors
    status->setHeadingDeg(headingDeg);
    transmitMsg(status, actualSpeed, roadEdge, pos);

    // 2. Role-specific transmissions
    if (myRole == "CH") {
        SIOVMessage* chAnn = createSIOVMsg(CLUSTER_HEAD_ANNOUNCEMENT, "ALL");
        chAnn->setReportedSpeed(actualSpeed);
        chAnn->setHeadingDeg(headingDeg);
        transmitMsg(chAnn, actualSpeed, roadEdge, pos);

        evaluateMemberTrustAndSendFeedback(now);
        evaluatePendingEvents(now);

        if (coordinator) {
            std::ostringstream memSs;
            bool first = true;
            for (const auto& m : myMembers) {
                if (!first) memSs << ";";
                memSs << m;
                first = false;
            }
            coordinator->logClusterSnapshot(now, currentClusterId, mySumoId, static_cast<int>(myMembers.size()),
                                            memSs.str(), commRange, "ACTIVE", leadershipStartTime, now, "CONNECTED");
        }
    }
    else if (myRole == "MEMBER" && !currentChId.empty()) {
        SIOVMessage* rep = createSIOVMsg(MEMBER_REPORT, currentChId);
        rep->setTargetClusterId(currentClusterId.c_str());
        rep->setReportedSpeed(reportedSpeed);
        rep->setHeadingDeg(headingDeg);
        bool isRecAtk = (isMalActive && activeAtkType == "FALSE_TRAFFIC_REC");
        rep->setIsMaliciousTx((isMalActive && (activeAtkType == "FALSE_SPEED" || activeAtkType == "ON_OFF")) || isRecAtk);
        for (const auto& kv : neighbors) {
            if (kv.second.clusterId == currentClusterId && kv.first != currentChId && kv.first != mySumoId) {
                double linkPdr = std::min(1.0, static_cast<double>(kv.second.rxCount) / std::max(1, kv.second.expectedCount));
                double obsTrust = isRecAtk ? 0.05 : std::max(0.65, std::min(1.0, 0.7 + 0.3 * linkPdr));
                rep->setRecTargetId(kv.first.c_str());
                rep->setRecDirectTrust(obsTrust);
                break;
            }
        }
        transmitMsg(rep, actualSpeed, roadEdge, pos);
    }

    // 3. Physical hazards & false-event/recommendation attacks
    handleHazardInteractionsAndAttacks(now, pos, actualSpeed, roadEdge);

    // 4. Log vehicle telemetry
    if (coordinator) {
        double sx, sy;
        omnetToSumoApprox(pos, sx, sy);
        coordinator->logTelemetry(now, mySumoId, myId, pos.x, pos.y, sx, sy, actualSpeed, reportedSpeed,
                                  headingDeg, roadEdge, currentClusterId, myRole, currentChId,
                                  appTxCount, appRxCount, isMalActive, activeAtkType);
    }
}

void SIOVVehicleApp::onWSM(BaseFrame1609_4* frame)
{
    SIOVMessage* msg = dynamic_cast<SIOVMessage*>(frame);
    if (!msg) return;

    double now = simTime().dbl();
    std::string senderId = msg->getSenderSumoId();
    if (senderId.empty() || senderId == mySumoId) return;

    appRxCount++;
    double actualSpeed = mobility->getSpeed();
    Coord myPos = mobility->getPositionAt(simTime());
    std::string myRoad = mobility->getRoadId();

    // Log RX if addressed to me, ALL, ALL_CHS (when I am CH), or my cluster
    std::string rcv = msg->getReceiverSumoId();
    bool relevantRx = (rcv == "ALL" || rcv == mySumoId ||
                       (rcv == "ALL_CHS" && myRole == "CH") ||
                       (!currentClusterId.empty() && rcv == currentClusterId));

    if (coordinator && relevantRx) {
        double delay = std::max(0.0, now - msg->getCreationTime().dbl());
        coordinator->logMessage(now, msg->getCreationTime().dbl(), delay, senderId, mySumoId,
                                msg->getSenderAddress(), myId, categoryName(msg->getMsgCategory()),
                                msg->getClusterId(), msg->getTargetClusterId(),
                                msg->getEventId(), msg->getEventType(), msg->getEventState(),
                                msg->getReportedSpeed(), actualSpeed, msg->getRoadEdge(),
                                msg->getSenderPosX(), msg->getSenderPosY(), msg->isMaliciousTx(), "RX");
    }

    // Update neighbor table on any received message
    auto& nb = neighbors[senderId];
    if (nb.sumoId.empty()) {
        nb.sumoId = senderId;
        nb.firstSeen = now;
    }
    nb.omnetAddr = msg->getSenderAddress();
    nb.pos = Coord(msg->getSenderPosX(), msg->getSenderPosY(), 0.0);
    if (msg->getMsgCategory() == CLUSTER_STATUS_UPDATE || msg->getMsgCategory() == CLUSTER_HEAD_ANNOUNCEMENT) {
        nb.speed = msg->getReportedSpeed();
        nb.headingDeg = msg->getHeadingDeg();
    }
    nb.roadEdge = msg->getRoadEdge();
    nb.clusterId = msg->getClusterId();
    nb.role = msg->getSenderRole();
    nb.chScore = msg->getChScore();
    nb.memberCount = msg->getMemberCount();
    nb.lastSeen = now;
    nb.rxCount += 1;

    int cat = msg->getMsgCategory();

    if (cat == CLUSTER_JOIN_REQUEST && myRole == "CH" && rcv == mySumoId) {
        if (static_cast<int>(myMembers.size()) < maxClusterSize) {
            myMembers.insert(senderId);
            auto& rec = memberTrustTable[senderId];
            rec.vehicleId = senderId;
        }
    }
    else if (cat == CLUSTER_LEAVE_NOTIFICATION && myRole == "CH" && rcv == mySumoId) {
        myMembers.erase(senderId);
        memberTrustTable.erase(senderId);
    }
    else if (cat == MEMBER_REPORT && myRole == "CH" && rcv == mySumoId) {
        if (myMembers.count(senderId)) {
            auto& rec = memberTrustTable[senderId];
            rec.vehicleId = senderId;
            rec.reportsReceived += 1;
            rec.lastReportTime = now;
            rec.lastReportedSpeed = msg->getReportedSpeed();
            rec.lastPos = Coord(msg->getSenderPosX(), msg->getSenderPosY(), 0.0);
            rec.lastPosTime = now;
            rec.hasLastPos = true;

            // Optional intra-cluster recommendation
            std::string recTarget = msg->getRecTargetId();
            if (!recTarget.empty() && msg->getRecDirectTrust() >= 0.0) {
                intraRecommendations[{senderId, recTarget}] = msg->getRecDirectTrust();
            }
        }
    }
    else if (cat == TRUST_FEEDBACK && rcv == mySumoId) {
        // Strict cluster membership authorization: only accept trust feedback from MY CH!
        if (senderId == currentChId && msg->getTrustFeedbackScore() >= 0.0) {
            myOwnTrustEstimate = msg->getTrustFeedbackScore();
        }
    }
    else if (cat == EVENT_REPORT && myRole == "CH" && rcv == mySumoId) {
        // Only evaluate reports from own cluster members
        if (!myMembers.count(senderId)) return;
        std::string evType = msg->getEventType();
        Coord evPos(msg->getEventPosX(), msg->getEventPosY(), 0.0);

        // Check spatial & temporal match with existing pending event of same type (within 120m)
        std::string matchedKey;
        for (const auto& kv : pendingEvents) {
            if (kv.second.eventType == evType && kv.second.pos.distance(evPos) <= 120.0 && now <= kv.second.expiryTime) {
                matchedKey = kv.first;
                break;
            }
        }
        auto tit = memberTrustTable.find(senderId);
        double repTrust = (tit != memberTrustTable.end()) ? tit->second.temporalTrust : 0.75;

        if (matchedKey.empty()) {
            PendingEvent pe;
            pe.eventId = msg->getEventId();
            pe.eventType = evType;
            pe.roadEdge = msg->getRoadEdge();
            pe.pos = evPos;
            pe.severity = msg->getSeverity();
            pe.firstSeen = now;
            pe.expiryTime = std::max(now + 15.0, msg->getExpiryTime().dbl());
            pe.state = "PROVISIONAL";
            pe.initialReporter = senderId;
            pe.uniqueReporters.insert(senderId);
            pe.weightedSupport = repTrust;
            pendingEvents[pe.eventId] = pe;

            if (coordinator) {
                double sx, sy;
                omnetToSumoApprox(pe.pos, sx, sy);
                coordinator->logEvent(now, pe.eventId, pe.eventType, pe.roadEdge,
                                      pe.pos.x, pe.pos.y, sx, sy, pe.severity,
                                      senderId, currentClusterId, "PROVISIONAL",
                                      1, senderId, pe.expiryTime, msg->getEvidenceSummary());
            }
        }
        else {
            PendingEvent& pe = pendingEvents[matchedKey];
            // Avoid counting repeated reports from the same vehicle as independent evidence!
            if (pe.uniqueReporters.find(senderId) == pe.uniqueReporters.end()) {
                pe.uniqueReporters.insert(senderId);
                pe.weightedSupport += repTrust;
            }
        }
    }
    else if (cat == VERIFIED_EVENT_ALERT) {
        std::string evId = msg->getEventId();
        std::string evType = msg->getEventType();
        std::string evEdge = msg->getRoadEdge();

        // If I am a CH receiving from another CH, relay ONCE to my own members
        if (myRole == "CH" && std::string(msg->getClusterId()) != currentClusterId &&
            relayedAlerts.find(evId) == relayedAlerts.end()) {
            relayedAlerts.insert(evId);
            SIOVMessage* relay = createSIOVMsg(VERIFIED_EVENT_ALERT, currentClusterId);
            relay->setTargetClusterId(currentClusterId.c_str());
            relay->setEventId(evId.c_str());
            relay->setEventType(evType.c_str());
            relay->setEventState("VERIFIED");
            relay->setRoadEdge(evEdge.c_str());
            relay->setEventPosX(msg->getEventPosX());
            relay->setEventPosY(msg->getEventPosY());
            relay->setSeverity(msg->getSeverity());
            relay->setExpiryTime(msg->getExpiryTime());
            relay->setEvidenceSummary(msg->getEvidenceSummary());
            relay->setTrustFeedbackScore(-1.0);
            transmitMsg(relay, actualSpeed, myRoad, myPos);
        }

        // Physical rerouting on verified accident if enabled and not already on that edge
        if (coordinator && coordinator->isRerouteEnabled() && evType == "ACCIDENT" &&
            !evEdge.empty() && evEdge != myRoad && myRoad[0] != ':' &&
            reroutedEdges.find(evEdge) == reroutedEdges.end()) {
            reroutedEdges.insert(evEdge);
            traciVehicle->changeRoute(evEdge, 9999);
        }
    }
}
