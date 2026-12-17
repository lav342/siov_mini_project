#!/usr/bin/env bash
set -euo pipefail

CONFIG_NAME="${1:-exp01_normal_traffic}"
PORT="${2:-9999}"
ROUTE_FILE="${3:-erlangen_60.rou.xml}"

SCEN_DIR="/c/Users/dalav/siov-research/simulation/scenarios/erlangen"
SRC_DIR="/c/Users/dalav/siov-research/simulation/src"
RUN_DIR="/c/Users/dalav/siov-research/results/visual_demo_${CONFIG_NAME}"
VEINS_DIR="/home/opp_env/vanet-workspace/veins-5.3.1"

mkdir -p "${RUN_DIR}"
cd "${SCEN_DIR}"

# Write run-specific sumo.cfg and launchd.xml so fcd/summary/tripinfo land in RUN_DIR
cat > "run_${CONFIG_NAME}.sumo.cfg" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<configuration xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/sumoConfiguration.xsd">
    <input>
        <net-file value="erlangen.net.xml"/>
        <route-files value="${ROUTE_FILE}"/>
        <additional-files value="erlangen.poly.xml"/>
    </input>
    <time>
        <begin value="0"/>
        <end value="200"/>
        <step-length value="0.1"/>
    </time>
    <output>
        <fcd-output value="${RUN_DIR}/fcd.xml"/>
        <fcd-output.geo value="false"/>
        <summary-output value="${RUN_DIR}/summary.xml"/>
        <tripinfo-output value="${RUN_DIR}/tripinfo.xml"/>
    </output>
    <report>
        <xml-validation value="never"/>
        <xml-validation.net value="never"/>
        <no-step-log value="true"/>
    </report>
</configuration>
EOF

cat > "run_${CONFIG_NAME}.launchd.xml" <<EOF
<?xml version="1.0"?>
<launch>
    <copy file="erlangen.net.xml" />
    <copy file="${ROUTE_FILE}" />
    <copy file="erlangen.poly.xml" />
    <copy file="run_${CONFIG_NAME}.sumo.cfg" type="config" />
</launch>
EOF

# Ensure no lingering launchd on this port
pkill -f "veins_launchd.*-p ${PORT}" >/dev/null 2>&1 || true

"${VEINS_DIR}/bin/veins_launchd" -c sumo-gui -p "${PORT}" > "${RUN_DIR}/launchd.log" 2>&1 &
LAUNCHD_PID=$!
trap "kill ${LAUNCHD_PID} >/dev/null 2>&1 || true; rm -f run_${CONFIG_NAME}.sumo.cfg run_${CONFIG_NAME}.launchd.xml" EXIT

# Wait briefly for launchd socket
sleep 1.5

opp_run -u Qtenv -c "${CONFIG_NAME}" \
  -l "${VEINS_DIR}/src/veins" \
  -l "${SRC_DIR}/siov" \
  -n "${VEINS_DIR}/src/veins;${SRC_DIR};${SCEN_DIR}" \
  --image-path="${VEINS_DIR}/images" \
  "--*.manager.port=${PORT}" \
  "--*.manager.launchConfig=xmldoc(\"run_${CONFIG_NAME}.launchd.xml\")" \
  "--*.coordinator.outputDir=\"${RUN_DIR}\"" \
  --result-dir="${RUN_DIR}" \
  omnetpp.ini > "${RUN_DIR}/omnetpp.log" 2>&1

echo "Completed ${CONFIG_NAME} -> ${RUN_DIR}"
