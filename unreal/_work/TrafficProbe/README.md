# Offline traffic checks

Run from Studio on a machine with the installed art environment and Windows build tools. This probe compiles a small standalone MSVC test. It does not launch an editor, change runtime sources, or package the game.

```powershell
& .\_work\TrafficProbe\Run.ps1
& .\_work\TrafficProbe\Run.ps1 -Signals
```

The first invocation uses the frozen pre-signal planner and single-sample vehicle snapshots to compare the previous full-agent search with the wrapped station search. Both modes run the same code for each lane, headway, acceleration, brake and motion decision. The report in `results.txt` includes candidate visits and median timings over eleven groups of sixty fixed steps. The snapshot deliberately leaves the junction unregulated to record the baseline overlap rate.

The second invocation refreshes the current `Flow.cpp`, `StreetDrive.cpp` and `Parkway.h` extracts and writes `signals.txt`. It links the production Cedar contact and vehicle code with the standalone powertrain and a flat, dry surface. It exercises 40 traffic scenarios over the actual Survey alignment, synthetic queues starting 91 m upstream, closer capped entries 27 m upstream, and a stationary driver occupying either approach. Overlap checks use oriented vehicle bounds within 13 m of the crossing. Eight separate red-light traversals cover both directions and both lane pairs. They use the same contact candidate predicates as free driving and require a measured impulse, damage on the player, and reciprocal contact.

The signal trace counts crossings of the nominal stop mark while the display is red. Cars already committed on amber can cross that mark in the all-red interval. The overlap checks distinguish those clearances from a conflicting vehicle entering the junction.

The native harness isolates the traffic planner. It excludes rendering, component updates, separate side-road traffic, scheduled transit, terrain and other Unreal systems. The Avenue comparison also uses the Survey-style standalone fleet with transit disabled. The wrapped station comparison should be read as evidence about planner scaling. Use packaged profiling for end-to-end frame time.
