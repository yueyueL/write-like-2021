Fictional author answers for held-out sample 02 (all projects, tools, and numbers are invented for testing).

- The project started in March 2023, when we replayed a two-year-old firmware image, still carrying a valid signature, on a donated smart-meter gateway; the device accepted it on the first try.
- The monotonic counter lives in an OTP fuse bank where the chip has one; on the four device classes without fuses we add an external secure element at US$0.42 per unit.
- We kept the offline release authority separate from the build server even though it adds about 10 minutes of manual signing per release, because a compromised distributor appeared in 3 of the 5 real incidents we reviewed.
- The 14 device classes range from Cortex-M0+ boards with 64 KB of RAM to a Cortex-A53 gateway.
- Of the 212 downgrade attempts, 150 were replayed over the network and 62 were injected by hand through the SPI flash; none was accepted.
- What surprised us: the energy overhead came mostly from erasing the flash page that stores the counter, not from the signature checks. Batching counter writes cut the overhead from 11.2% to the 6.3% we report.
- The manifest validity window is 14 days.
