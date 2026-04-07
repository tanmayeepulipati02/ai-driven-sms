"""
Helper utilities for the ERP app.

Admission number format (from spec): YYBCSNN
  YY  — last 2 digits of the admission year
  BC  — 2-digit branch code
  S   — section digit (1-indexed)
  NN  — 2-digit serial number within that year + branch + section
"""

from datetime import date

# Branch code mapping per ERP_MASTER_SPEC §5
BRANCH_CODES = {
    'Civil':  '01',
    'Mech':   '02',
    'ECE':    '04',
    'CSE':    '05',
    'EEE':    '06',
    'IT':     '07',
    'Chem':   '08',
    'Biotech':'09',
    'CSM':    '12',
    'CIE':    '13',
    'AI&DS':  '14',
    'AIM':    '15',
}

# Reverse lookup: code → branch name
CODE_TO_BRANCH = {v: k for k, v in BRANCH_CODES.items()}


def generate_admission_number(branch, section, serial, year=None):
    """
    Generate an admission number in the format YYBCSNN.

    Args:
        branch  (str): Branch name exactly as listed in BRANCH_CODES
                        (e.g. 'CSE', 'ECE', 'AI&DS').
        section (int): Section digit (1, 2, 3 …).
        serial  (int): Serial number within that year/branch/section (1–99).
        year    (int | None): 4-digit admission year. Defaults to the current year.

    Returns:
        str: 7-character admission number, e.g. '2405201'.

    Raises:
        ValueError: If the branch is unknown, or section/serial are out of range.
    """
    if branch not in BRANCH_CODES:
        raise ValueError(
            f"Unknown branch '{branch}'. "
            f"Valid branches: {', '.join(sorted(BRANCH_CODES.keys()))}"
        )

    if not (1 <= section <= 9):
        raise ValueError(f"Section must be 1–9, got {section}.")

    if not (1 <= serial <= 99):
        raise ValueError(f"Serial must be 1–99, got {serial}.")

    if year is None:
        year = date.today().year

    yy = str(year)[-2:]           # last 2 digits
    bc = BRANCH_CODES[branch]     # 2-digit branch code
    s  = str(section)             # 1 digit
    nn = str(serial).zfill(2)     # 2 digits, zero-padded

    return f"{yy}{bc}{s}{nn}"


def get_branch_choices():
    """Return a list of (code, name) tuples suitable for Django model choices."""
    return [(code, name) for name, code in sorted(BRANCH_CODES.items(), key=lambda x: x[1])]
