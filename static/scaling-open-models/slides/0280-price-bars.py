"""Slide #price-bars. Generated once from the deck spec; edit this file directly from now on."""
from lib import *

ID = "price-bars"
ACT = 1
APPENDIX = False

SLIDE = kbars(ID,
    tc='T+03:35',
    title='Output price',
    act='02 Cheap',
    head='₹ per 1M output tokens',
    rows=[('DeepSeek V4.1 Flash', 55.4, '₹55', 'win', 'off-peak'), ('DeepSeek V4.1 Flash', 110.8, '₹111', 'open', 'peak hours'), ('Claude Sonnet 5.5', 924, '₹924', 'warn', ''), ('Claude Opus 5.5', 1847, '₹1,847', 'red', '33x off-peak Flash'), ('GPT-6.3 Astra', 3695, '₹3,695', 'pink', '67x')],
    source='DeepSeek, Anthropic and OpenAI API pricing pages, read 18 Dec 2026. USD/INR 92.37.',
    wbar=980,
    notes="""Output tokens are the expensive part. Flash off-peak is 33x cheaper than Opus 5.5, 67x cheaper than Astra.""")
