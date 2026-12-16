# Principles of Digital Communications (COM-302)

Implementation and theoretical analysis for the EPFL COM-302 (*Principles of Digital Communications*, Spring 2024) project. The system transmits 40-character ASCII messages over a black-box dual-branch AWGN channel simulator under strict sample-count and signal-energy budgets using rate-1/10 convolutional coding, BPSK modulation, and Viterbi decoding.

## Repository Structure

| File | Description |
| --- | --- |
| `client.py` | CLI client that encodes a message via `transmitter_receiver.py`, enforces sample and energy constraints, exchanges waveforms with the channel server over TCP, saves the received signal, and runs decoding and error evaluation. |
| `transmitter_receiver.py` | Core transmitter (`transmitter`), receiver (`receiver`), character error counter (`compare_messages`), and experimental variable-rate coding prototypes (`generate_polynomials`, `transmitter_generate`, `receiver_generate`). |
| `channel_helper.py` | Binary TCP packet framing (`send_msg`, `recv_msg`, `recv_bytes`) for transferring NumPy arrays with 4-byte headers. |
| `PDC_report.pdf` | Theoretical report (May 2024) covering probability bounds, MAP detection, bipolar orthogonal signaling exponents, and dual-branch blind detection. |
| `input.txt` | Sample transmitted waveform (2,490 real-valued BPSK samples, total energy `40,960`). |
| `output.txt` | Sample channel output waveform (4,980 real-valued samples containing both the signal-plus-noise and pure-noise halves). |

## System Architecture

### Channel Model and Constraints

- **Sample limit:** `N_sample <= 500,000` real-valued floating-point samples.
- **Energy limit:** `sum(|x_i|^2) <= 40,960`.
- **Dual-branch output:** For an `n`-sample input vector `c`, the black-box channel returns a `2n`-sample vector concatenating `(c + Z, Z_tilde)` or `(Z_tilde, c + Z)` at random, where `Z` and `Z_tilde` are independent zero-mean AWGN vectors.

### Transmitter (`transmitter_receiver.py`)

1. **Source coding:** Maps each character in the 64-symbol alphabet (`a-z`, `A-Z`, `0-9`, space, `.`) to a fixed 6-bit binary word. A 40-character message produces `240` information bits.
2. **Convolutional encoding:** Applies a rate-`1/10` convolutional code (`commpy.channelcoding.conv_encode`) with memory `9` and octal generator polynomials:
   `[0o557, 0o663, 0o715, 0o747, 0o561, 0o673, 0o745, 0o577, 0o765, 0o751]`.
   Including `9` trellis termination bits, this yields `(240 + 9) * 10 = 2,490` coded bits.
3. **Modulation and normalization:** Maps coded bits to antipodal BPSK (`1 -> +1`, `0 -> -1`), scales the vector to exact energy `40,960` (`±4.055835` per sample), and writes one sample per line to `input.txt`.

### Receiver (`transmitter_receiver.py`)

1. **Active-branch detection:** Reads `output.txt`, splits the `2n` samples into two equal halves, and selects the half with the larger L1 norm (`sum(|y|)`) as the signal-bearing branch.
2. **Demodulation:** Rescales the selected half and performs hard-decision BPSK slicing (`value > 0 -> 1`, else `0`).
3. **Viterbi decoding:** Decodes the `2,490` hard bits using the matching rate-`1/10`, memory-`9` trellis (`viterbi_decode`, traceback depth `tb_depth=50`), converts 6-bit blocks back to characters, and truncates to 40 characters.
4. **Verification:** `compare_messages(reference, decoded)` asserts both strings have length 40 and prints the count of differing characters.

### Experimental Prototypes

`transmitter_receiver.py` also includes `generate_polynomials`, `transmitter_generate`, and `receiver_generate`, which test parameterized rate-`1/k` codes (`k = 10`, memory `k - 1`, `tb_depth = 5k`, energy budget `40,000`) with randomly generated polynomials.

### Wire Protocol (`channel_helper.py` and `client.py`)

Messages are framed over TCP (`AF_INET`, `SOCK_STREAM`) as:

```text
[ 4-byte big-endian uint32 length ][ 4-byte ASCII header ][ numpy .npy byte payload ]
```

- **Client request header:** `b'0dUS'` (`b'0'` data opcode + 3-byte client version `b'dUS'`).
- **Server response headers:**
  - `b'0...'` — Channel output waveform (saved to `--output_file`).
  - `b'1...'` — Rate-limit error payload.
  - `b'2...'` — Outdated client version error payload.

## Theoretical Report (`PDC_report.pdf`)

The accompanying report derives four analytical results underpinning the system design:

- **Problem 1:** Establishes the two-sided bound `(1 - 1/e) * min{1, s} <= P(union_i E_i) <= min{1, s}` for independent events with `s = sum_i P(E_i)`.
- **Problem 2:** Derives the bit-wise MAP detector in AWGN, exact and union-bound message error probabilities for `k`-bit transmissions, and SNR thresholds meeting a target error probability `alpha`.
- **Problem 3:** Analyzes a threshold decoder for bipolar orthogonal signaling (`±sqrt(E) * e_j`), proves vanishing error probability as `k -> inf` whenever `E_b / sigma^2 > 2 ln(2)`, derives an explicit exponential bound, and evaluates block-length thresholds and error probabilities for `A in {4, 6, 8, 10, 12}`.
- **Problem 4:** Compares joint vs. marginal MAP detection on the dual-branch AWGN channel with unknown active branch, showing that joint estimation is asymptotically equivalent to a genie-aided receiver with branch side information when `E_b / sigma^2 > 4 ln(2)`.

## Requirements

- Python 3
- `numpy`
- `scikit-commpy`

```bash
pip install numpy scikit-commpy
```

## Usage

### End-to-End Transmission via Channel Server

```bash
python3 client.py \
  --input_file=input.txt \
  --output_file=output.txt \
  --srv_hostname=<SERVER_HOSTNAME> \
  --srv_port=<SERVER_PORT>
```

### Offline Decoding of an Existing Channel Output

To decode the bundled `output.txt` locally without contacting a server:

```bash
python3 -c "import transmitter_receiver as tr; print(tr.receiver())"
```

### Configuration Notes

- `transmitter()` and `receiver()` read and write `input.txt` and `output.txt` relative to the current working directory; pass `--input_file=input.txt` and `--output_file=output.txt` when running `client.py` from the repository root.
- The 40-character test message is defined inline in `client.py` (`i = 'aB1cD2eF3gH4iJ5kL6mN7oP8qR9sT0uV wX.yZ0g'`). Any replacement message must be exactly 40 characters long and restricted to the 64-character alphabet defined in `transmitter_receiver.py`.

## Authors and Attribution

- **Project Team:** Ilyas Hawazine, Liess Gröli, Adrien Ait Lalim, Quentin Chappuis (EPFL, May 2024).
- **Transmitter and Receiver:** Liess Gröli.
- **Black-Box Channel Client and Network Helpers:** Sepand Kashani, Adway Girish (EPFL COM-302).
