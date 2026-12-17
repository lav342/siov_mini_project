#pragma once

#include <omnetpp.h>
#include <fstream>
#include <map>
#include <set>
#include <string>
#include <vector>

#include "veins/base/utils/Coord.h"

namespace veins {

struct AttackConfig {
    std::string attackerId;
    std::string attackType;
    double startTime;
    double endTime;
};

struct ActiveHazard {
    std::string id;
    std::string type;
    std::string edge;
    Coord omnetPos;
    double sumoX = 0.0;
    double sumoY = 0.0;
    double startTime = 0.0;
    double endTime = 0.0;
    double radius = 60.0;
    double speedLimit = 4.5;
    int severity = 2;
    bool active = false;
    bool posResolved = false;
    std::string involvedVehicleId;
};

class SIOVCoordinator : public omnetpp::cSimpleModule {
public:
    void initialize(int stage) override;
    void finish() override;

    std::string getRunId() const { return runId; }
    std::string getScenarioName() const { return scenarioName; }
    double getCommRange() const { return commRange; }
    bool isRerouteEnabled() const { return rerouteOnVerifiedAccident; }

    // Attack lookup (ground truth configuration)
    bool getActiveAttack(const std::string& vehId, double t, std::string& outType, double& outStart, double& outEnd) const;

    // Physical road hazard queries (simulating vehicle onboard sensors when physically near hazard)
    bool checkPhysicalPothole(const std::string& roadEdge, const Coord& pos, double t, ActiveHazard& outHazard);
    bool checkPhysicalAccident(const std::string& roadEdge, const Coord& pos, double t, ActiveHazard& outHazard);
    bool shouldTriggerAccident(const std::string& vehId, const std::string& roadEdge, const Coord& pos, double sumoX, double sumoY, double t, double& outDuration, std::string& outAccId);
    bool isVehicleFailedCH(const std::string& vehId, const std::string& role, double t);

    // Telemetry & research CSV loggers
    void logMessage(double timestamp, double sendTime, double delay, const std::string& senderId,
                    const std::string& receiverId, long senderOmnetId, long receiverOmnetId,
                    const std::string& msgCategory, const std::string& clusterId,
                    const std::string& targetClusterId, const std::string& eventId,
                    const std::string& eventType, const std::string& eventState,
                    double reportedSpeed, double actualSpeed, const std::string& roadEdge,
                    double posX, double posY, bool isMaliciousTx, const std::string& direction);

    void logTelemetry(double timestamp, const std::string& vehicleId, long omnetId,
                      double posX, double posY, double sumoX, double sumoY,
                      double actualSpeed, double reportedSpeed, double headingDeg,
                      const std::string& roadEdge, const std::string& clusterId,
                      const std::string& role, const std::string& chId,
                      long txCount, long rxCount, bool isMaliciousActive, const std::string& attackType);

    void logClusterSnapshot(double timestamp, const std::string& clusterId, const std::string& chId,
                            int memberCount, const std::string& memberIds, double commRangeVal,
                            const std::string& status, double formationTime, double lastUpdateTime,
                            const std::string& commState);

    void logElection(double timestamp, const std::string& clusterId, const std::string& oldChId,
                     const std::string& newChId, const std::string& reason, double candidateScore,
                     double oldChScore, double neighbourScore, double linkQuality,
                     double mobilityStability, double trustScore);

    void logTrustDecision(double timestamp, const std::string& clusterId, const std::string& chId,
                          const std::string& vehicleId, double dt, double it, double combined,
                          double temporal, double mc, double cr, double bc, const std::string& category,
                          double recCredibility = 1.0, double recDeviation = 0.0);

    void logEvent(double timestamp, const std::string& eventId, const std::string& eventType,
                  const std::string& roadEdge, double posX, double posY, double sumoX, double sumoY,
                  int severity, const std::string& reporterId, const std::string& clusterId,
                  const std::string& state, int corroboratingCount, const std::string& uniqueReporters,
                  double expiryTime, const std::string& evidenceSummary);

    void logAttack(double timestamp, const std::string& attackerId, const std::string& attackType,
                   double startTime, double endTime, const std::string& originalVal,
                   const std::string& manipulatedVal);

private:
    std::string runId;
    std::string scenarioName;
    std::string outputDir;
    int randomSeed = 42;
    double commRange = 300.0;
    bool rerouteOnVerifiedAccident = true;

    ActiveHazard pothole;
    ActiveHazard accident;
    bool accidentAssigned = false;

    bool chFailureEnabled = false;
    double chFailureTime = 95.0;
    double chFailureDuration = 45.0;
    std::string failedChId;

    std::vector<AttackConfig> attacks;

    std::ofstream msgFile;
    std::ofstream telemetryFile;
    std::ofstream clusterFile;
    std::ofstream electionFile;
    std::ofstream trustFile;
    std::ofstream eventFile;
    std::ofstream attackFile;
    double lastStatusSimTime = -1.0;

    void writeLiveStatus(const std::string& status, double simTime);
    void parseAttacks(const std::string& spec);
    static std::string csvEscape(const std::string& s);
};

} // namespace veins
