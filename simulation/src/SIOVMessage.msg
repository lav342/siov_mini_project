import veins.base.utils.Coord;
import veins.modules.messages.BaseFrame1609_4;
import veins.base.utils.SimpleAddress;

namespace veins;

enum SIOVMsgCategory {
    MEMBER_REPORT = 1;
    TRUST_FEEDBACK = 2;
    EVENT_REPORT = 3;
    EVENT_VERIFICATION = 4;
    VERIFIED_EVENT_ALERT = 5;
    CLUSTER_HEAD_ANNOUNCEMENT = 6;
    CLUSTER_JOIN_REQUEST = 7;
    CLUSTER_LEAVE_NOTIFICATION = 8;
    CLUSTER_STATUS_UPDATE = 9;
}

packet SIOVMessage extends BaseFrame1609_4 {
    int msgCategory = 9;
    string senderSumoId = "";
    string receiverSumoId = "ALL";
    LAddress::L2Type senderAddress = -1;
    string clusterId = "";
    string targetClusterId = "";
    string senderRole = "UNCLUSTERED";
    int memberCount = 0;
    double chScore = 0.0;
    double senderPosX = 0.0;
    double senderPosY = 0.0;
    double reportedSpeed = 0.0;
    double headingDeg = 0.0;
    string roadEdge = "";
    string eventId = "";
    string eventType = "";
    string eventState = "";
    double eventPosX = 0.0;
    double eventPosY = 0.0;
    int severity = 0;
    simtime_t creationTime = 0;
    simtime_t expiryTime = 0;
    string evidenceSummary = "";
    double trustFeedbackScore = -1.0;
    string recTargetId = "";
    double recDirectTrust = -1.0;
    bool isMaliciousTx = false;
    int seqNum = 0;
}
