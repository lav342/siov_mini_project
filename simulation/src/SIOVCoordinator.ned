package siov.simulation;

simple SIOVCoordinator
{
    parameters:
        @class(veins::SIOVCoordinator);
        string runId = default("run_001");
        string scenarioName = default("normal_traffic");
        string outputDir = default("results/run_001");
        int randomSeed = default(42);
        double commRange @unit(m) = default(300m);

        // Pothole configuration
        bool potholeEnabled = default(false);
        string potholeId = default("POTHOLE_001");
        string potholeEdge = default("4319352#1");
        double potholePosX = default(0);
        double potholePosY = default(0);
        double potholeRadius = default(60);
        double potholeStartTime @unit(s) = default(35s);
        double potholeEndTime @unit(s) = default(185s);
        double potholeSpeedLimit = default(4.5);
        int potholeSeverity = default(2);

        // Accident configuration
        bool accidentEnabled = default(false);
        string accidentId = default("ACCIDENT_001");
        string accidentEdge = default("30350450#1");
        string accidentVehicleId = default("");
        double accidentStartTime @unit(s) = default(65s);
        double accidentDuration @unit(s) = default(55s);
        int accidentSeverity = default(3);
        bool rerouteOnVerifiedAccident = default(true);

        // Cluster head failure test
        bool chFailureEnabled = default(false);
        double chFailureTime @unit(s) = default(95s);
        double chFailureDuration @unit(s) = default(45s);

        // Attack specification: semicolon-separated id:type:start:end
        // Types: FALSE_SPEED, ON_OFF, FALSE_ROAD_EVENT, FALSE_ACCIDENT, FALSE_POTHOLE, FALSE_TRAFFIC_REC
        string attackerSpec = default("");
}
