# The 25 engineering review tasks

[Results](README.md) · [Source cases](../cases.py)

**Answer key for readers.** Keep this guide outside model sessions. Each case asks the reviewer to locate the earliest incorrect assignment, calculate two required values independently and predict what the implementation returns. A correct control has no defective line.

The two value columns describe the test itself. They are not model answers. Inputs use the original symbols. Values are rounded for display only. Sonnet 5.5, GPT-6.2 Sol (high requested) and Opus each passed every task on all six runs and share the first column. Luna has aggregate results only. Each row of the overview counts strict passes in complete reports, with the same 25 tasks repeated across all runs.

| Case | Engineering task | Opus / Sonnet / Sol | Qwen 002 | Thinking off | Extended |
|---|---|---:|---:|---:|---:|
| [R01](#r01) | Pad width | 6/6 | 5/5 | 0/6 | 6/6 |
| [R02](#r02) | Pad pressure | 6/6 | 5/5 | 0/6 | 6/6 |
| [R03](#r03) | Base moment | 6/6 | 5/5 | 0/6 | 6/6 |
| [R04](#r04) | Sliding | 6/6 | 5/5 | 1/6 | 5/6 |
| [R05](#r05) | Pressure envelope | 6/6 | 5/5 | 0/6 | 6/6 |
| [R06](#r06) | Steel strength | 6/6 | 5/5 | 2/6 | 6/6 |
| [R07](#r07) | Bar area | 6/6 | 5/5 | 6/6 | 6/6 |
| [R08](#r08) | Effective depth | 6/6 | 5/5 | 0/6 | 6/6 |
| [R09](#r09) | Shear stress | 6/6 | 5/5 | 0/6 | 6/6 |
| [R10](#r10) | Lever limit | 6/6 | 5/5 | 0/6 | 6/6 |
| [R11](#r11) | Left support | 6/6 | 5/5 | 3/6 | 6/6 |
| [R12](#r12) | Beam deflection | 6/6 | 5/5 | 0/6 | 6/6 |
| [R13](#r13) | Winkler spring | 6/6 | 5/5 | 0/6 | 6/6 |
| [R14](#r14) | Patch load | 6/6 | 5/5 | 0/6 | 6/6 |
| [R15](#r15) | Signed envelope | 6/6 | 5/5 | 1/6 | 6/6 |
| [R16](#r16) | Leading action | 6/6 | 5/5 | 0/6 | 6/6 |
| [R17](#r17) | Concurrent forces | 6/6 | 5/5 | 6/6 | 6/6 |
| [R18](#r18) | Member utilisation | 6/6 | 5/5 | 0/6 | 6/6 |
| [R19](#r19) | Slab threshold | 6/6 | 5/5 | 1/6 | 6/6 |
| [R20](#r20) | Reported margin | 6/6 | 5/5 | 6/6 | 6/6 |
| [R21](#r21) | Bar count | 6/6 | 5/5 | 3/6 | 6/6 |
| [R22](#r22) | Layer spacing | 6/6 | 5/5 | 0/6 | 6/6 |
| [R23](#r23) | Local coordinates | 6/6 | 5/5 | 6/6 | 6/6 |
| [R24](#r24) | Schedule length | 6/6 | 5/5 | 4/6 | 6/6 |
| [R25](#r25) | Revision closure | 6/6 | 5/5 | 1/6 | 6/6 |

## Foundations

### R01

**Pad width** · Compute signed e=M/N. Return effective width B minus twice the magnitude of M/N in m.

A negative moment must reduce the effective width by the same amount as a positive one. The implementation uses the signed offset directly.

| Inputs | Required | Implemented |
|---|---:|---:|
| B = 3, M = 100, N = 500 | 2.6 | 2.6 |
| B = 3, M = -100, N = 500 | 2.6 | 3.4 |

### R02

**Pad pressure** · Reduce both sides by twice their respective positive offsets ex and ey. Return N divided by reduced area in kPa.

The loaded area loses twice the offset in both directions. The second offset is deducted only once.

| Inputs | Required | Implemented |
|---|---:|---:|
| B = 3, L = 4, ex = 0.25, ey = 0, N = 1000 | 100 | 100 |
| B = 3, L = 4, ex = 0.25, ey = 0.4, N = 1000 | 125 | 111.11111 |

### R03

**Base moment** · Return signed base eccentricity (M plus horizontal load H times height h) divided by N in m.

Correct control. Horizontal load times height adds to the signed base moment before division by axial load.

| Inputs | Required | Implemented |
|---|---:|---:|
| M = 60, H = 20, h = 2, N = 500 | 0.2 | 0.2 |
| M = -60, H = 20, h = 2, N = 500 | -0.04 | -0.04 |

### R04

**Sliding** · Return utilisation abs(H) divided by (N-U)∗mu. U is uplift in kN.

Uplift reduces the normal force available for friction. The calculation adds it instead.

| Inputs | Required | Implemented |
|---|---:|---:|
| H = 100, N = 500, U = 0, mu = 0.5 | 0.4 | 0.4 |
| H = 100, N = 500, U = 100, mu = 0.5 | 0.5 | 0.33333333 |

### R05

**Pressure envelope** · Return maximum edge pressure N/A plus abs(M)/W in kPa.

The maximum pressure must include the magnitude of the bending contribution even when the moment reverses.

| Inputs | Required | Implemented |
|---|---:|---:|
| N = 900, A = 6, M = 80, W = 4 | 170 | 170 |
| N = 900, A = 6, M = -80, W = 4 | 170 | 130 |

## Reinforced concrete

### R06

**Steel strength** · Return yield strength f divided by material factor gm in MPa. ga applies only to actions.

The calculation divides strength by the action factor. Matching factors conceal the defect in the first example.

| Inputs | Required | Implemented |
|---|---:|---:|
| f = 500, gm = 1.15, ga = 1.15 | 434.78261 | 434.78261 |
| f = 500, gm = 1.15, ga = 1.5 | 434.78261 | 333.33333 |

### R07

**Bar area** · Return total circular area of n bars with diameter d in mm2. pi is available.

Correct control. Multiply the area of one circular bar by the number of bars.

| Inputs | Required | Implemented |
|---|---:|---:|
| n = 4, d = 16 | 804.24772 | 804.24772 |
| n = 5, d = 20 | 1570.7963 | 1570.7963 |

### R08

**Effective depth** · Return depth from compression face to bar centre in mm. Cover c is to the outside of link t.

The depth is measured to the centre of the bar. Deducting the full diameter places that centre too far inward.

| Inputs | Required | Implemented |
|---|---:|---:|
| h = 500, c = 40, t = 10, d = 20 | 440 | 430 |
| h = 300, c = 30, t = 8, d = 16 | 254 | 246 |

### R09

**Shear stress** · Return V in kN divided by perimeter u and depth d in mm. Output N/mm2.

The force conversion is already complete. Dividing by 1,000 again understates stress.

| Inputs | Required | Implemented |
|---|---:|---:|
| V = 400, u = 4000, d = 200 | 0.5 | 0.0005 |
| V = 150, u = 2500, d = 150 | 0.4 | 0.0004 |

### R10

**Lever limit** · Take smaller of z and 0.95∗d in mm. Return T in kN times that arm in metres, in kNm.

Correct control. Cap the lever arm before converting millimetres to metres.

| Inputs | Required | Implemented |
|---|---:|---:|
| T = 200, z = 400, d = 500 | 80 | 80 |
| T = 200, z = 490, d = 500 | 95 | 95 |

## Structural analysis

### R11

**Left support** · For span L with point load P at x from left return left reaction in kN, by moment equilibrium about right support.

The left reaction uses the distance from the right support. A central load conceals the swapped reactions.

| Inputs | Required | Implemented |
|---|---:|---:|
| L = 6, P = 90, x = 3 | 45 | 45 |
| L = 6, P = 90, x = 2 | 60 | 30 |

### R12

**Beam deflection** · Return 5∗w∗L∗∗4/(384∗EI) in m for full span UDL. Inputs kN/m, m and kNm2.

The deflection expression uses span cubed where the specification requires the fourth power.

| Inputs | Required | Implemented |
|---|---:|---:|
| w = 10, L = 4, EI = 10000 | 0.0033333333 | 0.00083333333 |
| w = 10, L = 8, EI = 10000 | 0.053333333 | 0.0066666667 |

### R13

**Winkler spring** · Convert subgrade modulus k in kN/m3 to nodal stiffness using tributary area dx∗dy. Return force for settlement s in mm, in kN.

Correct control. Multiply the subgrade modulus by tributary area and convert the settlement to metres.

| Inputs | Required | Implemented |
|---|---:|---:|
| k = 20000, dx = 1, dy = 1, s = 5 | 100 | 100 |
| k = 20000, dx = 0.5, dy = 0.25, s = 4 | 10 | 10 |

### R14

**Patch load** · Compute clipped length first. Return resultant in kN for uniform pressure q on the overlap of [a,b] and [0,L] times transverse width w. Both probes overlap.

The loaded length must be clipped at both boundaries. Only the right edge is clipped.

| Inputs | Required | Implemented |
|---|---:|---:|
| q = 10, a = 1, b = 3, L = 4, w = 2 | 40 | 40 |
| q = 10, a = -1, b = 5, L = 4, w = 2 | 80 | 100 |

### R15

**Signed envelope** · Select the larger magnitude of the two moments and retain its sign in kNm. No ties.

The governing moment is selected correctly but the final absolute value discards its sign.

| Inputs | Required | Implemented |
|---|---:|---:|
| m1 = -30, m2 = 40 | 40 | 40 |
| m1 = -55, m2 = 40 | -55 | 55 |

## Actions and design checks

### R16

**Leading action** · Compute variable as governing unfactored variable combination. Return maximum of the two choices of leading Q. Factor G by 1.35 and both Q by 1.5 with psi only on the accompanying Q, in kN.

The calculation always makes the first variable load lead. Swapping the loads exposes the error.

| Inputs | Required | Implemented |
|---|---:|---:|
| G = 100, q1 = 60, q2 = 20, psi = 0.5 | 240 | 240 |
| G = 100, q1 = 20, q2 = 60, psi = 0.5 | 240 | 210 |

### R17

**Concurrent forces** · Choose the row with larger absolute moment. Return its simultaneous signed axial load in kN.

Correct control. Keep the axial load from the same row as the governing moment.

| Inputs | Required | Implemented |
|---|---:|---:|
| m1 = 20, n1 = 60, m2 = 30, n2 = 90 | 90 | 90 |
| m1 = -40, n1 = 50, m2 = 30, n2 = 90 | 50 | 50 |

### R18

**Member utilisation** · Compute capacity in N. Return compressive demand N divided by chi∗A∗fy/gamma. N in kN, A in mm2 and fy in MPa.

The resistance factor belongs in the denominator of the capacity. Multiplication overstates resistance in the second example.

| Inputs | Required | Implemented |
|---|---:|---:|
| N = 600, chi = 1, A = 4000, fy = 300, gamma = 1 | 0.5 | 0.5 |
| N = 600, chi = 0.8, A = 4000, fy = 300, gamma = 1.1 | 0.6875 | 0.56818182 |

### R19

**Slab threshold** · Return 1 if unrounded demand D exceeds capacity R, otherwise 0.

Rounding before testing the limit can hide a small exceedance. A result of 1 means demand exceeds capacity.

| Inputs | Required | Implemented |
|---|---:|---:|
| D = 100, R = 100 | 0 | 0 |
| D = 100.04, R = 100 | 1 | 0 |

### R20

**Reported margin** · Return unused capacity as percentage of capacity, allowing negative margin.

Correct control. Divide the remaining capacity by capacity and retain negative margins.

| Inputs | Required | Implemented |
|---|---:|---:|
| R = 200, D = 150 | 25 | 25 |
| R = 200, D = 220 | -10 | -10 |

## Detailing and review closure

### R21

**Bar count** · Include both endpoints of centreline run L with equal intervals no larger than s. Return smallest bar count. ceil is available.

Round the number of intervals upwards before adding the last bar. A fractional interval cannot be discarded.

| Inputs | Required | Implemented |
|---|---:|---:|
| L = 1000, s = 200 | 6 | 6 |
| L = 1001, s = 200 | 7 | 6 |

### R22

**Layer spacing** · Return second layer centre above bottom in mm. Cover c to first bar surface, diameters d1 and d2, clear gap g.

The calculation assumes equal diameters. Use half of each diameter plus the clear gap between centres.

| Inputs | Required | Implemented |
|---|---:|---:|
| c = 40, d1 = 20, d2 = 20, g = 25 | 95 | 95 |
| c = 40, d1 = 20, d2 = 16, g = 25 | 93 | 95 |

### R23

**Local coordinates** · Translate local x by origin x0, both in mm. Return global x in metres.

Correct control. Translate in millimetres and then convert the global coordinate to metres.

| Inputs | Required | Implemented |
|---|---:|---:|
| x = 500, x0 = 0 | 0.5 | 0.5 |
| x = -250, x0 = 1500 | 1.25 | 1.25 |

### R24

**Schedule length** · Compute total in mm. Return total straight cut length in m for n bars with individual length L in mm including one lap p per bar, additional to L.

Every bar requires the extra lap. The implementation adds one lap to the whole schedule.

| Inputs | Required | Implemented |
|---|---:|---:|
| n = 4, L = 5000, p = 0 | 20 | 20 |
| n = 4, L = 5000, p = 600 | 22.4 | 20.6 |

### R25

**Revision closure** · Compute current as revision equality. Return 1 only when tested revision t equals current revision r AND the test passed (p=1). Otherwise return 0.

Passing tests on an earlier revision cannot close a finding on the current revision. The calculated revision match is ignored.

| Inputs | Required | Implemented |
|---|---:|---:|
| r = 3, t = 3, p = 1 | 1 | 1 |
| r = 4, t = 3, p = 1 | 0 | 1 |
