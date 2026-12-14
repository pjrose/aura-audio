# AFP-01 USB CDC v1 • integration candidate

[Schema](protocol-v1.schema.json) and [nine example lines](examples.ndjson) define this build. This is a proposed shared protocol. It does not assume an installed M5Stack implementation or a working XR18 service. The receiver handoff also sketches a 0–100 representation and different toggle names. Keep those conversions in the host adapter and freeze one contract before integration. Firmware v0.1.0 implements the panel spelling below.

## Wire contract

Use a USB-A to C data lead, full-speed CDC ACM, 115200 8N1 line coding, no flow control. Open by /dev/serial/by-id or udev with verified board serial, model and physical path. Reopen on hotplug and assert DTR. Configure raw mode, no echo or shell. Identify by handshake as well as CDC class. Raspberry Pi 2E8A:0009 is the Pico SDK standard CDC combination on this target. Compare SDK pico_stdio_usb/stdio_usb_descriptors.c and [allocation list](refs/USB-PID.md). Shared identity only, no vendor driver, no proprietary PID grant. Recheck terms for distribution. Serial comes from pico_get_unique_board_id_string, boot_id is a new random token, neither authenticates a peer.

One compact JSON object per LF. Optional terminal CR. At most 512 bytes excluding delimiter. Emit unescaped printable ASCII identifiers (a UTF-8 subset) and base-10 integer tokens. No exponents, nested host objects, duplicate or extra keys, stringified values, NaNs or escaped identifiers. These wire restrictions supplement JSON Schema, which sees decoded values. Only hello carries a list. Ignore invalid frames, drain an overrun through LF and resume. Sessions contain 1–32 letters, digits, underscore or hyphen. Sequences 1…2147483647, revisions 0…2147483647. Renew the session before exhaustion.

| Direction | Message | Behavior |
|---|---|---|
|Device → host|hello|Model, version, boot_id and capabilities. Repeat every second until welcomed.|
|Host → device|welcome|Fresh random session and heartbeat_ms 100…1000. Accept when awaiting handshake, exclude previous session. Flush old traffic before opening.|
|Host → device|state|Full confirmed snapshot immediately after welcome, on changes and at least once per heartbeat. Older revisions and wrong sessions discarded. Equal revisions refresh only with identical content.|
|Device → host|command|One unique increasing seq per session. volume_delta in signed 5,10,15,20 tenths, toggle_mute or toggle_standby without delta.|
|Host → device|ack|Echo seq with applied, rejected or unavailable plus rev. Track receipt only. An ACK never changes displayed state.|
|Both|ping, pong|Diagnostic request/echo, independent seq. A ping cannot renew a stale snapshot.|

State includes volume_db_x10 from −1200…120 or null, muted, standby and audio_active booleans, mixer online/offline/unknown, earc earc/arc/disconnected/negotiating/unknown, codec PCM/AC3/EAC3/DTS/TRUEHD/ATMOS/UNKNOWN. Channels 1…32 or null. Rate null or 32000, 44100, 48000, 88200, 96000, 176400, 192000 Hz. Report what is actually decoded. Negotiation without a stream has audio_active false. Unknown gain renders as two dashes. Supply accurate mixer reachability even during standby.

## State ownership and faults

1. The host maps logical master dB into all intended channels. Serialize changes from panel, CEC, web and external mixer updates. Reject stale transport, offline targets and unexpected sessions. Record the highest accepted sequence **before** applying any non-idempotent action. Reject repeats even when an ACK is lost. Permit gaps after congestion. Enforce the owner-approved ceiling, mute rules, max slew and source-independent readback. No source-selection command exists.
2. Emit applied only after verified readback. Publish a new state revision on change, before or after ACK. Report unavailable with an offline snapshot on lost mixer access. Never send guessed gain or codec. Do not replay uncertain commands after reconnect, wake the mixer by turning, or unmute on a gain change.
3. The panel waits for a full state before arming. It samples the new encoder/key baseline, rejects a held key until released and debounced, and drops pending input on loss, standby changes or mixer availability transitions. A 3 s lapse in valid snapshots invalidates the session even if pings arrive. Reset, suspend, unmount and DTR transitions clear the session. Require a fresh handshake after service restart. A host stuck in an old session must close the port and discard buffered traffic. USB endpoint packets already handed to the controller cannot be recalled. Expire sessions on host stalls and fence old messages there as well.
4. No retries or persistent volume. A 12 ms motion window has signed eighth-step remainder. Slow motion gives 16 dB/rev at 256 edges. Filtered speed thresholds are 160 and 360 counts/s, with a ceiling of 3×. Reverse motion clears speed history. Clamp messages to 2 dB and drop stalled windows of 30 ms or longer. Invalid quadrature increments a counter. Inspect panel.invalid and panel.lost by SWD. Short press on release requests mute when available, a 1.5 s hold requests standby once. Rotation while in standby cannot change gain. GP13 is reserved and has no v1 action.
5. SPI0 mode 0 at 2 MHz, 64-byte chunks, 8192 bytes per frame, start/end columns 0x1C…0x5B. Theoretical full payload time 32.768 ms plus overhead. Activity shifts pixels periodically, dims at 60 s, blanks at 5 min, standby blanks at 5 s. Confirmed gain, key and knob activity wake the connected UI. No inferred panel presence or readback on this write-only link. A display-only brownout may need a USB power cycle. Watchdog covers a stalled foreground loop. No routine flash writes.

## Simulator

From `hardware/AFP-01/` run the following, substituting a verified CDC port. The script accepts an initial state patch via --state and scheduled commands via --script. Interactive input uses one operation per line.

    python tools/mock_host.py COM7 --script firmware/tests/faults.txt
    state {"volume_db_x10":-280,"muted":false}
    state {"mixer":"offline","volume_db_x10":null}
    pause 5
    disconnect 4
    drop
    reverse
    malformed
    oversize
    quit

Pause suppresses replies. Disconnect also lowers DTR. Drop omits the next ACK, reverse toggles state-first order. Script times are seconds from opening the port. Mock maximum −10 dB is a test value. This simulator has no audio outputs, real gain law, rate policy or OSC client. Do not use it as the production service.

