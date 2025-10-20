import time
import os
import json
from bgp_manager import BGPManager
from rr_checker import RRChecker


def load_json(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing {path}")
    with open(path) as f:
        return json.load(f)


def main(inventory_path="devices.yaml", policies_path="policies.json", rotate_interval=300):
    # Load inventory and policies
    inv = BGPManager.load_inventory(inventory_path)
    pol = load_json(policies_path)
    policies = pol["policy_rotation"]
    target_prefix = pol["target_prefix"]
    convergence_wait = pol.get("convergence_wait_seconds", 120)

    manager = BGPManager(inv)
    checker = RRChecker(inv)

    rr = inv["route_reflectors"][0]
    router = inv["ebgp_routers"][0]

    idx = 0
    while True:
        policy = policies[idx % len(policies)]
        print(f"\n=== Applying policy {policy['name']} for {target_prefix} ===")
        manager.apply_policy(router, policy, target_prefix)

        print(f"Waiting {convergence_wait}s for BGP convergence...")
        time.sleep(convergence_wait)

        next_hop = checker.get_next_hop(rr, target_prefix)
        if next_hop == policy["expected_next_hop"]:
            print(f"Policy {policy['name']} succeeded: next-hop = {next_hop}")
        else:
            print(f"Policy {policy['name']} failed: expected {policy['expected_next_hop']}, got {next_hop}")

        idx += 1
        print(f"Sleeping {rotate_interval}s until next policy rotation...\n")
        time.sleep(rotate_interval)


if __name__ == "__main__":
    main()
