---
name: webgl-craft
description: Comprehensive guidance for building immersive 3D web interfaces using WebGL, WebGPU, Three.js, and liquid glass effects.
---

# WebGL Craft Skill

This skill provides comprehensive guidance for building immersive 3D web interfaces using WebGL, WebGPU, Three.js, and related technologies. It focuses on liquid glass effects, smooth scrolling, advanced graphics techniques, and audio-interactive video elements.

## Purpose

To help developers create high-performance, visually stunning 3D interfaces with:
- Physics-based liquid glass effects (inspired by iOS 26)
- Smooth, natural-feeling scroll interactions
- Advanced shader techniques and post-processing
- Audio-responsive and video-integrated experiences
- Optimized rendering for 60fps experiences

## Reference Library

This skill includes a curated set of reference documents in the `./references/` directory:

### Core Technology Guides
- [webgl-techniques.md](./references/webgl-techniques.md) - Fundamental WebGL rendering principles
- [webgpu-basics.md](./references/webgpu-basics.md) - Modern WebGPU API usage
- [threejs-patterns.md](./references/threejs-patterns.md) - Three.js specific patterns

### Specialized Effect Guides
- [liquid-glass.md](./references/liquid-glass.md) - iOS 26 Liquid Glass implementation
- [shader-patterns.md](./references/shader-patterns.md) - Common shader techniques
- [post-processing-effects.md](./references/post-processing-effects.md) - Screen-space effects
- [math-for-webgl.md](./references/math-for-webgl.md) - Mathematical foundations

### Interaction and Performance Guides
- [interactive-3d.md](./references/interactive-3d.md) - Principles for 3D interactions
- [smooth-scroll.md](./references/smooth-scroll.md) - Physics-based scrolling techniques
- [performance-optimization.md](./references/performance-optimization.md) - Optimization strategies

## Usage

When working on WebGL/3D interface projects, invoke this skill to:

1. **Get started**: Review the appropriate reference based on your technical stack
2. **Implement liquid glass**: Follow [liquid-glass.md] and [shader-patterns.md] for refraction
3. **Add interactions**: Consult [interactive-3d.md] for gizmos, selection, and feedback
4. **Optimize performance**: Apply [performance-optimization.md] throughout development
5. **Enhance with effects**: Use [post-processing-effects.md] for bloom, motion blur, etc.
6. **Handle audio/video**: Refer to specialized sections in references for media integration

## Key Techniques

### Liquid Glass Implementation
- Lens lift: 130ms critically damped transition
- Expansion: 1.1-1.75× width with height increase
- Internal magnification: ~1.16× for text
- Settling: 230-330ms through frosted state
- Refraction with proper IOR and Fresnel terms

### Smooth 3D Scrolling
- Physics-based momentum preservation
- Gesture-to-scroll with natural damping
- 3D-specific techniques for parallax and depth
- Velocity-based animations tied to scroll position

### Shader Development
- PBR workflows (metalness/roughness)
- Glass refraction with chromatic aberration
- UI element shaders (buttons, sliders, toggles)
- Post-processing (bloom, SSAO, color grading)
- Audio-reactive uniforms and textures

### Performance Optimization
- Draw call minimization (<100 complex, <50 simple)
- Memory targets (<100MB mobile, <500MB desktop)
- Frame budget: <16ms (60fps) target
- Post-processing budget: <3ms mobile
- Resource management and garbage collection

## Validation Checklist

When implementing features from this skill, verify:

- [ ] Liquid glass physics match measured values (timing, expansion)
- [ ] Scroll interactions feel natural with proper momentum
- [ ] Shaders compile without errors on target devices
- [ ] Frame rates maintain 60fps during interactions
- [ ] Audio/video elements sync correctly with visuals
- [ ] Accessibility considerations (reduced motion, contrast)
- [ ] Memory usage stays within budget
- [ ] Touch/pointer interactions have appropriate feedback

## Development Workflow

1. **Planning**: 
   - Define interaction requirements using [interactive-3d.md]
   - Plan scrolling behavior with [smooth-scroll.md]
   - Choose technical stack (WebGL/WebGPU/Three.js)

2. **Implementation**:
   - Set up rendering context ([webgl-techniques.md] or [webgpu-basics.md])
   - Implement core 3D scene ([threejs-patterns.md] if applicable)
   - Add liquid glass effects ([liquid-glass.md] + [shader-patterns.md])
   - Integrate interactions ([interactive-3d.md])
   - Implement smooth scrolling ([smooth-scroll.md])
   - Enhance with post-processing ([post-processing-effects.md])
   - Add audio/video reactivity as needed

3. **Optimization**:
   - Profile performance ([performance-optimization.md])
   - Optimize draw calls and state changes
   - Manage textures and buffers efficiently
   - Test on target devices

4. **Polish**:
   - Refine interaction feedback
   - Adjust glass parameters for desired feel
   - Verify audio/visual synchronization
   - Ensure accessibility compliance

## Credits

See [sources.md](./references/sources.md) for attributions to:
- Emil Kowalski (animation principles)
- Rauno Freiberg (interaction design)
- Apple (Liquid Glass specifications)
- Three.js and WebGPU communities
- Notable implementations and research papers

## Maintenance

These references represent accumulated knowledge from verified implementations. As web graphics technologies evolve:
- New WebGPU features may supplement WebGL techniques
- Emerging interaction patterns may enhance guidance
- Performance strategies may evolve with hardware advances
- Shader techniques will develop with new language features

Regularly consult the source materials referenced in each document for the latest developments.