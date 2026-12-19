"""Slide #compute. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "compute"
ACT = 4
APPENDIX = False

SLIDE = kbars(ID,
    tc='T+37:31',
    title='Compute you get',
    act='01 Subsidy',
    head='What a $200 plan buys, at API prices',
    sub='API-equivalent compute a month, maxed out',
    rows=[('ChatGPT Pro $200', 14000, '~$14,000 · ₹12.9 lakh', 'warn', '~70x'), ('Claude top tier $200', 8000, '~$8,000 · ₹7.4 lakh', 'warn', '~40x'), ('What you pay', 200, '$200 · ₹18,470', 'closed', '')],
    source='SemiAnalysis estimate via Tom’s Guide, 17 Jun 2026 (API-equivalent, not what the labs spend; measured before the Ultra rename). Estimate.',
    top=430,
    rowh=104,
    wbar=720,
    notes="""Not what it costs them, what it would cost you at API prices. That gap is a subsidy.""")
