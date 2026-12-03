import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from discovergraph import Inventory

DEVICES = [
    {"id": "core-1", "type": "router", "site": "Tampa", "owner": "netops", "tags": ["core"]},
    {"id": "agg-1", "type": "switch", "site": "Tampa", "owner": "netops", "tags": ["aggregation"]},
    {"id": "agg-2", "type": "switch", "site": "Tampa", "owner": "netops", "tags": ["aggregation"]},
    {"id": "host-1", "type": "server", "site": "Tampa", "owner": "platform", "tags": ["compute"]},
    {"id": "host-2", "type": "server", "site": "Dallas", "owner": "platform", "tags": ["compute"]},
    {"id": "spare-1", "type": "switch", "site": "Dallas", "owner": "netops", "tags": ["spare"]},
]
LINKS = [("core-1", "agg-1"), ("core-1", "agg-2"), ("agg-1", "host-1"), ("agg-2", "host-2")]

class T(unittest.TestCase):
    def setUp(self):
        self.inv = Inventory(); self.inv.ingest(DEVICES, LINKS)
    def test_orphan_detection(self):
        self.assertEqual(self.inv.orphans(), ["spare-1"])
    def test_impact_blast_radius(self):
        self.assertEqual(set(self.inv.impact("core-1")), {"agg-1", "agg-2", "host-1", "host-2"})
    def test_impact_leaf_is_empty(self):
        self.assertEqual(self.inv.impact("host-1"), [])
    def test_upstream_trace(self):
        self.assertEqual(set(self.inv.upstream_of("host-2")), {"agg-2", "core-1"})
    def test_idempotent_reingest(self):
        self.inv.ingest(DEVICES, LINKS)
        self.assertEqual(self.inv.orphans(), ["spare-1"])
        self.assertEqual(len(self.inv.impact("core-1")), 4)
    def test_search_by_tag(self):
        self.assertEqual(self.inv.search("compute"), ["host-1", "host-2"])
    def test_search_by_site(self):
        self.assertEqual(self.inv.search("dallas"), ["host-2", "spare-1"])
    def test_site_summary(self):
        self.assertEqual(self.inv.site_summary(), {"Tampa": 4, "Dallas": 2})
    def test_cycle_safe_impact(self):
        self.inv.ingest_link("host-1", "core-1")  # creates a cycle
        imp = self.inv.impact("core-1")
        self.assertEqual(len(imp), len(set(imp)))  # no duplicates, terminates
if __name__ == "__main__": unittest.main()
