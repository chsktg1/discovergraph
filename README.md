# DiscoverGraph

A network inventory discovery and data catalog service. It ingests device and link records into an inventory graph, finds orphaned devices, computes blast-radius impact, traces upstream dependencies, and offers search over the catalog.

## What it does

- **Idempotent ingestion** — device records (id, type, site, owner, tags) and link records (upstream to downstream) can be ingested repeatedly; re-ingesting the same batch changes nothing.
- **Orphan detection** — lists devices that appear in no link in either direction, the inventory entries most likely to be stale or misrecorded.
- **Blast-radius impact** — for any device, returns every downstream device reachable from it in breadth-first order. Traversal is cycle-safe, so link loops cannot hang it.
- **Upstream tracing** — the mirror query: every device a given device depends on, directly or transitively.
- **Catalog search** — substring search across device id, type, site, owner, and tags, plus a per-site device count summary.

## Tech stack

- Python 3, standard library only (`collections`). No dependencies, no build step.

## How to run it

The inventory is a class; ingest records, then query the graph:

```python
from discovergraph import Inventory

inv = Inventory()
inv.ingest(
    devices=[{"id": "sw-1", "type": "switch", "site": "iad", "owner": "netops", "tags": ["core"]}],
    links=[("sw-1", "srv-1")],
)
inv.impact("sw-1")       # all downstream devices, BFS order
inv.upstream_of("srv-1") # all upstream dependencies
inv.orphans()            # devices with no links
inv.search("netops")     # catalog search
```

## Tests

```bash
python3 -m unittest discover -s tests
```

9 tests, all passing. They cover orphan detection, blast-radius impact (including the empty leaf case and cycle safety), upstream tracing, idempotent re-ingestion, search by tag and by site, and the site summary.

## Limitations

- The graph lives in memory and ingestion is batch only.
- No live discovery: there is no SNMP, LLDP, or other network protocol polling. Records arrive from the caller.
