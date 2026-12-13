---
title: From random steps to a bell curve
description: "The mathematics behind this site's Galton-inspired animation: binomial choices, the normal approximation, and a lightweight Canvas implementation."
---

The characters falling behind this site take a sequence of independent left-or-right steps. Their paths are inspired by a Galton board. Here is why those choices produce a binomial distribution, why that distribution can resemble a bell curve, and how the animation implements the idea.

## Why the count of right turns is binomial

At each step, a character moves either left or right, independently of earlier steps. Both outcomes have probability one half. Let <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><msub><mi>B</mi><mi>i</mi></msub></math> be 1 for a right turn and 0 for a left turn. After <em>n</em> steps, the number of right turns is:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>R</mi><mo>=</mo><munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><msub><mi>B</mi><mi>i</mi></msub><mo>∼</mo><mi>Binomial</mi><mo>(</mo><mi>n</mi><mo>,</mo><mfrac><mn>1</mn><mn>2</mn></mfrac><mo>)</mo></mrow></math></div>

Exactly <em>k</em> right turns can occur in <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo>(</mo><mfrac linethickness="0"><mi>n</mi><mi>k</mi></mfrac><mo>)</mo></mrow></math> different orders. Every specific sequence has probability <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><msup><mrow><mo>(</mo><mfrac><mn>1</mn><mn>2</mn></mfrac><mo>)</mo></mrow><mi>n</mi></msup></math>. Thus:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>P</mi><mo>(</mo><mi>R</mi><mo>=</mo><mi>k</mi><mo>)</mo><mo>=</mo><mfrac><mrow><mi>n</mi><mo>!</mo></mrow><mrow><mi>k</mi><mo>!</mo><mo>(</mo><mi>n</mi><mo>−</mo><mi>k</mi><mo>)</mo><mo>!</mo></mrow></mfrac><msup><mrow><mo>(</mo><mfrac><mn>1</mn><mn>2</mn></mfrac><mo>)</mo></mrow><mi>n</mi></msup></mrow></math></div>

Middle outcomes have many more possible sequences than extreme ones. With 12 steps, there are 924 orders with six right turns, but only one order with twelve right turns.

## Why the shape approaches a normal curve

The central limit theorem applies to sums of independent, identically distributed variables with finite variance. For a binomial count with right-turn probability <em>p</em>, the mean is <em>np</em> and the variance is <em>np(1−p)</em>. Standardizing the count gives:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>Z</mi><mo>=</mo><mfrac><mrow><mi>R</mi><mo>−</mo><mi>n</mi><mi>p</mi></mrow><msqrt><mrow><mi>n</mi><mi>p</mi><mo>(</mo><mn>1</mn><mo>−</mo><mi>p</mi><mo>)</mo></mrow></msqrt></mfrac><mo>→</mo><mi>N</mi><mo>(</mo><mn>0</mn><mo>,</mo><mn>1</mn><mo>)</mo></mrow></math></div>

The convergence holds as <em>n</em> grows while <em>p</em> stays strictly between zero and one. For this symmetric animation, <em>p = 1/2</em>, so the mean is <em>n/2</em> and the variance is <em>n/4</em>. A finite binomial distribution remains discrete; a continuous normal curve is an approximation, not an exact replacement.

More steps and more characters do different things. More steps improve the normal approximation after standardization. More characters make the observed column frequencies closer to their theoretical binomial probabilities. Here the number of steps stays at 12, so the visible shape is a changing approximation rather than a mathematically smooth normal curve.

## From decisions to horizontal position

If a right turn adds a horizontal step of length <em>s</em> and a left turn subtracts it, the final position is:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>X</mi><mo>=</mo><msub><mi>X</mi><mn>0</mn></msub><mo>+</mo><mi>s</mi><mo>(</mo><mn>2</mn><mi>R</mi><mo>−</mo><mi>n</mi><mo>)</mo></mrow></math></div>

The starting point is chosen within a narrow 12-pixel band around the viewport center. The horizontal step is the smaller of 6.5% of the viewport width and 52 pixels. This tiny variation prevents characters from following exactly the same path; it does not create the bell shape. The independent left-or-right decisions do that.

## How the animation draws the result

For each character, JavaScript precomputes twelve decisions. A <em>smoothstep</em> interpolation softens the movement between successive horizontal positions without changing the probabilities. During flight, a character tilts up to about ten degrees each way; it lands upright. Its size stays fixed.

On landing, the final position maps to an invisible column, spaced 26 pixels from its neighbors. A new character aims for the first available row above those already in that column. This avoids a jump from the floor onto an earlier character. During the last 15% of its flight, it also moves gently toward the center of its landing cell.

Because central outcomes are more likely, central columns usually receive more characters. The animation does not draw a ready-made normal curve. Landed characters stay faintly visible for about 140 seconds, then fade over roughly 100 to 130 seconds while new ones arrive. Capacity limits keep the cluster sparse: up to 72 landed characters and six rows on desktop, or 32 characters and four rows on mobile. A full column rejects new landings, so the visible distribution is not an exact statistical histogram.

## Implementation and resource use

All characters share one two-dimensional Canvas in `assets/ambient.js`; there is no DOM element per character and no animation library. Rendering is capped at 24 frames per second, while movement depends on elapsed time rather than frame count. The Canvas pixel ratio is capped at 1.5, and mobile uses fewer characters. The animation pauses when its tab or Canvas is not visible and stays off when `prefers-reduced-motion` is enabled. The Canvas neither receives focus nor intercepts clicks.

The site consists of separate HTML pages. To keep the falling characters and the low bell-shaped cluster continuous between page changes, the animation saves its state to `sessionStorage` for the current tab and restores it on the next page. If the browser blocks or clears that storage, the animation starts again.
