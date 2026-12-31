def clips(m):
    m.clip("idle", 1, lambda p, t: p.size("arrow", 0.001))
