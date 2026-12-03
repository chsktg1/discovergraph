"""DiscoverGraph: network inventory discovery and data catalog service.
Ingests device and link records, builds the inventory graph, finds orphan
devices, computes blast-radius impact (everything downstream of a device),
and offers catalog search over device metadata. Idempotent re-ingestion.
Python 3 standard library only."""
from collections import defaultdict, deque

class Inventory:
    def __init__(self):
        self.devices = {}              # id -> {type, site, owner, tags}
        self.links = defaultdict(set)  # upstream -> {downstream}
        self.reverse = defaultdict(set)

    def ingest_device(self, device):
        self.devices[device["id"]] = {k: device.get(k) for k in ("type", "site", "owner", "tags")}
    def ingest_link(self, upstream, downstream):
        self.links[upstream].add(downstream)
        self.reverse[downstream].add(upstream)
    def ingest(self, devices, links):
        for d in devices: self.ingest_device(d)
        for u, dn in links: self.ingest_link(u, dn)

    def orphans(self):
        """Devices with no links in either direction."""
        linked = set(self.links) | set(self.reverse)
        for s in self.links.values(): linked |= s
        for s in self.reverse.values(): linked |= s
        return sorted(d for d in self.devices if d not in linked)

    def impact(self, device_id):
        """All devices downstream of device_id (blast radius), BFS order."""
        seen, order, q = set(), [], deque([device_id])
        while q:
            cur = q.popleft()
            for nxt in sorted(self.links.get(cur, ())):
                if nxt not in seen:
                    seen.add(nxt); order.append(nxt); q.append(nxt)
        return order

    def upstream_of(self, device_id):
        seen, order, q = set(), [], deque([device_id])
        while q:
            cur = q.popleft()
            for nxt in sorted(self.reverse.get(cur, ())):
                if nxt not in seen:
                    seen.add(nxt); order.append(nxt); q.append(nxt)
        return order

    def search(self, query):
        q = query.lower()
        out = []
        for did, meta in self.devices.items():
            hay = " ".join([did, str(meta.get("type") or ""), str(meta.get("site") or ""),
                            str(meta.get("owner") or ""), " ".join(meta.get("tags") or [])]).lower()
            if q in hay: out.append(did)
        return sorted(out)

    def site_summary(self):
        s = defaultdict(int)
        for meta in self.devices.values(): s[meta.get("site")] += 1
        return dict(s)
