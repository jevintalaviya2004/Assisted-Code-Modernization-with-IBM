# What I checked, and what the agent got wrong

## What the agent got wrong

The agent's first attempt at fixing `needs_service` used `0` as the default for a missing
`last_service_km`. That looked reasonable but was wrong — a car with odometer at 92,000 km
and a default of 0 would show 92,000 km since service, triggering a false flag. I caught it
because `test_missing_reading_is_not_treated_as_zero` was still failing after the fix. The
correct default is the current odometer value (meaning 0 km since service, i.e. treat it as
just serviced). The agent also used `str | None` type hint syntax which only works on Python
3.10+, but this project runs on 3.9 — it broke on import until I pointed it out.

## What I checked before I accepted its work

I ran `python verify.py` and `pytest` after every round of changes — not just at the end.
I checked that `SERVICE_INTERVAL_KM` stayed 15000 and `WARN_AT_PERCENT` stayed 80 in both
`km_wachter.py` and `settings.cfg`. I also ran `analyze.py` directly to confirm the output
printed without errors and that the group comparison numbers made sense before accepting them.

## What the data actually said

`km_since_service` is the strongest predictor of breakdown by a wide margin — cars that broke
down were on average 4,400 km more overdue than the ones that did not. `load_factor` (how hard
the car is driven) also separates the groups meaningfully. The two obvious guesses — total
odometer mileage and age in years — turned out to be almost useless: the difference between
the broke-down group and the safe group was under 150 km on odometer and 0.01 years on age.
The risk score is built on the two factors that actually matter, not the ones that feel intuitive.