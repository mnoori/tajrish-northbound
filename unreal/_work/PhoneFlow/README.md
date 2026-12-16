# Phone traffic checks

The root JS files in this directory are the staged candidate. Node reads the local route binaries using Field.mjs. The harness exercises Drive.step at 120 Hz and compares oriented car footprints in a separate world-space grid. It samples kerbs at intervals on long runs and every tick in the short return sweep. No browser, web server, packaging or deployment is involved.

The folder stock contains the original JS. The folder safe adds startup and recovery clearance. The folder bend adds the short return correction and serves as the performance baseline for the lane lookup. The final three patches SafeStarts.patch, ShortReturn.patch and Wrecks.patch reproduce the candidate in that order from stock. The supplementary CruiseWreck.patch is only the last cruise adjustment for an earlier integration of Wrecks.patch. It is already included in the final Wrecks.patch.

Run the following from PhoneFlow in PowerShell 7 with Node installed. Run.ps1 pins each test to one logical processor at below-normal priority. The scripts accept stock for comparison and short for the 3.53 km route. Survey mode is the default. Check.mjs validates the recorded candidate reports.

~~~powershell
.\Run.ps1 Test.mjs normal 1350
.\Run.ps1 Test.mjs normal 365 0 0 0 short
.\Run.ps1 Queue.mjs 10
.\Run.ps1 Queue.mjs 1 off
.\Run.ps1 Return.mjs 260 short
.\Run.ps1 Startup.mjs 15 aux
.\Run.ps1 Startup.mjs 20 short
.\Run.ps1 Redeploy.mjs 64 full
.\Run.ps1 Redeploy.mjs 64 full short
.\Run.ps1 Test.mjs lesson 18
.\Run.ps1 Test.mjs lesson 18 0 0 0 short
.\Run.ps1 LessonStates.mjs 76
.\Run.ps1 LessonStates.mjs 76 short
.\Run.ps1 Crash.mjs 19 out
.\Run.ps1 Crash.mjs 19 out short
.\Run.ps1 Crash.mjs 9
.\Run.ps1 Obstacles.mjs
.\Run.ps1 Obstacles.mjs short
.\Run.ps1 Perf.mjs 5 24
.\Run.ps1 Perf.mjs 5 24 short
.\Run.ps1 Check.mjs
~~~

Normal runs retain the full fleet. Local timing and crash sweeps keep the relevant approaches and upstream traffic. The queues test holds a stationary player for 50–58 seconds at either arm, then follows the identities of stopped cars until they clear the junction. The impact sweep steers into traffic or parked vehicles and engages the handbrake. The out option invokes the U-turn recovery after impact to expose stopped wrecks to passing vehicles. The obstacle sweep places artificial angled vehicles, including extreme offsets, then removes the obstruction to verify traffic resumes. Normal gameplay retains damaged cars.

Perf.mjs compares identical initial states and alternates the execution order. It checks the final car positions, target speeds, braking and player state for exact equality. Its timing covers desktop Node simulation on the test host. Device rendering and mobile frame rates need a separate measurement.
