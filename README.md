# DiscoverGraph
Network inventory discovery and data catalog service (Python 3, stdlib only). Ingests device and link records idempotently, finds orphan devices with no links, computes blast-radius impact (all downstream devices, cycle-safe BFS), traces upstream dependencies, and searches the catalog by type, site, owner or tag.
Run: `python3 -m unittest discover -s tests` — 9 tests.
Honest limits: in-memory graph, batch ingestion only; no live SNMP/LLDP discovery protocol.
