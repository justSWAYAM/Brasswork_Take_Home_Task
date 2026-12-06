# Liquid Glass Techniques

## iOS 26 Liquid Glass Reference (from WWDC25 sessions 219, 323, 356)

### Rest State
- Solid white capsule appearance with faint shadow and hairline edge
- Glass effect only active during interaction or motion
- Settles back to solid state when at rest

### Touch Interaction Sequence
1. **Lens Lift** (130ms critically damped, no bounce):
   - Lens lifts vertically on touch initiation
   - Critically damped spring motion (ζ = 1.0)
   - No overshoot or bounce permitted

2. **Expansion Phase**:
   - Grows well past track boundaries (1.1-1.75× width)
   - Becomes taller than track container
   - Prepares for refraction activation

3. **Clarity Transition**:
   - Content inside magnifies (~1.16× for text)
   - Curved rim pulls in and squeezes adjacent content
   - Rim adopts color of underlying content (background bleed-through)
   - This is where true refraction occurs

4. **Travel Activation**:
   - Only after clarity does lateral movement begin
   - Movement: creeps → accelerates → arrives (no overshoot)
   - Contraction overlaps with arrival (no waiting)
   - Maintains liquid feel through continuous motion

### Settling Behavior
- Returns to solid state over 230-330ms
- Passes through frosted state during descent (blurred, not faded)
- Toggle interactions exhibit frosted transition on release
- Absolute prohibition on wobbling or glowing effects

## Hard Rules (Learned Through Rejection)

### Anti-Patterns to Avoid
- **Never fake glass with CSS**: `backdrop-filter: blur()`, gradients, inset shadows, or "glassmorphism" techniques
  - These only blur; real glass *bends* light/refraction
  - Must use WebGL fragment shader with `refract()` through bevel
  - Index of refraction target: approximately 1/1.46

- **Pure Refraction Default**:
  - Start with clear glass that bends sharp view
  - Measured frost should be avoided (reads as "milky"/"plastic")
  - Sharp refraction builds credibility and premium feel

- **Chromatic Aberration Limits**:
  - Dispersion limited to hairline effect at rim only
  - Zero dispersion on text/content elements
  - Rainbow effects break immersion and readability

- **Backdrop Requirements**:
  - Glass requires substantive content behind it
  - Large areas of saturated color + thin strong lines essential
  - Blank or grey backgrounds cause plastic appearance
  - Test with varied backdrops to ensure authenticity

### Bevel and Rim Specifications
- **Wide Smooth Bevel**: ~25px width through physical refraction
  - Creates liquid sensation through light bending
  - Narrow frost-rim bands do NOT produce liquid feel
  - Bevel must be continuous and physically modeled

- **Icon Preservation in Glass**:
  - Icons retain original artwork integrity (edge to edge)
  - Fine rim preserves icon while allowing refraction
  - Bend activates with interaction energy (hover+press+speed)
  - Settles back precisely to original icon artwork
  - Permanent thick bevel reads as plastic wrapper, not liquid

### Shape Operations
- **Boolean Operations**: Use smooth-min union for merging/splitting glass
  - Blend radius dynamically decreases as shapes separate
  - Natural bulge, neck, pinch, round effects emerge
  - Avoid hard boolean operations that create artifacts

- **Menu Transitions**:
  - Menus expand from activation point (button tap)
  - Content remains inside expanding shape throughout
  - Animate via measured silhouettes with monotone cubic
  - Monotone cubic prevents artificial overshoot
  - Interrupted transitions crossfade in ~140ms to nearest point

## Implementation Checklist

### Physics-Based Requirements
[] Critically damped lens lift (130ms, ζ=1.0, no bounce)
[] Expansion to 1.1-1.75× width + extra height
[] Internal magnification (~1.16× for text)
[] Rim pulls in/squeezes adjacent content
[] Rim color adoption from background
[] Movement only after clarity achieved
[] Creep→accelerate→arrive motion profile
[] Contraction overlaps arrival
[] Settling over 230-330ms through frosted state
[] No wobble, glow, or bounce permitted

### Technical Implementation
[] WebGL fragment shader with `refract()` function
[] Physical bevel modeling (~25px width)
[] Index of refraction ~1/1.46
[] Zero CSS-based glass simulation
[] Adequate backdrop (saturated + thin lines)
[] Icon preservation (edge-to-edge artwork)
[] Energy-based bend activation (hover+press+speed)
[] Precise icon settling to original state
[] Smooth-min union for shape operations
[] Monotone cubic for menu/transitions
[] 140ms crossfade for interrupted transitions

### Validation Tests
[] Rest state: solid white capsule with hairline edge
[] Touch initiation: clean 130ms lift (verify critical damping)
[] Expansion: proper sizing beyond track boundaries
[] Clarity: text magnification and rim effects
[] Movement: only after clarity, proper motion profile
[] Settling: 230-330ms with frosted transition
[] Icon integrity: preserved through all states
[] Backdrop dependency: fails appropriately on blank backgrounds
[] Performance: maintained 60fps during interactions