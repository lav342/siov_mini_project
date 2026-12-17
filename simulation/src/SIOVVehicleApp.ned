package siov.simulation;

import org.car2x.veins.modules.application.ieee80211p.DemoBaseApplLayer;

simple SIOVVehicleApp extends DemoBaseApplLayer
{
    parameters:
        @class(veins::SIOVVehicleApp);
        double tickInterval @unit(s) = default(1.0s);
        double commRange @unit(m) = default(300m);
        double neighborTimeout @unit(s) = default(3.5s);
        int maxClusterSize = default(12);
        double clusterHysteresis = default(0.15);
        double minClusterResidence @unit(s) = default(5.0s);
        double chHysteresis = default(0.12);
        double minLeadershipTime @unit(s) = default(6.0s);
        double chTrustThreshold = default(0.50);
        int corroborationThreshold = default(2);
        double eventExpiryWindow @unit(s) = default(60.0s);
        double onOffCycleSeconds @unit(s) = default(30.0s);
        double onOffDutyRatio = default(0.5);
}
