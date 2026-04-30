# survey-gen

Generate UX research / NPS / CSAT surveys with debiased question
wording. Sells to PMs, researchers, agencies that don't have a
research methodologist on staff.

## Pricing
- $19 one-shot survey
- $99/mo (unlimited generation, multi-goal)

## Run

```powershell
cd C:\openclaw-products\survey-gen
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .

surveygen build \
  --goals "understand churn drivers,measure feature adoption,gauge willingness to pay" \
  --audience "B2B SaaS users at $1-50M ARR companies" \
  --max-q 12 \
  --out churn-survey.json
```
