# NESDR Mini receiver lab

Ubuntu 22.04.5 LTS, GNU Radio 3.10.1.1. All four flowgraphs are receive-only.

## Launch and controls

Check out the repository into `~/SDR` so the capture paths match this setup.

Run a flowgraph from GNU Radio Companion with **F6**. Stop it with **F7** or close its receiver window before running another flowgraph or hardware diagnostic. Several diagrams can be open in GRC while one graph owns the dongle.

```bash
~/SDR/launch-grc                                      # FM broadcast
~/SDR/launch-grc ~/SDR/01_spectrum_analyzer.grc
~/SDR/launch-grc ~/SDR/02_fm_broadcast_receiver.grc
~/SDR/launch-grc ~/SDR/03_vhf_receiver.grc
~/SDR/launch-grc ~/SDR/04_uhf_monitor.grc
```

| Flowgraph | Runtime controls | Defaults |
|---|---|---|
| `01_spectrum_analyzer.grc` | Tune, RF gain, sample rate | 100.1 MHz, 28 dB, 2.4 MS/s |
| `02_fm_broadcast_receiver.grc` | Tune 88–150 MHz, RF gain, volume | 105.7 MHz, 19.7 dB |
| `03_vhf_receiver.grc` | Tune 130–174 MHz, RF gain, channel bandwidth, squelch, volume, IQ and WAV recording | 145 MHz, 28 dB, 12.5 kHz |
| `04_uhf_monitor.grc` | Tune 400–500 MHz, RF gain, channel bandwidth, squelch, volume, IQ recording | 435 MHz, 28 dB, 12.5 kHz |

Enter the frequency in MHz in the **Tune** control. All four graphs tune in 1 kHz steps. The FM broadcast graph uses wideband FM throughout its tuning range. Use the VHF receiver for narrowband FM signals within its 130–174 MHz range. Change **RF gain** to manage overload and noise. The tuner rounds requested gain to a supported step. **Volume** controls playback; its setting does not alter the VHF WAV file. VHF and UHF **Channel bandwidth** sets the nominal two-sided channel width in kHz. Lower **Squelch** to open the audio on weaker signals. Its threshold is relative to normalized IQ power and is uncalibrated.

Set the analyzer’s **Sample rate** from its menu. For a receiver with fixed decimation, stop the graph and edit the rate and decimation variables together in GRC. Keep the FM discriminator at 240 kS/s and the narrowband discriminator at 96 kS/s when changing hardware rates, or redesign the filters and decimators for the new rates. All audio paths must deliver 48 kS/s to the 48 kHz sinks. Save the `.grc` file to keep edited defaults. GRC generates a Python runner when you execute the editable flowgraph.

The launcher keeps GNU Radio on Jammy’s NumPy 1.21.5 because a user-site NumPy 2.2.6 shadows it in a plain launch. It also selects GNU Radio’s ALSA backend for the `pulse` audio device. PulseAudio routes the mono 48 kHz stream to the system’s current speakers or headphones.

To start FM playback directly, run `~/SDR/sdr_fm_broadcast_receiver.py`. It compiles the current FM flowgraph in a temporary directory and launches it with the same NumPy and audio settings. When switching to direct playback, stop any running flowgraph first. If Companion has an older copy of the FM diagram open, reopen its tab before running it there.

## Signal paths

- **Analyzer.** `hardware_rx` sends complex float IQ at the selected sample rate directly to the real-time FFT, the waterfall and the I/Q time display. The spectrum and waterfall axes follow the hardware center and sample rate.
- **Broadcast FM.** The hardware tunes 250 kHz above the station to separate the station from the tuner’s DC spur. The translating low-pass filter shifts the station to baseband and decimates 2.4 MS/s by 10 to 240 kS/s. GNU Radio’s mono WBFM block discriminates FM, filters and decimates by 5, and applies de-emphasis. A 15 kHz low-pass suppresses the stereo pilot before volume control and 48 kHz playback. The RF spectrum and waterfall show absolute frequency coordinates centered at the hardware LO.
- **VHF and UHF.** The raw source supplies the RF spectrum, waterfall and IQ recorder at 2.4 MS/s. A broad anti-alias filter decimates by 5 to 480 kS/s. The adjustable channel filter decimates by 5 to 96 kS/s. The complex-power squelch emits zeros while closed to preserve timing. NBFM discrimination uses 2.5 kHz nominal deviation and a speech-band audio filter with 2× decimation to 48 kS/s and de-emphasis. VHF records the demodulated mono audio before the speaker volume control.

## IQ and WAV recording

1. Open VHF or UHF, start the flowgraph and set the desired tuning and gain. Start with enough disk space for 19.2 MB/s of raw IQ, about 1.15 GB per minute.
2. Set **IQ recording** to **Record**. On VHF, **Audio recording** independently enables a 48 kHz mono PCM16 WAV. Both controls start in **Off**.
3. Set the controls back to **Off**, then stop the flowgraph to close and flush the files in `~/SDR/recordings`. A run creates a unique timestamped file per configured recorder, including empty files when recording remains off. Restart the flowgraph for a new file. Toggling within a run appends samples to the same file, with a time gap between sections.
4. Note the center frequency, sample rate, RF gain, bandwidth, and capture time separately. Keep the tuning fixed during a capture you intend to replay as one continuous channel.

Raw `.cf32` stores headerless, interleaved little-endian float32 I then Q, eight bytes per complex sample. The receiver graphs record before channel filtering or squelch. For timed replay in GRC, use a **File Source** with **Output Type = Complex**, then a **Throttle** at the recorded sample rate, then the desired display or channelizer. Disconnect the hardware source, use the capture’s center frequency for display labels, and disable recording branches or give them separate output paths. Open the `.wav` in a normal audio player.

## Hardware and installed packages

`lsusb` detected `0bda:2838`, Realtek RTL2838 DVB-T, on a 480 Mb/s USB connection. `rtl_test`, SoapySDR and Osmocom identified the RTL2832U-family dongle with serial `00000001` and Rafael Micro **R820T** tuner. Soapy reports one RX channel, zero TX channels and an RF tuning range of 24–1764 MHz.

| Ubuntu package | Installed version |
|---|---|
| `gnuradio` (includes GRC and GNU Radio Python bindings) | `3.10.1.1-2` |
| `rtl-sdr`, `librtlsdr0` | `0.6.0-4` |
| `gr-osmosdr` | `0.2.3-5build2` |
| `soapysdr-tools`, `python3-soapysdr` | `0.8.1-2build1` |
| `soapysdr-module-rtlsdr`, `soapysdr0.8-module-rtlsdr` | `0.3.2-1` |
| `python3-numpy` | `1:1.21.5-1ubuntu22.04.1` |
| `python3-pyqt5`, `python3-yaml` | `5.15.6+dfsg-1ubuntu3`, `5.4.1-1ubuntu1` |

The conflicting `dvb_usb_rtl28xxu` driver was detached from this dongle’s interface and unloaded. `/etc/modprobe.d/nesdr-rtl-sdr.conf` blacklists that module for future automatic loading. Ubuntu’s installed `/lib/udev/rules.d/60-librtlsdr0.rules` was reloaded and applied to the dongle. Its device node is writable through `plugdev`, which already includes the desktop user. No custom udev rule is required.

Tuner gain steps reported by `rtl_test` (dB):

```text
0.0 0.9 1.4 2.7 3.7 7.7 8.7 12.5 14.4 15.7 16.6 19.7 20.7 22.9
25.4 28.0 29.7 32.8 33.8 36.4 37.2 38.6 40.2 42.1 43.4 43.9 44.5 48.0 49.6
```

SoapySDR advertises 0.25, 1.024, 1.536, 1.792, 1.92, 2.048, 2.16, 2.56, 2.88 and 3.2 MS/s. Its Python driver also streamed at 2.4 MS/s when set directly. GNU Radio 3.10.1.1’s Soapy block enforces the advertised list and rejects 2.4. The graphs use the Osmocom RTL-SDR source, which successfully streamed at the required 2.4 MS/s. The analyzer ran through 1.024, 1.92, 2.4 and 2.56 MS/s. Short checks establish basic operation; they do not establish sustained throughput at every rate.

## Verification results

- All four flowgraphs opened and validated in the desktop GRC editor. The FM graph was selected and started with GRC’s Run action.
- Ran `rtl_test` as the desktop user. Two 2.4 MS/s runs reported at least 28 bytes lost in 30 seconds and at least 24 bytes lost in 40 seconds. A 40-second 1.92 MS/s check reported at least 196 bytes lost. There were no matching USB errors in the accessible kernel journal for these checks. The short receive tests succeeded, with measurable sample loss and no established lossless rate.
- SoapySDR found and probed the device. Its Python bindings returned finite, varying I and Q samples across the FM scan. Osmocom streamed IQ independently through all four GRC graphs.
- The FM scan found the strongest broadcast at 105.7 MHz and detected its 19 kHz stereo pilot. The mono receiver produced program samples, and PulseAudio showed an unmuted 48 kHz mono stream to the default built-in audio sink. The test verified the software path and routing.
- The VHF and UHF recorders produced approximately 42 MB of finite IQ each. A GNU Radio File Source replayed the first 1,024 samples from each identically. The VHF WAV was readable as 48 kHz mono PCM16. These checks verify capture and replay, with no requirement for a live narrowband voice signal.

## LimeSDR and capstone integration

Each diagram’s only hardware block is `hardware_rx`. It publishes a single complex float32 stream at `samp_rate`. Filter, demodulator, display and recording blocks use that stream without vendor dependencies. For LimeSDR, install the appropriate host-side Soapy LMS7 module (`soapysdr-module-lms7` is available on Jammy), verify the board with `SoapySDRUtil --find=driver=lime`, then replace `hardware_rx` with a Soapy Lime or generic Soapy receive source using `driver=lime`. Reconnect the same outputs. Configure the board’s RX antenna, gains, bandwidth and clocking at the source. Match the existing `samp_rate` and tuning variable, or adjust the receive rate plan explicitly.

The UHF `channel_iq` output is unsquelched complex baseband at 96 kS/s, ten samples per bit at the 9.6 kbps target. A future GMSK or BPSK receiver can branch here into its own filtering, synchronization and symbol recovery. An AFSK receiver using FM as the outer modulation can branch into a discriminator and a modem-specific tone detector with its own filtering. Frame recovered bits with the chosen link framing before AX.25 or CSP packet handling. The current voice demodulator is independent of that branch. A future LimeSDR half-duplex design can keep receive, transmit and hardware mode coordination behind board-specific I/O, with the Raspberry Pi Zero running a headless signal path. Measure USB throughput and CPU load on the target; the current Qt plots and disk recorders are laptop tools.

The 9.6 kbps UHF rate, BER below `1e-5`, and VHF sensitivity of −115 dBm are capstone targets. This setup establishes receive functionality and software integration. Absolute RF power and receiver sensitivity require calibrated RF instrumentation. BER needs a known test sequence and a controlled link.

## Troubleshooting

- **Device busy or access denied.** Stop the active GRC flowgraph and close any SDR utilities. Check `lsusb -t` for a DVB claim and `ls -l /dev/bus/usb/BBB/DDD` for the actual bus/device from `lsusb`. Replug the dongle if permissions or binding were stale. A second program cannot stream while the USB interface is claimed.
- **USB streaming glitches.** With the flowgraph stopped, run `timeout --signal=INT 30s rtl_test -s 2400000`. Compare against `-s 1920000`, a direct USB port and no other high-load USB streaming. In the analyzer, try a lower sample rate. A startup `[R82XX] PLL not locked!` appeared on open during testing, followed by successful tuning and valid IQ. Investigate messages that persist after tuning.
- **Soapy does not find the device.** Check `SoapySDRUtil --find=driver=rtlsdr` and `SoapySDRUtil --probe=driver=rtlsdr` with other SDR applications stopped. Use an advertised rate in a GRC Soapy block.
- **No FM audio.** Tune to 105.7 MHz, raise playback volume gradually, check the antenna and confirm the correct device in Ubuntu’s Sound settings. `pactl list short sinks` lists available outputs. Aircraft and satellite signals may use modulation other than NFM.
- **GNU Radio fails at import.** Start with `~/SDR/launch-grc`. For terminal compilation use `env -u PYTHONPATH PYTHONNOUSERSITE=1 grcc -o /tmp ~/SDR/*.grc`.
