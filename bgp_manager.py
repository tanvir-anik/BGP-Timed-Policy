import yaml
import time
from netmiko import ConnectHandler


class BGPManager:
    def __init__(self, inventory):
        self.inventory = inventory

    def connect(self, device):
        return ConnectHandler(
            device_type=device["device_type"],
            host=device["host"],
            username=device["username"],
            password=device["password"]
        )

    @staticmethod
    def load_inventory(path="devices.yaml"):
        with open(path) as f:
            return yaml.safe_load(f)

    def apply_policy(self, router, policy, target_prefix):
        """
        Apply policy on eBGP router by adjusting local preference
        and optionally route-maps for outgoing traffic.
        """
        conn = self.connect(router)

        cmds = [
            f"ip prefix-list PFX permit {target_prefix}",
            f"route-map {policy['name']} permit 10",
            f" set local-preference {policy['local_pref']}",
            f"router bgp 65001",
            f" neighbor {policy['preferred_peer']} route-map {policy['name']} out",
            f"clear ip bgp * out"
        ]
        conn.send_config_set(cmds)
        conn.disconnect()
        print(f"Applied policy {policy['name']} on {router['host']}")
