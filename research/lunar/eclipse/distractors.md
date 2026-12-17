# A larger pile of unlabeled clips

We have seen the results for 68 full-moon clips per station. The [four-bit trial](match-plan.md) fell short. After that result, we applied the same encoding to the simpler first-difference measurement. It matched every target and chose +15 minutes for all five bin origins. We chose the combination on the same records. The next test checks additional pairings.

Keep all 68 original clips. In each of the 47 [three-day recordings](extended.md), extract every other complete 12-hour window centered an integer multiple of 12 hours from that full moon. These do not overlap one another or the original 12 hours. The phase of the five-minute bins stays anchored to the local start of the clip. Use the same quality requirements, no label information, the original bin origin, 25 candidate offsets and five disjoint pairs. Allow matches across dates and across different parts of the same three-day record.

Test all four representations including the new four-bit energy combination. Success for each requires selecting all five eclipse pairs at a delay between +10 and +20 minutes. Compare the number of eligible pairs, total bytes including quality counts and time on the same search implementation. Reuse spectral measurements across the full and compact versions, likewise for energy. Time extraction and search separately. Retain the five original targets, even if part of the day around them is unusually active. Publish all misses.

We previously used these longer recordings in a different task. These are additional background windows for the matching algorithm, not unseen eclipses. The search still receives the number of target pairs and a collection constructed around full moons.
