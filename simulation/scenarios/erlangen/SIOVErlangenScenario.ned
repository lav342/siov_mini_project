import org.car2x.veins.nodes.RSU;
import org.car2x.veins.nodes.Scenario;
import org.car2x.veins.nodes.TrafficLight;
import siov.simulation.SIOVCoordinator;

network SIOVErlangenScenario extends Scenario
{
    submodules:
        rsu[1]: RSU {
            @display("p=1500,1500;i=veins/sign/yellowdiamond;is=vs");
        }
        tls[0]: TrafficLight {
        }
        coordinator: SIOVCoordinator {
            @display("p=80,80");
        }
}
