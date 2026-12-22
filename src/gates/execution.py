"""Gate 5 calls only an injected paper broker after policy checks."""


def check(m, c, approved, broker):
    if c.live_enabled:
        if not approved:
            raise ValueError("live mode requires human approval")
        raise ValueError("live adapter deliberately unavailable")
    if c.require_approval and not approved:
        raise ValueError("paper approval required")
    if m.action == "HOLD" or m.size < 1:
        raise ValueError("empty order")
    return broker(m)
