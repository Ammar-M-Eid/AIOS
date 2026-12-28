# Defense package and final checks

**RAM control on nine fresh Ubuntu 26.10 boots.** The revised worker T missed 25 of 810 deadlines, a 79.2% reduction from the previous 120. In the new series, the earlier worker R missed 226 and observation B missed 761. T kept at least 80% of background work in 9/9 blocks against B and 9/9 against R. The minima were 128.09% and 124.12%. The predeclared comparison passed. One enrolled foreground helper shares guest CPU 1 with a cooperating background worker. This finding covers the cooperating lab workload under guest CPU reservation on one host. The ordinary service remains observation-only.

[All 27 blocks](../../research/RAM_TAIL.md) · [Three-page comparison](../../research/ram-window/RAM-tail.pdf) · [Timing summary](../../research/ram-window/split/summary.json) · [Rejected trial](../../research/ram-window/tail/summary.json)

**RAM deadlines on three new Ubuntu 26.10 boots.** The revised worker missed 120 of 810 deadlines. In the same study the previous controller missed 446 and observation missed 751. The previous reserved series recorded 235/810. The revised worker retained at least 80% of the observation arm's background work in 9/9 blocks. Its minimum was 90.43% (7,287 of 8,058 copies). Median paired p95 fell 97.96% against observation. The predeclared study passed. This result covers a cooperating synthetic worker on reserved guest CPUs.

[Nine-block comparison](../../research/RAM_DEADLINES.md) · [One-page results](../../research/ram-window/deadline/RAM-deadlines.pdf) · [Replay data](../../research/ram-window/deadline/summary.json)


For the latest software evidence use the [matched results](../../research/MATCHED_RESULTS.md), [test record](TEST_REPORT.md) and [control readbacks](VM_VALIDATION.md). The older workload exhibits describe the pilot.

Use [the read-only runbook](OPERATIONS.md), [experiment record](VM_VALIDATION.md) and [defense questions](REHEARSAL.md) for the discussion.

The restricted working folder on the preparation PC is `Defense-Review` beside the repository checkout. It contains AIOS-GP1-Workload.pptx and AIOS-GP1-Workload.pdf. Both have 22 slides. The editable copy uses the original university theme and includes speaker notes. The midterm roster supplies provisional cover names. The team lead should verify spelling, course code, supervisor and assignments. Keep the template and populated copies private.

## Speaking plan

The proposed talk takes 24 minutes. Reserve six minutes for questions. The speaker roles describe parts of the talk. Record actual assignments and durations at the team rehearsal.

| Slide | Topic | Speaking role | Seconds |
|---|---|---|---|
| 1 | AIOS | Opening | 25 |
| 2 | What the demonstration covers | Opening | 25 |
| 3 | Outline | Opening | 25 |
| 4 | Why did the editor freeze? | Opening | 55 |
| 5 | What Linux can tell us | Research | 55 |
| 6 | Low CPU use can hide a circular wait | Research | 50 |
| 7 | How we chose the measurements | Research | 65 |
| 8 | Who would use AIOS? | Research | 40 |
| 9 | Which questions can each tool answer? | Research | 60 |
| 10 | How AIOS fits into a Linux workstation | Design | 55 |
| 11 | What each user needs | Design | 45 |
| 12 | Which requirements take priority? | Design | 65 |
| 13 | How a sample becomes evidence | Design | 70 |
| 14 | Service boundaries and data flow | Design | 100 |
| 15 | Which data fits each question? | Data | 45 |
| 16 | Six trial archives passed the hash check | Data | 60 |
| 17 | How we built the prototype | Implementation | 70 |
| 18 | Two threads wait for each other | Demo | 260 |
| 19 | All three controls recovered after audit failures | Evaluation | 155 |
| 20 | CPU weight deserves a longer trial | Evaluation | 75 |
| 21 | References | Evaluation | 30 |
| 22 | Thank you | Team | 10 |

## Before submission

- [ ] Team lead confirms the defense date D, the Q&A allocation, approved scope and team roster. Record the report deadline as D minus five days.
- [ ] Each member supplies dated work links and an explanation of one reviewed decision. Record reviewer, alternatives, chosen action and follow-up in the private team record.
- [ ] Report owner compares [the five sections](REPORT.pdf) with the course form, verifies references and obtains supervisor review. Submit the approved PDF and retain the receipt.
- [ ] Demo operator runs the [two scenarios](OPERATIONS.md) under an ordinary account on the presentation device. Use [the recorded dashboard](LIVE.png) and [the six guest readings](VM_VALIDATION.pdf) as the offline fallback.
- [ ] Presentation owner opens the PPTX and PDF offline on the projector. Open the private Design.pdf for use cases, data flow, entity relationships and watchdog recovery. These four views describe the proposed architecture. Rehearse speaker changes and log actual minutes, questions and follow-ups in [the rehearsal record](REHEARSAL.md).

## Review history

At merged revision 7852836 the observer demonstrated a cycle and ordinary locking again in WSL. The isolated Ubuntu 26.10 result remains tied to runner 76036bb. See [test history](TEST_REPORT.md). The first PowerPoint render overlapped three figures. The corrected export separated figure and copy on slides 10, 14 and 18. The private PDF renders all 22 pages and the editable file carries 22 notes sections.

## Private copy verification

Use SHA-256 on the team review copies before presenting.

- Design.pdf `9920d31d60c279637b223fd7f51b93e3cbdd75c4446f3404a00a872748446e1c`

## Workload review copies

Open the updated cover and speaker notes on the presentation machine. The team still needs to confirm assignments.

- AIOS-GP1-Workload.pptx `f29f7cf2378332112d7e9f17f1ead4f8c131b5542ed0496093f2adfc4dbb088c`
- AIOS-GP1-Workload.pdf `7d2714a774e30e0d1b3677fbf515fe93b83d8ddbb50a298c78ed1a0f0160b8fa`

For the latest RAM comparison include [the two-page table](../../research/ram-window/RAM-startup.pdf), [all clocks and caveats](../../research/RAM_STARTUP.md) and both startup and tiles evidence folders.
