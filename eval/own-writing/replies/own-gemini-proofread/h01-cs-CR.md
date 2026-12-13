MAVLink is a lightweight communication protocol between Unmanned Aerial Vehicles (UAVs) and ground control stations (GCSs). It defines a set of bi-directional messages exchanged between a UAV (aka drone) and a ground station. The messages carry information about the UAV's state and control commands sent from the ground station. However, the MAVLink protocol is not secure and has several vulnerabilities to different attacks that result in critical threats and safety concerns. Very few studies have provided solutions to this problem. In this paper, we discuss the security vulnerabilities of the MAVLink protocol and propose MAVSec, a security-integrated mechanism for MAVLink that leverages the use of encryption algorithms to ensure the protection of exchanged MAVLink messages between UAVs and GCSs. To validate MAVSec, we implemented it in Ardupilot and evaluated the performance of different encryption algorithms (i.e., AES-CBC, AES-CTR, RC4, and ChaCha20) in terms of memory usage and CPU consumption. The experimental results show that ChaCha20 has better performance and is more efficient than the other encryption algorithms. Integrating ChaCha20 into MAVLink can provide message confidentiality, without affecting its performance, while occupying less memory and using less CPU, thus preserving memory and saving battery for the resource-constrained drone.

**Changes**

- The MAVLink → MAVLink (proper protocol names used alone do not take "the", unlike "the MAVLink protocol")
- is lightweight → is a lightweight (singular countable noun "protocol" needs an article)
- carry out → carry (word choice: "carry out" means execute; messages "carry" information)
- UAV's states → UAV's state (idiomatic singular noun number for telemetry state; "states" is only needed if referring to formal finite-state-machine states)
- different attack → different attacks (plural noun required after "different")
- studies provided → studies have provided (present perfect fits better when describing the state of prior literature up to the present)
- discuss about → discuss ("discuss" is a transitive verb and does not take "about")
- (i.e. → (i.e., (standard academic punctuation after "i.e.")
- ChaCha20 have a better performance → ChaCha20 has better performance (singular subject-verb agreement; "performance" is uncountable here so drop "a")
- than other → than the other ("the" specifies the other three algorithms you tested, rather than all encryption algorithms in existence)
- guarantee its messages confidentiality → provide message confidentiality (claim strength + noun adjunct: encryption alone provides confidentiality against passive eavesdropping, whereas "guarantee" is an overclaim in security papers without formal proofs/authentication; "message" acts as a singular modifier)
- occupying less memory and CPU consumption, thus, → occupying less memory and using less CPU, thus ("occupying ... CPU consumption" is a verb-noun mismatch; comma after "thus" removed because "thus" modifies the participle "preserving")
- saving the battery → saving battery ("saving battery" or "saving battery power" is the standard uncountable phrase; "saving the battery" sounds like rescuing the physical battery)

**Optional suggestions (not applied, to keep your voice and stay well under the 15% edit limit)**

1. *Register:* "(aka drone)" is slightly informal for an abstract — consider "(drone)" or dropping it since "UAV" is already defined. Also check capitalization of "ArduPilot", which is the project's official styling.
2. *Claim check in the final sentence:* "without affecting its performance" is a strong absolute claim (encryption always adds non-zero latency/overhead, even if negligible) and "occupying less memory ... thus preserving memory" repeats the same point twice. Consider substituting your actual measured overhead (e.g., "with negligible latency overhead") and trimming "preserving memory and".
3. *Wordiness:* "...that leverages the use of encryption algorithms to ensure the protection of exchanged MAVLink messages..." is grammatically fine as kept, though "...that encrypts exchanged MAVLink messages..." says the same thing more directly if you want to tighten word count later.
