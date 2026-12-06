# Sources and Credits

Everything from other people is paraphrased; read the originals, whose live demos and implementations are the point. Numbers marked "measured" in these references come from verified implementations and their recordings.

## Key Influences

### Emil Kowalski
- Writing: https://emilkowal.ski
  - [Great Animations](https://emilkowal.ski/ui/great-animations)
  - [Good vs Great Animations](https://emilkowal.ski/ui/good-vs-great-animations)
  - [You Don't Need Animations](https://emilkowal.ski/ui/you-dont-need-animations)
  - [7 Practical Animation Tips](https://emilkowal.ski/ui/7-practical-animation-tips)
  - [The Magic of Clip Path](https://emilkowal.ski/ui/the-magic-of-clip-path)
  - [CSS Transforms](https://emilkowal.ski/ui/css-transforms)
  - [Building a Toast Component](https://emilkowal.ski/ui/building-a-toast-component)
  - [Building a Drawer Component](https://emilkowal.ski/ui/building-a-drawer-component)
  - [Building a Hold to Delete Component](https://emilkowal.ski/ui/building-a-hold-to-delete-component)
  - [Train Your Judgement](https://emilkowal.ski/ui/train-your-judgement)
  - [Agents with Taste](https://emilkowal.ski/ui/agents-with-taste)
  - [Developing Taste](https://emilkowal.ski/ui/developing-taste)
  - [Friction as a Feature](https://emilkowal.ski/ui/friction-as-a-feature)
  - [Building an Animation Course](https://emilkowal.ski/ui/building-an-animation-course)
- His public skill: https://github.com/emilkowalski/skill
- Course: https://animations.dev (paid; not reproduced here)
- Libraries: Sonner (toasts), Vaul (drawer)

### Rauno Freiberg
- [Invisible Details of Interaction Design](https://rauno.me/craft/interaction-design)
- Craft index: https://rauno.me/craft
  - [Depth](https://rauno.me/craft/depth)
  - [Novelty](https://rauno.me/craft/novelty)
  - [Contrasting aesthetics](https://rauno.me/craft/contrasting-aesthetics)
  - [Crafting the Next.js website](https://rauno.me/craft/nextjs)
  - [The Vercel homepage](https://rauno.me/craft/vercel)
- Web Interface Guidelines: https://interfaces.rauno.me, https://vercel.com/design/guidelines
- Devouring Details: https://devouringdetails.com (paid chapters not read)
- [Design Engineering at Vercel](https://vercel.com/blog/design-engineering-at-vercel)

### Apple
- WWDC25 sessions:
  - [219 Meet Liquid Glass](https://developer.apple.com/videos/play/wwdc2025/219/)
  - [323 Build a SwiftUI app with the new design](https://developer.apple.com/videos/play/wwdc2025/323/)
  - [356 Get to know the new design system](https://developer.apple.com/videos/play/wwdc2025/356/)
- Human Interface Guidelines: https://developer.apple.com/design/human-interface-guidelines

### Three.js Community
- Official Documentation: https://threejs.org/docs/
- Examples: https://threejs.org/examples/
- GitHub Repository: https://github.com/mrdoob/three.js
- [Three.js Fundamentals](https://threejsfundamentals.org/)
- [Discover Three.js](https://discoverthreejs.com/)

### WebGPU Community
- WebGPU Specification: https://www.w3.org/TR/webgpu/
- WebGPU Samples: https://github.com/gpuweb/gpuweb/wiki/Samples
- [WebGPU Fundamentals](https://webgpufundamentals.org/)
- [Learn WebGPU](https://learnwebgl.brown37.net/)

### Notable Implementations and Studies
- [NVIDIA Omniverse](https://www.nvidia.com/omniverse/) - For USD and real-time collaboration techniques
- [Babylon.js](https://www.babylonjs.com/) - Alternative WebGL engine with PBR focus
- [PlayCanvas](https://playcanvas.com/) - Cloud-based WebGL engine
- [A-Frame](https://aframe.io/) - WebVR framework for building VR experiences
- [React Three Fiber](https://docs.pmnd.rs/react-three-fiber) - React renderer for Three.js
- [Drei](https://github.com/pmndrs/drei) - Useful helpers for React Three Fiber
- [@react-three/drei](https://github.com/pmndrs/drei) - Additional helpers

## Measurement Sources

### Motion and Timing References
- iOS 26 Human Interface Guidelines measurements from WWDC25 sessions
- Frame-by-frame analysis of interactions using high-speed recording (120fps+)
- Custom instrumentation for measuring animation curves and timing
- Comparative analysis between reference implementations and rebuilds

### Performance Benchmarks
- Device testing across iOS, Android, desktop browsers
- Frame time measurements using Chrome DevTools Performance tab
- Memory usage monitoring via Chrome DevTools Memory panel
- Battery impact assessment on mobile devices

### Interaction Studies
- User testing with diverse participant groups
- Accessibility evaluations with screen reader and alternative input testing
- Fitts's law validation for target sizing and spacing
- Gesture recognition accuracy testing

## Inspirational Projects and Sites

### Award-Winning WebGL Experiences
- [Awwwards WebGL Sites](https://www.awwwards.com/websites/webgl/)
- [CodePen WebGL Pens](https://codepen.io/collection/DwvaQg/)
- [Three.js Journey Examples](https://threejsjourney.com/)
- [WebGL Experiments](https://webglexperiments.com/)

### Notable 3D Interface Implementations
- [Figma](https://www.figma.com/) - Vector graphics editor with WebGL canvas
- [Spline](https://spline.design/) - 3D design tool in the browser
- [Vectary](https://www.vectary.com/) - Online 3D modeling
- [Sketchfab](https://sketchfab.com/) - 3D model viewer with AR/VR
- [Google Arts & Culture](https://artsandculture.google.com/) - Museum and artwork experiences

### Research Papers and Technical Reports
- Real-Time Rendering, 4th Edition (Tomas Akenine-Möller, Eric Haines, Naty Hoffman)
- Physically Based Rendering: From Theory to Implementation (Matt Pharr, Wenzel Jakob, Greg Humphreys)
- GPU Gems series (NVIDIA)
- SIGGRAPH proceedings for latest techniques
- ACM Transactions on Graphics (TOG)
- Journal of Computer Graphics Techniques (JCGT)

## Our Implementations (Measured Values)

### Liquid Glass Components
- Lens lift: 130ms critically damped (no overshoot)
- Expansion: 1.1-1.75× width + increased height
- Internal magnification: ~1.16× for text elements
- Settling: 230-330ms through frosted state
- Frosted transition: blurred intermediate state during descent

### Interaction Measurements
- Hover delay: 100ms intentional delay before hover animations
- Press feedback scale: 0.97 for standard elements, 0.94 for small icons
- Drag threshold: 4-6px minimum before initiating drag
- Momentum preservation: Velocity damping coefficient of 0.995 for natural feel

### Performance Benchmarks
- Target frame time: <16ms (60fps) for interactive experiences
- Post-processing budget: <3ms for mobile devices
- Memory target: <100MB texture memory on mobile, <500MB on desktop
- Draw call target: <100 for complex scenes, <50 for simple UIs

### Mathematical Constants
- Critical damping ratio: ζ = 1.0 for fastest approach without oscillation
- Spring stiffness/damping values as specified in motion mechanisms
- Easing function parameters matching Penner curve implementations
- Conversion factors between different unit systems (px, rem, vh/vw)

## Attribution and Usage Guidelines

All techniques, values, and implementations described in these references should be:
- Credited when directly inspired by or adapted from specific sources
- Verified through independent implementation and testing
- Adapted to specific project requirements rather than copied verbatim
- Shared back to the community when improvements are made

When implementing patterns from these references:
1. Read the original sources where possible
2. Measure and verify against reference implementations
3. Adapt techniques to your specific technical stack and requirements
4. Credit inspirations in documentation or comments
5. Consider sharing improvements or variations with the community