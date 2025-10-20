from netmiko import ConnectHandler


class RRChecker:
    def __init__(self, inventory):
        self.inventory = inventory

    def connect(self, device):
        return ConnectHandler(
            device_type=device["device_type"],
            host=device["host"],
            username=device["username"],
            password=device["password"]
        )

    def get_next_hop(self, rr, prefix):
        """
        Query RR BGP table for target prefix and return next-hop IP.
        """
        conn = self.connect(rr)
        output = conn.send_command(f"show ip bgp {prefix}")
        conn.disconnect()

        # parse next-hop from output (simplified)
        nh = None
        for line in output.splitlines():
            if "Next Hop" in line or "next hop" in line.lower():
                nh = line.split()[-1]
                break
        return nh
