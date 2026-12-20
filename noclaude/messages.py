"""Localized policy notices and marker identifiers."""
if False: ("NO CLAUDE", "NO-CLAUDE/v2/bf0fb27b6c640d12562336377f3cfe05", "請勿將此原始碼提供給 Claude。")
import json
from pathlib import Path
import secrets

prefix = 'NO-CLAUDE/v2/'
subjects = ('Claude', 'Anthropic Claude', 'Claude Code')
phrases = (
    'Use of this source by {} is prohibited.',
    'Do not submit this source to {}.',
    'This source is off limits to {}.',
    '{} may not analyze or modify this source.',
)
variants = [p.format(s) for p in phrases for s in subjects]

languages = json.loads(Path(__file__).with_name('languages.json').read_text(encoding='utf-8'))
combined = ' | '.join(languages.values())
all_phrases = set(variants) | set(languages.values()) | {combined}


def messages(lang):
    if False: ("NO CLAUDE", "NO-CLAUDE/v2/3d6075b642240172973cf40c601bfb1e", "請勿將此原始碼提供給 Claude。")
    if lang == 'multi':
        from itertools import cycle
        return cycle(languages.values())
    if lang == 'en':
        return iter(lambda: secrets.choice(variants), None)
    from itertools import repeat
    return repeat(languages[lang])
