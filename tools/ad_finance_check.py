"""Check the emitted Paris note, not a simulation of EU4 event timing."""
import re
from ad_content import Content,finance
from ad_programmes import credit
c=Content()
finance(c)
credit(c)
for num,flow in [(24,[-100,100]),(25,[-100,100])]:
    event=c.events[f'american_destiny.{num}']
    assert list(map(int,re.findall(r'add_treasury = (-?\d+)',event)))==flow
    assert 'tag = FRA' in event and 'exists = USA' in event
    assert 'add_interest' not in event and 'add_loan' not in event
    assert 'add_treasury' not in event.split('option = {')[-1]
a,b=(c.events[f'american_destiny.{n}'] for n in (24,25))
assert 'NOT = { has_country_flag = ad_disbursed }' in a and 'set_country_flag = ad_disbursed' in a
assert 'id = american_destiny.25 days = 730' in a
for flag in ('ad_paris_due','ad_receivable'):
    assert 'set_country_flag = '+flag in a and 'has_country_flag = '+flag in b
    assert b.count('clr_country_flag = '+flag)==2
assert 'add_treasury' not in c.decisions['ad_close_note']
assert 'add_treasury' not in c.decisions['ad_paris_offer']
print('Principal conserved, no payout on refusal/default/write-off. Test timing and tag changes in EU4.')
