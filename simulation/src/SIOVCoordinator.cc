#include "SIOVCoordinator.h"

#include <sstream>
#include <sys/stat.h>
#include <cmath>
#include <iomanip>

using namespace veins;

Define_Module(veins::SIOVCoordinator);

static void ensureDirRecursive(const std::string& path)
{
    std::string cur;
    std::stringstream ss(path);
    std::string part;
    if (!path.empty() && path[0] == '/') cur = "/";
    while (std::getline(ss, part, '/')) {
        if (part.empty()) continue;
        cur += part + "/";
        mkdir(cur.c_str(), 0755);
    }
}

std::string SIOVCoordinator::csvEscape(const std::string& s)
{
    bool needQuotes = (s.find(',') != std::string::npos || s.find('"') != std::string::npos || s.find('\n') != std::string::npos);
    if (!needQuotes) return s;
    std::string out = "\"";
    for (char c : s) {
        if (c == '"') out += "\"\"";
        else out += c;
    }
    out += "\"";
    return out;
}

void SIOVCoordinator::initialize(int stage)
{
    if (stage != 0) return;

    runId = par("runId").stdstringValue();
    scenarioName = par("scenarioName").stdstringValue();
    outputDir = par("outputDir").stdstringValue();
    randomSeed = par("randomSeed").intValue();
    commRange = par("commRange").doubleValue();
    rerouteOnVerifiedAccident = par("rerouteOnVerifiedAccident").boolValue();

    pothole.active = par("potholeEnabled").boolValue();
    pothole.id = par("potholeId").stdstringValue();
    pothole.type = "POTHOLE";
    pothole.edge = par("potholeEdge").stdstringValue();
    pothole.omnetPos = Coord(par("potholePosX").doubleValue(), par("potholePosY").doubleValue(), 0.0);
    pothole.posResolved = (pothole.omnetPos.x != 0.0 || pothole.omnetPos.y != 0.0);
    pothole.radius = par("potholeRadius").doubleValue();
    pothole.startTime = par("potholeStartTime").doubleValue();
    pothole.endTime = par("potholeEndTime").doubleValue();
    pothole.speedLimit = par("potholeSpeedLimit").doubleValue();
    pothole.severity = par("potholeSeverity").intValue();

    accident.active = par("accidentEnabled").boolValue();
    accident.id = par("accidentId").stdstringValue();
    accident.type = "ACCIDENT";
    accident.edge = par("accidentEdge").stdstringValue();
    accident.involvedVehicleId = par("accidentVehicleId").stdstringValue();
    accident.startTime = par("accidentStartTime").doubleValue();
    accident.endTime = accident.startTime + par("accidentDuration").doubleValue();
    accident.radius = 85.0;
    accident.severity = par("accidentSeverity").intValue();

    chFailureEnabled = par("chFailureEnabled").boolValue();
    chFailureTime = par("chFailureTime").doubleValue();
    chFailureDuration = par("chFailureDuration").doubleValue();

    parseAttacks(par("attackerSpec").stdstringValue());

    ensureDirRecursive(outputDir);

    msgFile.open(outputDir + "/messages.csv");
    msgFile << "run_id,timestamp,send_time,delay,sender_id,receiver_id,sender_omnet_id,receiver_omnet_id,"
               "msg_category,cluster_id,target_cluster_id,event_id,event_type,event_state,"
               "reported_speed,actual_speed,road_edge,pos_x,pos_y,is_malicious_tx,direction\n";

    telemetryFile.open(outputDir + "/mobility_telemetry.csv");
    telemetryFile << "run_id,timestamp,vehicle_id,omnet_id,pos_x,pos_y,sumo_x,sumo_y,"
                     "speed_actual,speed_reported,heading_deg,road_edge,cluster_id,role,cluster_head_id,"
                     "tx_count,rx_count,is_malicious_active,attack_type\n";

    clusterFile.open(outputDir + "/clusters.csv");
    clusterFile << "run_id,timestamp,cluster_id,cluster_head_id,member_count,member_ids,"
                   "comm_range,membership_status,formation_time,last_update_time,comm_state\n";

    electionFile.open(outputDir + "/elections.csv");
    electionFile << "run_id,timestamp,cluster_id,old_ch_id,new_ch_id,reason,candidate_score,"
                    "old_ch_score,neighbour_score,link_quality,mobility_stability,trust_score\n";

    trustFile.open(outputDir + "/trust_decisions.csv");
    trustFile << "run_id,timestamp,cluster_id,ch_id,vehicle_id,direct_trust,indirect_trust,"
                 "combined_trust,temporal_trust,message_consistency,comm_reliability,"
                 "behavioural_consistency,trust_category,rec_credibility,rec_deviation\n";

    eventFile.open(outputDir + "/events.csv");
    eventFile << "run_id,timestamp,event_id,event_type,road_edge,pos_x,pos_y,sumo_x,sumo_y,"
                 "severity,reporter_id,cluster_id,state,corroborating_count,unique_reporters,"
                 "expiry_time,evidence_summary\n";

    attackFile.open(outputDir + "/attacks.csv");
    attackFile << "run_id,timestamp,attacker_id,attack_type,start_time,end_time,original_value,manipulated_value,is_malicious\n";
    attackFile.flush();
    telemetryFile.flush();
    clusterFile.flush();
    electionFile.flush();
    trustFile.flush();
    eventFile.flush();
    msgFile.flush();

    writeLiveStatus("RUNNING", 0.0);
}

void SIOVCoordinator::writeLiveStatus(const std::string& status, double simTime)
{
    std::ofstream stf(outputDir + "/live_status.json", std::ios::trunc);
    if (!stf.is_open()) return;
    stf << "{\n"
        << "  \"run_id\": \"" << runId << "\",\n"
        << "  \"scenario_name\": \"" << scenarioName << "\",\n"
        << "  \"status\": \"" << status << "\",\n"
        << "  \"sim_time\": " << std::fixed << std::setprecision(3) << simTime << "\n"
        << "}\n";
    stf.close();
}

void SIOVCoordinator::finish()
{
    writeLiveStatus("STOPPED", std::max(0.0, lastStatusSimTime));
    if (msgFile.is_open()) msgFile.close();
    if (telemetryFile.is_open()) telemetryFile.close();
    if (clusterFile.is_open()) clusterFile.close();
    if (electionFile.is_open()) electionFile.close();
    if (trustFile.is_open()) trustFile.close();
    if (eventFile.is_open()) eventFile.close();
    if (attackFile.is_open()) attackFile.close();
}

void SIOVCoordinator::parseAttacks(const std::string& spec)
{
    attacks.clear();
    if (spec.empty()) return;
    std::stringstream ss(spec);
    std::string item;
    while (std::getline(ss, item, ';')) {
        if (item.empty()) continue;
        std::stringstream is(item);
        std::string id, type, sStr, eStr;
        if (std::getline(is, id, ':') && std::getline(is, type, ':') &&
            std::getline(is, sStr, ':') && std::getline(is, eStr, ':')) {
            AttackConfig ac;
            ac.attackerId = id;
            ac.attackType = type;
            ac.startTime = std::stod(sStr);
            ac.endTime = std::stod(eStr);
            attacks.push_back(ac);
        }
    }
}

bool SIOVCoordinator::getActiveAttack(const std::string& vehId, double t, std::string& outType, double& outStart, double& outEnd) const
{
    for (const auto& ac : attacks) {
        if (ac.attackerId == vehId && t >= ac.startTime && t <= ac.endTime) {
            outType = ac.attackType;
            outStart = ac.startTime;
            outEnd = ac.endTime;
            return true;
        }
    }
    return false;
}

bool SIOVCoordinator::checkPhysicalPothole(const std::string& roadEdge, const Coord& pos, double t, ActiveHazard& outHazard)
{
    if (!pothole.active) return false;
    if (t < pothole.startTime || t > pothole.endTime) return false;
    if (!pothole.posResolved && roadEdge == pothole.edge) {
        pothole.omnetPos = pos;
        pothole.posResolved = true;
    }
    if (!pothole.posResolved) return false;
    double dist = pos.distance(pothole.omnetPos);
    if (roadEdge == pothole.edge || dist <= pothole.radius) {
        outHazard = pothole;
        return true;
    }
    return false;
}

bool SIOVCoordinator::shouldTriggerAccident(const std::string& vehId, const std::string& roadEdge,
                                            const Coord& pos, double sumoX, double sumoY, double t,
                                            double& outDuration, std::string& outAccId)
{
    if (!accident.active) return false;
    if (accidentAssigned) return false;
    if (t < accident.startTime || t > accident.endTime) return false;

    bool matchVeh = (!accident.involvedVehicleId.empty() && vehId == accident.involvedVehicleId);
    bool matchEdge = (accident.involvedVehicleId.empty() && roadEdge == accident.edge);
    if (matchVeh || matchEdge) {
        accidentAssigned = true;
        accident.involvedVehicleId = vehId;
        accident.omnetPos = pos;
        accident.sumoX = sumoX;
        accident.sumoY = sumoY;
        accident.posResolved = true;
        accident.startTime = t;
        accident.endTime = t + par("accidentDuration").doubleValue();
        outDuration = par("accidentDuration").doubleValue();
        outAccId = accident.id;
        return true;
    }
    return false;
}

bool SIOVCoordinator::checkPhysicalAccident(const std::string& roadEdge, const Coord& pos, double t, ActiveHazard& outHazard)
{
    if (!accident.active || !accidentAssigned || !accident.posResolved) return false;
    if (t < accident.startTime || t > accident.endTime) return false;
    double dist = pos.distance(accident.omnetPos);
    if (dist <= accident.radius || roadEdge == accident.edge) {
        outHazard = accident;
        return true;
    }
    return false;
}

bool SIOVCoordinator::isVehicleFailedCH(const std::string& vehId, const std::string& role, double t)
{
    if (!chFailureEnabled) return false;
    if (t < chFailureTime || t > (chFailureTime + chFailureDuration)) return false;
    if (failedChId.empty() && role == "CH") {
        failedChId = vehId;
    }
    return (vehId == failedChId);
}

void SIOVCoordinator::logMessage(double timestamp, double sendTime, double delay, const std::string& senderId,
                                 const std::string& receiverId, long senderOmnetId, long receiverOmnetId,
                                 const std::string& msgCategory, const std::string& clusterId,
                                 const std::string& targetClusterId, const std::string& eventId,
                                 const std::string& eventType, const std::string& eventState,
                                 double reportedSpeed, double actualSpeed, const std::string& roadEdge,
                                 double posX, double posY, bool isMaliciousTx, const std::string& direction)
{
    if (!msgFile.is_open()) return;
    msgFile << csvEscape(runId) << "," << std::fixed << std::setprecision(3) << timestamp << ","
            << sendTime << "," << delay << ","
            << csvEscape(senderId) << "," << csvEscape(receiverId) << ","
            << senderOmnetId << "," << receiverOmnetId << ","
            << csvEscape(msgCategory) << "," << csvEscape(clusterId) << "," << csvEscape(targetClusterId) << ","
            << csvEscape(eventId) << "," << csvEscape(eventType) << "," << csvEscape(eventState) << ","
            << reportedSpeed << "," << actualSpeed << "," << csvEscape(roadEdge) << ","
            << posX << "," << posY << "," << (isMaliciousTx ? 1 : 0) << "," << csvEscape(direction) << "\n";
    if (msgCategory == "EVENT_REPORT" || msgCategory == "VERIFIED_EVENT_ALERT") {
        msgFile.flush();
    }
}

void SIOVCoordinator::logTelemetry(double timestamp, const std::string& vehicleId, long omnetId,
                                   double posX, double posY, double sumoX, double sumoY,
                                   double actualSpeed, double reportedSpeed, double headingDeg,
                                   const std::string& roadEdge, const std::string& clusterId,
                                   const std::string& role, const std::string& chId,
                                   long txCount, long rxCount, bool isMaliciousActive, const std::string& attackType)
{
    if (!telemetryFile.is_open()) return;
    telemetryFile << csvEscape(runId) << "," << std::fixed << std::setprecision(3) << timestamp << ","
                  << csvEscape(vehicleId) << "," << omnetId << ","
                  << posX << "," << posY << "," << sumoX << "," << sumoY << ","
                  << actualSpeed << "," << reportedSpeed << "," << headingDeg << ","
                  << csvEscape(roadEdge) << "," << csvEscape(clusterId) << "," << csvEscape(role) << ","
                  << csvEscape(chId) << "," << txCount << "," << rxCount << ","
                  << (isMaliciousActive ? 1 : 0) << "," << csvEscape(attackType) << "\n";
    telemetryFile.flush();
    if (msgFile.is_open()) msgFile.flush();
    if (timestamp >= lastStatusSimTime + 0.9) {
        lastStatusSimTime = timestamp;
        writeLiveStatus("RUNNING", timestamp);
    }
}

void SIOVCoordinator::logClusterSnapshot(double timestamp, const std::string& clusterId, const std::string& chId,
                                         int memberCount, const std::string& memberIds, double commRangeVal,
                                         const std::string& status, double formationTime, double lastUpdateTime,
                                         const std::string& commState)
{
    if (!clusterFile.is_open()) return;
    clusterFile << csvEscape(runId) << "," << std::fixed << std::setprecision(3) << timestamp << ","
                << csvEscape(clusterId) << "," << csvEscape(chId) << "," << memberCount << ","
                << csvEscape(memberIds) << "," << commRangeVal << "," << csvEscape(status) << ","
                << formationTime << "," << lastUpdateTime << "," << csvEscape(commState) << "\n";
    clusterFile.flush();
}

void SIOVCoordinator::logElection(double timestamp, const std::string& clusterId, const std::string& oldChId,
                                  const std::string& newChId, const std::string& reason, double candidateScore,
                                  double oldChScore, double neighbourScore, double linkQuality,
                                  double mobilityStability, double trustScore)
{
    if (!electionFile.is_open()) return;
    electionFile << csvEscape(runId) << "," << std::fixed << std::setprecision(3) << timestamp << ","
                 << csvEscape(clusterId) << "," << csvEscape(oldChId) << "," << csvEscape(newChId) << ","
                 << csvEscape(reason) << "," << candidateScore << "," << oldChScore << ","
                 << neighbourScore << "," << linkQuality << "," << mobilityStability << "," << trustScore << "\n";
    electionFile.flush();
}

void SIOVCoordinator::logTrustDecision(double timestamp, const std::string& clusterId, const std::string& chId,
                                       const std::string& vehicleId, double dt, double it, double combined,
                                       double temporal, double mc, double cr, double bc, const std::string& category,
                                       double recCredibility, double recDeviation)
{
    if (!trustFile.is_open()) return;
    trustFile << csvEscape(runId) << "," << std::fixed << std::setprecision(3) << timestamp << ","
              << csvEscape(clusterId) << "," << csvEscape(chId) << "," << csvEscape(vehicleId) << ","
              << dt << "," << it << "," << combined << "," << temporal << ","
              << mc << "," << cr << "," << bc << "," << csvEscape(category) << ","
              << recCredibility << "," << recDeviation << "\n";
    trustFile.flush();
}

void SIOVCoordinator::logEvent(double timestamp, const std::string& eventId, const std::string& eventType,
                               const std::string& roadEdge, double posX, double posY, double sumoX, double sumoY,
                               int severity, const std::string& reporterId, const std::string& clusterId,
                               const std::string& state, int corroboratingCount, const std::string& uniqueReporters,
                               double expiryTime, const std::string& evidenceSummary)
{
    if (!eventFile.is_open()) return;
    eventFile << csvEscape(runId) << "," << std::fixed << std::setprecision(3) << timestamp << ","
              << csvEscape(eventId) << "," << csvEscape(eventType) << "," << csvEscape(roadEdge) << ","
              << posX << "," << posY << "," << sumoX << "," << sumoY << ","
              << severity << "," << csvEscape(reporterId) << "," << csvEscape(clusterId) << ","
              << csvEscape(state) << "," << corroboratingCount << "," << csvEscape(uniqueReporters) << ","
              << expiryTime << "," << csvEscape(evidenceSummary) << "\n";
    eventFile.flush();
}

void SIOVCoordinator::logAttack(double timestamp, const std::string& attackerId, const std::string& attackType,
                                double startTime, double endTime, const std::string& originalVal,
                                const std::string& manipulatedVal)
{
    if (!attackFile.is_open()) return;
    attackFile << csvEscape(runId) << "," << std::fixed << std::setprecision(3) << timestamp << ","
               << csvEscape(attackerId) << "," << csvEscape(attackType) << ","
               << startTime << "," << endTime << ","
               << csvEscape(originalVal) << "," << csvEscape(manipulatedVal) << ",1\n";
    attackFile.flush();
}
