"""Project Alpha R02 portfolio research lab (minimum capability; validated on SYNTHETIC fixtures only).

Scope: monthly, portfolio-level studies of rule-based overlays versus matched passive portfolios. Nothing here reads market data, calls a provider, or
touches the FX trade-based lab (alpha_phase0a/lab). Real-data access is impossible without a SegmentGuard authorised by the management-approved frozen
specification hash. Reuses lab.stats.paired_block_test (null-centred paired block bootstrap) and multiple_testing.holm.
"""
