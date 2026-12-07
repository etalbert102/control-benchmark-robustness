"""Shared-recognition lower certificate using monotone cost-policy envelopes."""

from research_v1.recognition import solve


def lower_certificate(ca_lower, cb_upper, y, groups, epsilon, **options):
    """For any shared cost field, coordinatewise envelope ordering and S monotonicity
    imply contrast >= this shared-q minimum. Uniform costs recover recognition-only.
    """
    return solve(ca_lower, cb_upper, y, groups, epsilon, **options)
