#pragma once

#include <map>
#include <set>
#include <string>
#include <vector>
#include <deque>

#include "veins/modules/application/ieee80211p/DemoBaseApplLayer.h"
#include "SIOVMessage_m.h"
#include "SIOVCoordinator.h"

namespace veins {

struct NeighborInfo {
    std::string sumoId;
    LAddress::L2Type omnetAddr = -1;
    Coord pos;
    double speed = 0.0;
    double headingDeg = 0.0;
    std::string roadEdge;
    std::string clusterId;
    std::string role = "UNCLUSTERED";
    double chScore = 0.0;
    int memberCount = 0;
    double firstSeen = 0.0;
    double lastSeen = 0.0;
    int rxCount = 0;
    int expectedCount = 0;
};

struct MemberTrustRecord {
    std::string vehicleId;
    double directTrust = 0.75;
    double indirectTrust = 0.75;
    double combinedTrust = 0.75;
    double temporalTrust = 0.75;
    double messageConsistency = 1.0;
    double commReliability = 1.0;
    double behaviouralConsistency = 1.0;
    std::deque<double> mcHistory;
    int reportsReceived = 0;
    int reportsExpected = 0;
    double lastReportTime = -1.0;
    Coord lastPos;
    double lastPosTime = -1.0;
    bool hasLastPos = false;
    double lastReportedSpeed = 0.0;
    int rejectedEventsCount = 0;
    double recCredibility = 1.0;
    double recDeviation = 0.0;
    int inconsistentRecCount = 0;
    int totalRecSentCount = 0;
};

struct PendingEvent {
    std::string eventId;
    std::string eventType;
    std::string roadEdge;
    Coord pos;
    int severity = 1;
    double firstSeen = 0.0;
    double expiryTime = 0.0;
    std::string state = "PROVISIONAL";
    std::set<std::string> uniqueReporters;
    double weightedSupport = 0.0;
    std::string initialReporter;
    bool disseminated = false;
};

class SIOVVehicleApp : public DemoBaseApplLayer {
public:
    ~SIOVVehicleApp() override;
    void initialize(int stage) override;
    void finish() override;

protected:
    void onWSM(BaseFrame1609_4* frame) override;
    void handleSelfMsg(cMessage* msg) override;
    void handlePositionUpdate(cObject* obj) override;

private:
    SIOVCoordinator* coordinator = nullptr;
    cMessage* tickEvt = nullptr;

    std::string mySumoId;
    double tickInterval = 1.0;
    double commRange = 300.0;
    double neighborTimeout = 3.5;
    int maxClusterSize = 12;
    double clusterHysteresis = 0.15;
    double minClusterResidence = 5.0;
    double chHysteresis = 0.12;
    double minLeadershipTime = 6.0;
    double chTrustThreshold = 0.50;
    int corroborationThreshold = 2;
    double eventExpiryWindow = 60.0;
    double onOffCycleSeconds = 30.0;
    double onOffDutyRatio = 0.5;

    // Clustering state
    std::string currentClusterId;
    std::string currentChId;
    std::string myRole = "UNCLUSTERED"; // "CH", "MEMBER", "UNCLUSTERED"
    double clusterJoinTime = 0.0;
    double leadershipStartTime = 0.0;
    double spawnTime = 0.0;
    double myOwnTrustEstimate = 0.75;
    double myLastChScore = 0.0;
    std::set<std::string> myMembers;
    std::map<std::string, NeighborInfo> neighbors;
    std::deque<double> speedHistory;
    std::deque<double> headingHistory;

    // Cluster-restricted private trust table (ONLY maintained by CH for its own members!)
    std::map<std::string, MemberTrustRecord> memberTrustTable;
    // Intra-cluster recommendations received from members: pair<recommender, target> -> dt
    std::map<std::pair<std::string, std::string>, double> intraRecommendations;

    // Event verification table (maintained by CH) and seen alerts
    std::map<std::string, PendingEvent> pendingEvents;
    std::set<std::string> relayedAlerts;
    std::set<std::string> reportedPhysicalHazards;
    std::set<std::string> reroutedEdges;

    // SUMO physical hazard state
    bool inPotholeZone = false;
    bool isAccidentVehicle = false;
    double accidentEndTime = -1.0;

    // Counters
    int seqCounter = 0;
    long appTxCount = 0;
    long appRxCount = 0;
    double lastFalseEventTxTime = -999.0;

    // Helpers
    void runTick();
    void pruneNeighbors(double now);
    double computeNeighbourScore() const;
    double computeLinkQuality() const;
    double computeMobilityStability() const;
    double computeMyChScore() const;
    double computeSuitabilityForCandidate(const NeighborInfo& ch) const;

    void updateClusteringAndElection(double now);
    void becomeClusterHead(double now, const std::string& reason, double oldScore);
    void joinCluster(const NeighborInfo& ch, double now);
    void leaveCurrentCluster(double now, const std::string& reason);

    void evaluateMemberTrustAndSendFeedback(double now);
    void evaluatePendingEvents(double now);
    void handleHazardInteractionsAndAttacks(double now, const Coord& pos, double actualSpeed, const std::string& roadEdge);

    SIOVMessage* createSIOVMsg(int category, const std::string& receiverSumoId, LAddress::L2Type l2Dest = LAddress::L2BROADCAST());
    void transmitMsg(SIOVMessage* msg, double actualSpeed, const std::string& roadEdge, const Coord& pos);

    static std::string categoryName(int cat);
    static std::string trustCategory(double score);
    static double angleDiffDeg(double a, double b);
    static void omnetToSumoApprox(const Coord& pos, double& sumoX, double& sumoY);
};

} // namespace veins
