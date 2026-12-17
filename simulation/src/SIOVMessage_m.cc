//
// Generated file, do not edit! Created by opp_msgtool 6.3 from SIOVMessage.msg.
//

// Disable warnings about unused variables, empty switch stmts, etc:
#ifdef _MSC_VER
#  pragma warning(disable:4101)
#  pragma warning(disable:4065)
#endif

#if defined(__clang__)
#  pragma clang diagnostic ignored "-Wshadow"
#  pragma clang diagnostic ignored "-Wconversion"
#  pragma clang diagnostic ignored "-Wunused-parameter"
#  pragma clang diagnostic ignored "-Wc++98-compat"
#  pragma clang diagnostic ignored "-Wunreachable-code-break"
#  pragma clang diagnostic ignored "-Wold-style-cast"
#elif defined(__GNUC__)
#  pragma GCC diagnostic ignored "-Wshadow"
#  pragma GCC diagnostic ignored "-Wconversion"
#  pragma GCC diagnostic ignored "-Wunused-parameter"
#  pragma GCC diagnostic ignored "-Wold-style-cast"
#  pragma GCC diagnostic ignored "-Wsuggest-attribute=noreturn"
#  pragma GCC diagnostic ignored "-Wfloat-conversion"
#endif

#include <iostream>
#include <sstream>
#include <memory>
#include <type_traits>
#include "SIOVMessage_m.h"

namespace omnetpp {

// Template pack/unpack rules. They are declared *after* a1l type-specific pack functions for multiple reasons.
// They are in the omnetpp namespace, to allow them to be found by argument-dependent lookup via the cCommBuffer argument

// Packing/unpacking an std::vector
template<typename T, typename A>
void doParsimPacking(omnetpp::cCommBuffer *buffer, const std::vector<T,A>& v)
{
    int n = v.size();
    doParsimPacking(buffer, n);
    for (int i = 0; i < n; i++)
        doParsimPacking(buffer, v[i]);
}

template<typename T, typename A>
void doParsimUnpacking(omnetpp::cCommBuffer *buffer, std::vector<T,A>& v)
{
    int n;
    doParsimUnpacking(buffer, n);
    v.resize(n);
    for (int i = 0; i < n; i++)
        doParsimUnpacking(buffer, v[i]);
}

// Packing/unpacking an std::list
template<typename T, typename A>
void doParsimPacking(omnetpp::cCommBuffer *buffer, const std::list<T,A>& l)
{
    doParsimPacking(buffer, (int)l.size());
    for (typename std::list<T,A>::const_iterator it = l.begin(); it != l.end(); ++it)
        doParsimPacking(buffer, (T&)*it);
}

template<typename T, typename A>
void doParsimUnpacking(omnetpp::cCommBuffer *buffer, std::list<T,A>& l)
{
    int n;
    doParsimUnpacking(buffer, n);
    for (int i = 0; i < n; i++) {
        l.push_back(T());
        doParsimUnpacking(buffer, l.back());
    }
}

// Packing/unpacking an std::set
template<typename T, typename Tr, typename A>
void doParsimPacking(omnetpp::cCommBuffer *buffer, const std::set<T,Tr,A>& s)
{
    doParsimPacking(buffer, (int)s.size());
    for (typename std::set<T,Tr,A>::const_iterator it = s.begin(); it != s.end(); ++it)
        doParsimPacking(buffer, *it);
}

template<typename T, typename Tr, typename A>
void doParsimUnpacking(omnetpp::cCommBuffer *buffer, std::set<T,Tr,A>& s)
{
    int n;
    doParsimUnpacking(buffer, n);
    for (int i = 0; i < n; i++) {
        T x;
        doParsimUnpacking(buffer, x);
        s.insert(x);
    }
}

// Packing/unpacking an std::map
template<typename K, typename V, typename Tr, typename A>
void doParsimPacking(omnetpp::cCommBuffer *buffer, const std::map<K,V,Tr,A>& m)
{
    doParsimPacking(buffer, (int)m.size());
    for (typename std::map<K,V,Tr,A>::const_iterator it = m.begin(); it != m.end(); ++it) {
        doParsimPacking(buffer, it->first);
        doParsimPacking(buffer, it->second);
    }
}

template<typename K, typename V, typename Tr, typename A>
void doParsimUnpacking(omnetpp::cCommBuffer *buffer, std::map<K,V,Tr,A>& m)
{
    int n;
    doParsimUnpacking(buffer, n);
    for (int i = 0; i < n; i++) {
        K k; V v;
        doParsimUnpacking(buffer, k);
        doParsimUnpacking(buffer, v);
        m[k] = v;
    }
}

// Default pack/unpack function for arrays
template<typename T>
void doParsimArrayPacking(omnetpp::cCommBuffer *b, const T *t, int n)
{
    for (int i = 0; i < n; i++)
        doParsimPacking(b, t[i]);
}

template<typename T>
void doParsimArrayUnpacking(omnetpp::cCommBuffer *b, T *t, int n)
{
    for (int i = 0; i < n; i++)
        doParsimUnpacking(b, t[i]);
}

// Default rule to prevent compiler from choosing base class' doParsimPacking() function
template<typename T>
void doParsimPacking(omnetpp::cCommBuffer *, const T& t)
{
    throw omnetpp::cRuntimeError("Parsim error: No doParsimPacking() function for type %s", omnetpp::opp_typename(typeid(t)));
}

template<typename T>
void doParsimUnpacking(omnetpp::cCommBuffer *, T& t)
{
    throw omnetpp::cRuntimeError("Parsim error: No doParsimUnpacking() function for type %s", omnetpp::opp_typename(typeid(t)));
}

}  // namespace omnetpp

namespace veins {

Register_Enum(veins::SIOVMsgCategory, (veins::SIOVMsgCategory::MEMBER_REPORT, veins::SIOVMsgCategory::TRUST_FEEDBACK, veins::SIOVMsgCategory::EVENT_REPORT, veins::SIOVMsgCategory::EVENT_VERIFICATION, veins::SIOVMsgCategory::VERIFIED_EVENT_ALERT, veins::SIOVMsgCategory::CLUSTER_HEAD_ANNOUNCEMENT, veins::SIOVMsgCategory::CLUSTER_JOIN_REQUEST, veins::SIOVMsgCategory::CLUSTER_LEAVE_NOTIFICATION, veins::SIOVMsgCategory::CLUSTER_STATUS_UPDATE));

Register_Class(SIOVMessage)

SIOVMessage::SIOVMessage(const char *name, short kind) : ::veins::BaseFrame1609_4(name, kind)
{
}

SIOVMessage::SIOVMessage(const SIOVMessage& other) : ::veins::BaseFrame1609_4(other)
{
    copy(other);
}

SIOVMessage::~SIOVMessage()
{
}

SIOVMessage& SIOVMessage::operator=(const SIOVMessage& other)
{
    if (this == &other) return *this;
    ::veins::BaseFrame1609_4::operator=(other);
    copy(other);
    return *this;
}

void SIOVMessage::copy(const SIOVMessage& other)
{
    this->msgCategory = other.msgCategory;
    this->senderSumoId = other.senderSumoId;
    this->receiverSumoId = other.receiverSumoId;
    this->senderAddress = other.senderAddress;
    this->clusterId = other.clusterId;
    this->targetClusterId = other.targetClusterId;
    this->senderRole = other.senderRole;
    this->memberCount = other.memberCount;
    this->chScore = other.chScore;
    this->senderPosX = other.senderPosX;
    this->senderPosY = other.senderPosY;
    this->reportedSpeed = other.reportedSpeed;
    this->headingDeg = other.headingDeg;
    this->roadEdge = other.roadEdge;
    this->eventId = other.eventId;
    this->eventType = other.eventType;
    this->eventState = other.eventState;
    this->eventPosX = other.eventPosX;
    this->eventPosY = other.eventPosY;
    this->severity = other.severity;
    this->creationTime = other.creationTime;
    this->expiryTime = other.expiryTime;
    this->evidenceSummary = other.evidenceSummary;
    this->trustFeedbackScore = other.trustFeedbackScore;
    this->recTargetId = other.recTargetId;
    this->recDirectTrust = other.recDirectTrust;
    this->isMaliciousTx_ = other.isMaliciousTx_;
    this->seqNum = other.seqNum;
}

void SIOVMessage::parsimPack(omnetpp::cCommBuffer *b) const
{
    ::veins::BaseFrame1609_4::parsimPack(b);
    doParsimPacking(b,this->msgCategory);
    doParsimPacking(b,this->senderSumoId);
    doParsimPacking(b,this->receiverSumoId);
    doParsimPacking(b,this->senderAddress);
    doParsimPacking(b,this->clusterId);
    doParsimPacking(b,this->targetClusterId);
    doParsimPacking(b,this->senderRole);
    doParsimPacking(b,this->memberCount);
    doParsimPacking(b,this->chScore);
    doParsimPacking(b,this->senderPosX);
    doParsimPacking(b,this->senderPosY);
    doParsimPacking(b,this->reportedSpeed);
    doParsimPacking(b,this->headingDeg);
    doParsimPacking(b,this->roadEdge);
    doParsimPacking(b,this->eventId);
    doParsimPacking(b,this->eventType);
    doParsimPacking(b,this->eventState);
    doParsimPacking(b,this->eventPosX);
    doParsimPacking(b,this->eventPosY);
    doParsimPacking(b,this->severity);
    doParsimPacking(b,this->creationTime);
    doParsimPacking(b,this->expiryTime);
    doParsimPacking(b,this->evidenceSummary);
    doParsimPacking(b,this->trustFeedbackScore);
    doParsimPacking(b,this->recTargetId);
    doParsimPacking(b,this->recDirectTrust);
    doParsimPacking(b,this->isMaliciousTx_);
    doParsimPacking(b,this->seqNum);
}

void SIOVMessage::parsimUnpack(omnetpp::cCommBuffer *b)
{
    ::veins::BaseFrame1609_4::parsimUnpack(b);
    doParsimUnpacking(b,this->msgCategory);
    doParsimUnpacking(b,this->senderSumoId);
    doParsimUnpacking(b,this->receiverSumoId);
    doParsimUnpacking(b,this->senderAddress);
    doParsimUnpacking(b,this->clusterId);
    doParsimUnpacking(b,this->targetClusterId);
    doParsimUnpacking(b,this->senderRole);
    doParsimUnpacking(b,this->memberCount);
    doParsimUnpacking(b,this->chScore);
    doParsimUnpacking(b,this->senderPosX);
    doParsimUnpacking(b,this->senderPosY);
    doParsimUnpacking(b,this->reportedSpeed);
    doParsimUnpacking(b,this->headingDeg);
    doParsimUnpacking(b,this->roadEdge);
    doParsimUnpacking(b,this->eventId);
    doParsimUnpacking(b,this->eventType);
    doParsimUnpacking(b,this->eventState);
    doParsimUnpacking(b,this->eventPosX);
    doParsimUnpacking(b,this->eventPosY);
    doParsimUnpacking(b,this->severity);
    doParsimUnpacking(b,this->creationTime);
    doParsimUnpacking(b,this->expiryTime);
    doParsimUnpacking(b,this->evidenceSummary);
    doParsimUnpacking(b,this->trustFeedbackScore);
    doParsimUnpacking(b,this->recTargetId);
    doParsimUnpacking(b,this->recDirectTrust);
    doParsimUnpacking(b,this->isMaliciousTx_);
    doParsimUnpacking(b,this->seqNum);
}

int SIOVMessage::getMsgCategory() const
{
    return this->msgCategory;
}

void SIOVMessage::setMsgCategory(int msgCategory)
{
    this->msgCategory = msgCategory;
}

const char * SIOVMessage::getSenderSumoId() const
{
    return this->senderSumoId.c_str();
}

void SIOVMessage::setSenderSumoId(const char * senderSumoId)
{
    this->senderSumoId = senderSumoId;
}

const char * SIOVMessage::getReceiverSumoId() const
{
    return this->receiverSumoId.c_str();
}

void SIOVMessage::setReceiverSumoId(const char * receiverSumoId)
{
    this->receiverSumoId = receiverSumoId;
}

const LAddress::L2Type& SIOVMessage::getSenderAddress() const
{
    return this->senderAddress;
}

void SIOVMessage::setSenderAddress(const LAddress::L2Type& senderAddress)
{
    this->senderAddress = senderAddress;
}

const char * SIOVMessage::getClusterId() const
{
    return this->clusterId.c_str();
}

void SIOVMessage::setClusterId(const char * clusterId)
{
    this->clusterId = clusterId;
}

const char * SIOVMessage::getTargetClusterId() const
{
    return this->targetClusterId.c_str();
}

void SIOVMessage::setTargetClusterId(const char * targetClusterId)
{
    this->targetClusterId = targetClusterId;
}

const char * SIOVMessage::getSenderRole() const
{
    return this->senderRole.c_str();
}

void SIOVMessage::setSenderRole(const char * senderRole)
{
    this->senderRole = senderRole;
}

int SIOVMessage::getMemberCount() const
{
    return this->memberCount;
}

void SIOVMessage::setMemberCount(int memberCount)
{
    this->memberCount = memberCount;
}

double SIOVMessage::getChScore() const
{
    return this->chScore;
}

void SIOVMessage::setChScore(double chScore)
{
    this->chScore = chScore;
}

double SIOVMessage::getSenderPosX() const
{
    return this->senderPosX;
}

void SIOVMessage::setSenderPosX(double senderPosX)
{
    this->senderPosX = senderPosX;
}

double SIOVMessage::getSenderPosY() const
{
    return this->senderPosY;
}

void SIOVMessage::setSenderPosY(double senderPosY)
{
    this->senderPosY = senderPosY;
}

double SIOVMessage::getReportedSpeed() const
{
    return this->reportedSpeed;
}

void SIOVMessage::setReportedSpeed(double reportedSpeed)
{
    this->reportedSpeed = reportedSpeed;
}

double SIOVMessage::getHeadingDeg() const
{
    return this->headingDeg;
}

void SIOVMessage::setHeadingDeg(double headingDeg)
{
    this->headingDeg = headingDeg;
}

const char * SIOVMessage::getRoadEdge() const
{
    return this->roadEdge.c_str();
}

void SIOVMessage::setRoadEdge(const char * roadEdge)
{
    this->roadEdge = roadEdge;
}

const char * SIOVMessage::getEventId() const
{
    return this->eventId.c_str();
}

void SIOVMessage::setEventId(const char * eventId)
{
    this->eventId = eventId;
}

const char * SIOVMessage::getEventType() const
{
    return this->eventType.c_str();
}

void SIOVMessage::setEventType(const char * eventType)
{
    this->eventType = eventType;
}

const char * SIOVMessage::getEventState() const
{
    return this->eventState.c_str();
}

void SIOVMessage::setEventState(const char * eventState)
{
    this->eventState = eventState;
}

double SIOVMessage::getEventPosX() const
{
    return this->eventPosX;
}

void SIOVMessage::setEventPosX(double eventPosX)
{
    this->eventPosX = eventPosX;
}

double SIOVMessage::getEventPosY() const
{
    return this->eventPosY;
}

void SIOVMessage::setEventPosY(double eventPosY)
{
    this->eventPosY = eventPosY;
}

int SIOVMessage::getSeverity() const
{
    return this->severity;
}

void SIOVMessage::setSeverity(int severity)
{
    this->severity = severity;
}

::omnetpp::simtime_t SIOVMessage::getCreationTime() const
{
    return this->creationTime;
}

void SIOVMessage::setCreationTime(::omnetpp::simtime_t creationTime)
{
    this->creationTime = creationTime;
}

::omnetpp::simtime_t SIOVMessage::getExpiryTime() const
{
    return this->expiryTime;
}

void SIOVMessage::setExpiryTime(::omnetpp::simtime_t expiryTime)
{
    this->expiryTime = expiryTime;
}

const char * SIOVMessage::getEvidenceSummary() const
{
    return this->evidenceSummary.c_str();
}

void SIOVMessage::setEvidenceSummary(const char * evidenceSummary)
{
    this->evidenceSummary = evidenceSummary;
}

double SIOVMessage::getTrustFeedbackScore() const
{
    return this->trustFeedbackScore;
}

void SIOVMessage::setTrustFeedbackScore(double trustFeedbackScore)
{
    this->trustFeedbackScore = trustFeedbackScore;
}

const char * SIOVMessage::getRecTargetId() const
{
    return this->recTargetId.c_str();
}

void SIOVMessage::setRecTargetId(const char * recTargetId)
{
    this->recTargetId = recTargetId;
}

double SIOVMessage::getRecDirectTrust() const
{
    return this->recDirectTrust;
}

void SIOVMessage::setRecDirectTrust(double recDirectTrust)
{
    this->recDirectTrust = recDirectTrust;
}

bool SIOVMessage::isMaliciousTx() const
{
    return this->isMaliciousTx_;
}

void SIOVMessage::setIsMaliciousTx(bool isMaliciousTx)
{
    this->isMaliciousTx_ = isMaliciousTx;
}

int SIOVMessage::getSeqNum() const
{
    return this->seqNum;
}

void SIOVMessage::setSeqNum(int seqNum)
{
    this->seqNum = seqNum;
}

class SIOVMessageDescriptor : public omnetpp::cClassDescriptor
{
  private:
    mutable const char **propertyNames;
    enum FieldConstants {
        FIELD_msgCategory,
        FIELD_senderSumoId,
        FIELD_receiverSumoId,
        FIELD_senderAddress,
        FIELD_clusterId,
        FIELD_targetClusterId,
        FIELD_senderRole,
        FIELD_memberCount,
        FIELD_chScore,
        FIELD_senderPosX,
        FIELD_senderPosY,
        FIELD_reportedSpeed,
        FIELD_headingDeg,
        FIELD_roadEdge,
        FIELD_eventId,
        FIELD_eventType,
        FIELD_eventState,
        FIELD_eventPosX,
        FIELD_eventPosY,
        FIELD_severity,
        FIELD_creationTime,
        FIELD_expiryTime,
        FIELD_evidenceSummary,
        FIELD_trustFeedbackScore,
        FIELD_recTargetId,
        FIELD_recDirectTrust,
        FIELD_isMaliciousTx,
        FIELD_seqNum,
    };
  public:
    SIOVMessageDescriptor();
    virtual ~SIOVMessageDescriptor();

    virtual bool doesSupport(omnetpp::cObject *obj) const override;
    virtual const char **getPropertyNames() const override;
    virtual const char *getProperty(const char *propertyName) const override;
    virtual int getFieldCount() const override;
    virtual const char *getFieldName(int field) const override;
    virtual int findField(const char *fieldName) const override;
    virtual unsigned int getFieldTypeFlags(int field) const override;
    virtual const char *getFieldTypeString(int field) const override;
    virtual const char **getFieldPropertyNames(int field) const override;
    virtual const char *getFieldProperty(int field, const char *propertyName) const override;
    virtual int getFieldArraySize(omnetpp::any_ptr object, int field) const override;
    virtual void setFieldArraySize(omnetpp::any_ptr object, int field, int size) const override;

    virtual const char *getFieldDynamicTypeString(omnetpp::any_ptr object, int field, int i) const override;
    virtual std::string getFieldValueAsString(omnetpp::any_ptr object, int field, int i) const override;
    virtual void setFieldValueAsString(omnetpp::any_ptr object, int field, int i, const char *value) const override;
    virtual omnetpp::cValue getFieldValue(omnetpp::any_ptr object, int field, int i) const override;
    virtual void setFieldValue(omnetpp::any_ptr object, int field, int i, const omnetpp::cValue& value) const override;

    virtual const char *getFieldStructName(int field) const override;
    virtual omnetpp::any_ptr getFieldStructValuePointer(omnetpp::any_ptr object, int field, int i) const override;
    virtual void setFieldStructValuePointer(omnetpp::any_ptr object, int field, int i, omnetpp::any_ptr ptr) const override;
};

Register_ClassDescriptor(SIOVMessageDescriptor)

SIOVMessageDescriptor::SIOVMessageDescriptor() : omnetpp::cClassDescriptor(omnetpp::opp_typename(typeid(veins::SIOVMessage)), "veins::BaseFrame1609_4")
{
    propertyNames = nullptr;
}

SIOVMessageDescriptor::~SIOVMessageDescriptor()
{
    delete[] propertyNames;
}

bool SIOVMessageDescriptor::doesSupport(omnetpp::cObject *obj) const
{
    return dynamic_cast<SIOVMessage *>(obj)!=nullptr;
}

const char **SIOVMessageDescriptor::getPropertyNames() const
{
    if (!propertyNames) {
        static const char *names[] = {  nullptr };
        omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
        const char **baseNames = base ? base->getPropertyNames() : nullptr;
        propertyNames = mergeLists(baseNames, names);
    }
    return propertyNames;
}

const char *SIOVMessageDescriptor::getProperty(const char *propertyName) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    return base ? base->getProperty(propertyName) : nullptr;
}

int SIOVMessageDescriptor::getFieldCount() const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    return base ? 28+base->getFieldCount() : 28;
}

unsigned int SIOVMessageDescriptor::getFieldTypeFlags(int field) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount())
            return base->getFieldTypeFlags(field);
        field -= base->getFieldCount();
    }
    static unsigned int fieldTypeFlags[] = {
        FD_ISEDITABLE,    // FIELD_msgCategory
        FD_ISEDITABLE,    // FIELD_senderSumoId
        FD_ISEDITABLE,    // FIELD_receiverSumoId
        0,    // FIELD_senderAddress
        FD_ISEDITABLE,    // FIELD_clusterId
        FD_ISEDITABLE,    // FIELD_targetClusterId
        FD_ISEDITABLE,    // FIELD_senderRole
        FD_ISEDITABLE,    // FIELD_memberCount
        FD_ISEDITABLE,    // FIELD_chScore
        FD_ISEDITABLE,    // FIELD_senderPosX
        FD_ISEDITABLE,    // FIELD_senderPosY
        FD_ISEDITABLE,    // FIELD_reportedSpeed
        FD_ISEDITABLE,    // FIELD_headingDeg
        FD_ISEDITABLE,    // FIELD_roadEdge
        FD_ISEDITABLE,    // FIELD_eventId
        FD_ISEDITABLE,    // FIELD_eventType
        FD_ISEDITABLE,    // FIELD_eventState
        FD_ISEDITABLE,    // FIELD_eventPosX
        FD_ISEDITABLE,    // FIELD_eventPosY
        FD_ISEDITABLE,    // FIELD_severity
        FD_ISEDITABLE,    // FIELD_creationTime
        FD_ISEDITABLE,    // FIELD_expiryTime
        FD_ISEDITABLE,    // FIELD_evidenceSummary
        FD_ISEDITABLE,    // FIELD_trustFeedbackScore
        FD_ISEDITABLE,    // FIELD_recTargetId
        FD_ISEDITABLE,    // FIELD_recDirectTrust
        FD_ISEDITABLE,    // FIELD_isMaliciousTx
        FD_ISEDITABLE,    // FIELD_seqNum
    };
    return (field >= 0 && field < 28) ? fieldTypeFlags[field] : 0;
}

const char *SIOVMessageDescriptor::getFieldName(int field) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount())
            return base->getFieldName(field);
        field -= base->getFieldCount();
    }
    static const char *fieldNames[] = {
        "msgCategory",
        "senderSumoId",
        "receiverSumoId",
        "senderAddress",
        "clusterId",
        "targetClusterId",
        "senderRole",
        "memberCount",
        "chScore",
        "senderPosX",
        "senderPosY",
        "reportedSpeed",
        "headingDeg",
        "roadEdge",
        "eventId",
        "eventType",
        "eventState",
        "eventPosX",
        "eventPosY",
        "severity",
        "creationTime",
        "expiryTime",
        "evidenceSummary",
        "trustFeedbackScore",
        "recTargetId",
        "recDirectTrust",
        "isMaliciousTx",
        "seqNum",
    };
    return (field >= 0 && field < 28) ? fieldNames[field] : nullptr;
}

int SIOVMessageDescriptor::findField(const char *fieldName) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    int baseIndex = base ? base->getFieldCount() : 0;
    if (strcmp(fieldName, "msgCategory") == 0) return baseIndex + 0;
    if (strcmp(fieldName, "senderSumoId") == 0) return baseIndex + 1;
    if (strcmp(fieldName, "receiverSumoId") == 0) return baseIndex + 2;
    if (strcmp(fieldName, "senderAddress") == 0) return baseIndex + 3;
    if (strcmp(fieldName, "clusterId") == 0) return baseIndex + 4;
    if (strcmp(fieldName, "targetClusterId") == 0) return baseIndex + 5;
    if (strcmp(fieldName, "senderRole") == 0) return baseIndex + 6;
    if (strcmp(fieldName, "memberCount") == 0) return baseIndex + 7;
    if (strcmp(fieldName, "chScore") == 0) return baseIndex + 8;
    if (strcmp(fieldName, "senderPosX") == 0) return baseIndex + 9;
    if (strcmp(fieldName, "senderPosY") == 0) return baseIndex + 10;
    if (strcmp(fieldName, "reportedSpeed") == 0) return baseIndex + 11;
    if (strcmp(fieldName, "headingDeg") == 0) return baseIndex + 12;
    if (strcmp(fieldName, "roadEdge") == 0) return baseIndex + 13;
    if (strcmp(fieldName, "eventId") == 0) return baseIndex + 14;
    if (strcmp(fieldName, "eventType") == 0) return baseIndex + 15;
    if (strcmp(fieldName, "eventState") == 0) return baseIndex + 16;
    if (strcmp(fieldName, "eventPosX") == 0) return baseIndex + 17;
    if (strcmp(fieldName, "eventPosY") == 0) return baseIndex + 18;
    if (strcmp(fieldName, "severity") == 0) return baseIndex + 19;
    if (strcmp(fieldName, "creationTime") == 0) return baseIndex + 20;
    if (strcmp(fieldName, "expiryTime") == 0) return baseIndex + 21;
    if (strcmp(fieldName, "evidenceSummary") == 0) return baseIndex + 22;
    if (strcmp(fieldName, "trustFeedbackScore") == 0) return baseIndex + 23;
    if (strcmp(fieldName, "recTargetId") == 0) return baseIndex + 24;
    if (strcmp(fieldName, "recDirectTrust") == 0) return baseIndex + 25;
    if (strcmp(fieldName, "isMaliciousTx") == 0) return baseIndex + 26;
    if (strcmp(fieldName, "seqNum") == 0) return baseIndex + 27;
    return base ? base->findField(fieldName) : -1;
}

const char *SIOVMessageDescriptor::getFieldTypeString(int field) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount())
            return base->getFieldTypeString(field);
        field -= base->getFieldCount();
    }
    static const char *fieldTypeStrings[] = {
        "int",    // FIELD_msgCategory
        "string",    // FIELD_senderSumoId
        "string",    // FIELD_receiverSumoId
        "veins::LAddress::L2Type",    // FIELD_senderAddress
        "string",    // FIELD_clusterId
        "string",    // FIELD_targetClusterId
        "string",    // FIELD_senderRole
        "int",    // FIELD_memberCount
        "double",    // FIELD_chScore
        "double",    // FIELD_senderPosX
        "double",    // FIELD_senderPosY
        "double",    // FIELD_reportedSpeed
        "double",    // FIELD_headingDeg
        "string",    // FIELD_roadEdge
        "string",    // FIELD_eventId
        "string",    // FIELD_eventType
        "string",    // FIELD_eventState
        "double",    // FIELD_eventPosX
        "double",    // FIELD_eventPosY
        "int",    // FIELD_severity
        "omnetpp::simtime_t",    // FIELD_creationTime
        "omnetpp::simtime_t",    // FIELD_expiryTime
        "string",    // FIELD_evidenceSummary
        "double",    // FIELD_trustFeedbackScore
        "string",    // FIELD_recTargetId
        "double",    // FIELD_recDirectTrust
        "bool",    // FIELD_isMaliciousTx
        "int",    // FIELD_seqNum
    };
    return (field >= 0 && field < 28) ? fieldTypeStrings[field] : nullptr;
}

const char **SIOVMessageDescriptor::getFieldPropertyNames(int field) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount())
            return base->getFieldPropertyNames(field);
        field -= base->getFieldCount();
    }
    switch (field) {
        default: return nullptr;
    }
}

const char *SIOVMessageDescriptor::getFieldProperty(int field, const char *propertyName) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount())
            return base->getFieldProperty(field, propertyName);
        field -= base->getFieldCount();
    }
    switch (field) {
        default: return nullptr;
    }
}

int SIOVMessageDescriptor::getFieldArraySize(omnetpp::any_ptr object, int field) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount())
            return base->getFieldArraySize(object, field);
        field -= base->getFieldCount();
    }
    SIOVMessage *pp = omnetpp::fromAnyPtr<SIOVMessage>(object); (void)pp;
    switch (field) {
        default: return 0;
    }
}

void SIOVMessageDescriptor::setFieldArraySize(omnetpp::any_ptr object, int field, int size) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount()){
            base->setFieldArraySize(object, field, size);
            return;
        }
        field -= base->getFieldCount();
    }
    SIOVMessage *pp = omnetpp::fromAnyPtr<SIOVMessage>(object); (void)pp;
    switch (field) {
        default: throw omnetpp::cRuntimeError("Cannot set array size of field %d of class 'SIOVMessage'", field);
    }
}

const char *SIOVMessageDescriptor::getFieldDynamicTypeString(omnetpp::any_ptr object, int field, int i) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount())
            return base->getFieldDynamicTypeString(object,field,i);
        field -= base->getFieldCount();
    }
    SIOVMessage *pp = omnetpp::fromAnyPtr<SIOVMessage>(object); (void)pp;
    switch (field) {
        default: return nullptr;
    }
}

std::string SIOVMessageDescriptor::getFieldValueAsString(omnetpp::any_ptr object, int field, int i) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount())
            return base->getFieldValueAsString(object,field,i);
        field -= base->getFieldCount();
    }
    SIOVMessage *pp = omnetpp::fromAnyPtr<SIOVMessage>(object); (void)pp;
    switch (field) {
        case FIELD_msgCategory: return long2string(pp->getMsgCategory());
        case FIELD_senderSumoId: return oppstring2string(pp->getSenderSumoId());
        case FIELD_receiverSumoId: return oppstring2string(pp->getReceiverSumoId());
        case FIELD_senderAddress: return "";
        case FIELD_clusterId: return oppstring2string(pp->getClusterId());
        case FIELD_targetClusterId: return oppstring2string(pp->getTargetClusterId());
        case FIELD_senderRole: return oppstring2string(pp->getSenderRole());
        case FIELD_memberCount: return long2string(pp->getMemberCount());
        case FIELD_chScore: return double2string(pp->getChScore());
        case FIELD_senderPosX: return double2string(pp->getSenderPosX());
        case FIELD_senderPosY: return double2string(pp->getSenderPosY());
        case FIELD_reportedSpeed: return double2string(pp->getReportedSpeed());
        case FIELD_headingDeg: return double2string(pp->getHeadingDeg());
        case FIELD_roadEdge: return oppstring2string(pp->getRoadEdge());
        case FIELD_eventId: return oppstring2string(pp->getEventId());
        case FIELD_eventType: return oppstring2string(pp->getEventType());
        case FIELD_eventState: return oppstring2string(pp->getEventState());
        case FIELD_eventPosX: return double2string(pp->getEventPosX());
        case FIELD_eventPosY: return double2string(pp->getEventPosY());
        case FIELD_severity: return long2string(pp->getSeverity());
        case FIELD_creationTime: return simtime2string(pp->getCreationTime());
        case FIELD_expiryTime: return simtime2string(pp->getExpiryTime());
        case FIELD_evidenceSummary: return oppstring2string(pp->getEvidenceSummary());
        case FIELD_trustFeedbackScore: return double2string(pp->getTrustFeedbackScore());
        case FIELD_recTargetId: return oppstring2string(pp->getRecTargetId());
        case FIELD_recDirectTrust: return double2string(pp->getRecDirectTrust());
        case FIELD_isMaliciousTx: return bool2string(pp->isMaliciousTx());
        case FIELD_seqNum: return long2string(pp->getSeqNum());
        default: return "";
    }
}

void SIOVMessageDescriptor::setFieldValueAsString(omnetpp::any_ptr object, int field, int i, const char *value) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount()){
            base->setFieldValueAsString(object, field, i, value);
            return;
        }
        field -= base->getFieldCount();
    }
    SIOVMessage *pp = omnetpp::fromAnyPtr<SIOVMessage>(object); (void)pp;
    switch (field) {
        case FIELD_msgCategory: pp->setMsgCategory(string2long(value)); break;
        case FIELD_senderSumoId: pp->setSenderSumoId((value)); break;
        case FIELD_receiverSumoId: pp->setReceiverSumoId((value)); break;
        case FIELD_clusterId: pp->setClusterId((value)); break;
        case FIELD_targetClusterId: pp->setTargetClusterId((value)); break;
        case FIELD_senderRole: pp->setSenderRole((value)); break;
        case FIELD_memberCount: pp->setMemberCount(string2long(value)); break;
        case FIELD_chScore: pp->setChScore(string2double(value)); break;
        case FIELD_senderPosX: pp->setSenderPosX(string2double(value)); break;
        case FIELD_senderPosY: pp->setSenderPosY(string2double(value)); break;
        case FIELD_reportedSpeed: pp->setReportedSpeed(string2double(value)); break;
        case FIELD_headingDeg: pp->setHeadingDeg(string2double(value)); break;
        case FIELD_roadEdge: pp->setRoadEdge((value)); break;
        case FIELD_eventId: pp->setEventId((value)); break;
        case FIELD_eventType: pp->setEventType((value)); break;
        case FIELD_eventState: pp->setEventState((value)); break;
        case FIELD_eventPosX: pp->setEventPosX(string2double(value)); break;
        case FIELD_eventPosY: pp->setEventPosY(string2double(value)); break;
        case FIELD_severity: pp->setSeverity(string2long(value)); break;
        case FIELD_creationTime: pp->setCreationTime(string2simtime(value)); break;
        case FIELD_expiryTime: pp->setExpiryTime(string2simtime(value)); break;
        case FIELD_evidenceSummary: pp->setEvidenceSummary((value)); break;
        case FIELD_trustFeedbackScore: pp->setTrustFeedbackScore(string2double(value)); break;
        case FIELD_recTargetId: pp->setRecTargetId((value)); break;
        case FIELD_recDirectTrust: pp->setRecDirectTrust(string2double(value)); break;
        case FIELD_isMaliciousTx: pp->setIsMaliciousTx(string2bool(value)); break;
        case FIELD_seqNum: pp->setSeqNum(string2long(value)); break;
        default: throw omnetpp::cRuntimeError("Cannot set field %d of class 'SIOVMessage'", field);
    }
}

omnetpp::cValue SIOVMessageDescriptor::getFieldValue(omnetpp::any_ptr object, int field, int i) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount())
            return base->getFieldValue(object,field,i);
        field -= base->getFieldCount();
    }
    SIOVMessage *pp = omnetpp::fromAnyPtr<SIOVMessage>(object); (void)pp;
    switch (field) {
        case FIELD_msgCategory: return pp->getMsgCategory();
        case FIELD_senderSumoId: return pp->getSenderSumoId();
        case FIELD_receiverSumoId: return pp->getReceiverSumoId();
        case FIELD_senderAddress: return omnetpp::toAnyPtr(&pp->getSenderAddress()); break;
        case FIELD_clusterId: return pp->getClusterId();
        case FIELD_targetClusterId: return pp->getTargetClusterId();
        case FIELD_senderRole: return pp->getSenderRole();
        case FIELD_memberCount: return pp->getMemberCount();
        case FIELD_chScore: return pp->getChScore();
        case FIELD_senderPosX: return pp->getSenderPosX();
        case FIELD_senderPosY: return pp->getSenderPosY();
        case FIELD_reportedSpeed: return pp->getReportedSpeed();
        case FIELD_headingDeg: return pp->getHeadingDeg();
        case FIELD_roadEdge: return pp->getRoadEdge();
        case FIELD_eventId: return pp->getEventId();
        case FIELD_eventType: return pp->getEventType();
        case FIELD_eventState: return pp->getEventState();
        case FIELD_eventPosX: return pp->getEventPosX();
        case FIELD_eventPosY: return pp->getEventPosY();
        case FIELD_severity: return pp->getSeverity();
        case FIELD_creationTime: return pp->getCreationTime().dbl();
        case FIELD_expiryTime: return pp->getExpiryTime().dbl();
        case FIELD_evidenceSummary: return pp->getEvidenceSummary();
        case FIELD_trustFeedbackScore: return pp->getTrustFeedbackScore();
        case FIELD_recTargetId: return pp->getRecTargetId();
        case FIELD_recDirectTrust: return pp->getRecDirectTrust();
        case FIELD_isMaliciousTx: return pp->isMaliciousTx();
        case FIELD_seqNum: return pp->getSeqNum();
        default: throw omnetpp::cRuntimeError("Cannot return field %d of class 'SIOVMessage' as cValue -- field index out of range?", field);
    }
}

void SIOVMessageDescriptor::setFieldValue(omnetpp::any_ptr object, int field, int i, const omnetpp::cValue& value) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount()){
            base->setFieldValue(object, field, i, value);
            return;
        }
        field -= base->getFieldCount();
    }
    SIOVMessage *pp = omnetpp::fromAnyPtr<SIOVMessage>(object); (void)pp;
    switch (field) {
        case FIELD_msgCategory: pp->setMsgCategory(omnetpp::checked_int_cast<int>(value.intValue())); break;
        case FIELD_senderSumoId: pp->setSenderSumoId(value.stringValue()); break;
        case FIELD_receiverSumoId: pp->setReceiverSumoId(value.stringValue()); break;
        case FIELD_clusterId: pp->setClusterId(value.stringValue()); break;
        case FIELD_targetClusterId: pp->setTargetClusterId(value.stringValue()); break;
        case FIELD_senderRole: pp->setSenderRole(value.stringValue()); break;
        case FIELD_memberCount: pp->setMemberCount(omnetpp::checked_int_cast<int>(value.intValue())); break;
        case FIELD_chScore: pp->setChScore(value.doubleValue()); break;
        case FIELD_senderPosX: pp->setSenderPosX(value.doubleValue()); break;
        case FIELD_senderPosY: pp->setSenderPosY(value.doubleValue()); break;
        case FIELD_reportedSpeed: pp->setReportedSpeed(value.doubleValue()); break;
        case FIELD_headingDeg: pp->setHeadingDeg(value.doubleValue()); break;
        case FIELD_roadEdge: pp->setRoadEdge(value.stringValue()); break;
        case FIELD_eventId: pp->setEventId(value.stringValue()); break;
        case FIELD_eventType: pp->setEventType(value.stringValue()); break;
        case FIELD_eventState: pp->setEventState(value.stringValue()); break;
        case FIELD_eventPosX: pp->setEventPosX(value.doubleValue()); break;
        case FIELD_eventPosY: pp->setEventPosY(value.doubleValue()); break;
        case FIELD_severity: pp->setSeverity(omnetpp::checked_int_cast<int>(value.intValue())); break;
        case FIELD_creationTime: pp->setCreationTime(value.doubleValue()); break;
        case FIELD_expiryTime: pp->setExpiryTime(value.doubleValue()); break;
        case FIELD_evidenceSummary: pp->setEvidenceSummary(value.stringValue()); break;
        case FIELD_trustFeedbackScore: pp->setTrustFeedbackScore(value.doubleValue()); break;
        case FIELD_recTargetId: pp->setRecTargetId(value.stringValue()); break;
        case FIELD_recDirectTrust: pp->setRecDirectTrust(value.doubleValue()); break;
        case FIELD_isMaliciousTx: pp->setIsMaliciousTx(value.boolValue()); break;
        case FIELD_seqNum: pp->setSeqNum(omnetpp::checked_int_cast<int>(value.intValue())); break;
        default: throw omnetpp::cRuntimeError("Cannot set field %d of class 'SIOVMessage'", field);
    }
}

const char *SIOVMessageDescriptor::getFieldStructName(int field) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount())
            return base->getFieldStructName(field);
        field -= base->getFieldCount();
    }
    switch (field) {
        default: return nullptr;
    };
}

omnetpp::any_ptr SIOVMessageDescriptor::getFieldStructValuePointer(omnetpp::any_ptr object, int field, int i) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount())
            return base->getFieldStructValuePointer(object, field, i);
        field -= base->getFieldCount();
    }
    SIOVMessage *pp = omnetpp::fromAnyPtr<SIOVMessage>(object); (void)pp;
    switch (field) {
        case FIELD_senderAddress: return omnetpp::toAnyPtr(&pp->getSenderAddress()); break;
        default: return omnetpp::any_ptr(nullptr);
    }
}

void SIOVMessageDescriptor::setFieldStructValuePointer(omnetpp::any_ptr object, int field, int i, omnetpp::any_ptr ptr) const
{
    omnetpp::cClassDescriptor *base = getBaseClassDescriptor();
    if (base) {
        if (field < base->getFieldCount()){
            base->setFieldStructValuePointer(object, field, i, ptr);
            return;
        }
        field -= base->getFieldCount();
    }
    SIOVMessage *pp = omnetpp::fromAnyPtr<SIOVMessage>(object); (void)pp;
    switch (field) {
        default: throw omnetpp::cRuntimeError("Cannot set field %d of class 'SIOVMessage'", field);
    }
}

}  // namespace veins

namespace omnetpp {

}  // namespace omnetpp

