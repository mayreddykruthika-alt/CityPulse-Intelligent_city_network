"""Zone access policy, mirroring `ip access-list extended COLLEGE-IN` on Core-3."""

BLOCKED = {"College": {"Hospital", "Police", "Fire"}}


def can_initiate(source_zone, destination_zone):
    return destination_zone not in BLOCKED.get(source_zone, set())


def blocked_destinations(zone):
    return sorted(BLOCKED.get(zone, set()))
