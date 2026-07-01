# Lab 09 — Cross-Device: Phone-Class Inference

## Objective

Take the same weights across a device boundary and watch the bandwidth ledger re-price itself. This is the lab that speaks PrismML's strategy — the edge — in first person.

> **Hardware gate:** the whitepaper's iPhone rows come from an iPhone 17 Pro Max (A19 Pro, 12 GB). On older devices, run Bonsai **1.7B** (274 MB MLX) instead of 8B, or execute this lab as a paper exercise against [WP] Tables 3, 11, 12 and Appendix D.2. Do not skip the exercise; skip only the build.

## Reading

* [IE] §3.5 Local Inference (desktop, mobile)
* [WP] Table 3 (iPhone/Samsung rows and their footnotes), Table 4, Appendix D.2 (how they measured phone energy)

## Steps

### 1. Build the iOS runtime

Build the example app from `PrismML-Eng/mlx-swift` in Xcode, target your device, load the largest Bonsai that fits.

### 2. Measure tok/s

Same ~250-token prompt, 250 output tokens (matching [WP] D.1's mobile protocol). Record decode tok/s.

### 3. Re-run the ledger

Look up your phone's LPDDR bandwidth (iPhone 11: ~34 GB/s LPDDR4X; recent Pros: ~60–77 GB/s LPDDR5/5X). Divide by model bytes. Compare prediction to measurement — the same one-line model from Lab 07 transfers across devices, which is the proof it is a model and not a coincidence.

### 4. Read the footnotes like a strategist

Table 3's footnotes are the strategy: FP16 8B *does not fit* on the iPhone at all (baseline had to be 4-bit); even 4-bit didn't fit on the Samsung. 1-bit is not "faster" on phones — it is the difference between existing and not existing on the device. That reframe is the CTO-facing pitch.

### 5. Energy, honestly

Note [WP] D.2's candor: iPhone energy is *estimated* from battery drain and Xcode Power Profiler, not hardware-metered. Being able to say precisely what a vendor's numbers do and do not claim is what makes your technical word worth something.

## Verify

Tokens stream on the phone (or your paper exercise reproduces Table 3's iPhone rows from bandwidth first principles), and your ledger prediction is the right order of magnitude.

## Say it out loud

"On a phone the constraint set changes: bandwidth drops to tens of GB/s and memory capacity becomes a hard wall — an FP16 8B model doesn't fit at all, so 1-bit isn't an optimization there, it is admission. My Lab 07 ledger, re-run with phone bandwidth, predicts phone decode speed to first order. Same physics, smaller pipe."
