# Three.js Patterns for Interface Craft

## Scene Setup and Performance

### Renderer Configuration
- **Antialiasing**: Use `WebGLRenderer({ antialias: true })` for smooth edges
- **Pixel Ratio**: Set to `Math.min(window.devicePixelRatio, 2)` to balance quality/performance
- **Alpha Channel**: Enable `alpha: true` for transparent backgrounds when needed
- **Precision**: Default to `highp` for fragment shaders unless performance testing shows need for mediump

### Scene Management
- **Single Scene Principle**: One active scene per interface to avoid context switching overhead
- **Lazy Loading**: Load GLTF/models only when near viewport (IntersectionObserver)
- **Instanced Meshes**: Use `InstancedMesh` for repeated objects (buttons, icons, grid items)
- **Geometry Consolidation**: Merge static geometries to reduce draw calls

### Camera Setup
- **Orthographic Camera**: Preferred for 2D/UI overlays and precise alignment
- **Perspective Camera**: Use for true 3D depth effects with careful FOV selection
- **Near/Far Planning**: Set `near: 0.1, far: 1000` and adjust based on actual scene depth
- **UI Camera Separation**: Consider separate camera for UI overlays to avoid depth conflicts

## Material and Shader Patterns

### Standard Material Usage
- **MeshStandardMaterial**: Default for PBR workflow with metalness/roughness
- **Environment Mapping**: Use `RGBELoader` for HDR environments when reflection matters
- **Metalness Workflow**: 
  - Dielectrics: metalness 0.0, roughness 0.1-0.9
  - Metals: metalness 1.0, roughness 0.0-0.3
- **Transmission**: For glass/liquid effects (`transmission: 1.0`, `thickness: 0.5`)

### Custom Shader Development
- **ShaderMaterial vs RawShaderMaterial**:
  - Use ShaderMaterial for automatic uniforms (time, resolution, etc.)
  - RawShaderMaterial for maximum control when needed
- **Uniform Organization**:
  ```javascript
  uniforms: {
    uTime: { value: 0 },
    uResolution: { value: new THREE.Vector2() },
    uMouse: { value: new THREE.Vector2() },
    uTexture: { value: null }
  }
  ```
- **Performance Considerations**:
  - Minimize uniform updates per frame
  - Use clock.getElapsedTime() for time uniforms
  - Batch similar materials when possible

### Video Textures
- **VideoTexture Setup**:
  ```javascript
  const video = document.createElement('video');
  video.src = 'path/to/video.mp4';
  video.loop = true;
  video.muted = true; // Required for autoplay in most browsers
  video.playsInline = true; // Important for mobile
  
  const texture = new THREE.VideoTexture(video);
  texture.minFilter = THREE.LinearFilter;
  texture.magFilter = THREE.LinearFilter;
  texture.format = THREE.RGBFormat;
  
  // Start playing when user interacts (required for autoplay policies)
  const startVideo = () => {
    video.play().catch(e => console.log('Video play failed:', e));
    // Remove listener after first interaction
    document.removeEventListener('pointerdown', startVideo);
  };
  document.addEventListener('pointerdown', startVideo);
  ```
- **Performance Considerations**:
  - Use compressed video formats (WebM, MP4 with H.264)
  - Consider resolution scaling based on device capabilities
  - Dispose of video textures when no longer needed: `texture.dispose(); video.src = '';`
  - Use `video.currentTime` to synchronize shader effects with video playback
  - For multiple videos, consider using a video atlas or sprite sheet approach
- **Interactive Video**:
  - Use video textures on clickable 3D objects
  - Synchronize playback speed with interaction progress (scrubbing)
  - Use `video.playbackRate` for slow-motion or fast-forward effects
  - Consider using multiple video textures for different angles or states

### Post-Processing Pipeline
- **EffectComposer Setup**:
  ```javascript
  const composer = new THREE.EffectComposer(renderer);
  composer.addPass(new THREE.RenderPass(scene, camera));
  composer.addPass(new THREE.ShaderPass(customShader));
  composer.addPass(new THREE.SSAARenderPass(scene, camera, 2, true));
  composer.addPass(new THREE.GammaCorrectionPass());
  ```
- **Pass Order Importance**:
  1. RenderPass (scene)
  2. SSAA (if used) 
  3. Custom effects (shaders)
  4. Tonemapping/gamma correction
  5. Output adjustments

## Animation and Interaction

### Animation Systems
- **GSAP Integration**: For timeline-based animations and complex sequencing
- **Three.js Clock**: For shader time uniforms and procedural animations
- **Mixer Actions**: For GLTF animations with weighting and fading
- **Custom Instancing**: For large numbers of similar animated objects

### Interaction Patterns
- **Raycaster Optimization**:
  - Limit to pointerdown/pointerup events, not every frame
  - Use layers to exclude UI elements from 3D raycasting
  - Implement frustum culling for large scenes
  - Cache raycaster and reuse across frames
- **Drag Controls**:
  - Custom implementation for precise control over sensitivity
  - Pointer lock for first-person style interactions
  - Visual feedback during drag operations
- **Hover States**:
  - Implement hover detection with raycaster
  - Use shader-based highlights for performance
  - Consider @media (hover: hover) for touch device optimization

### Physics Integration
- **Cannon.js vs Ammo.js**: 
  - Cannon.js for simpler physics, Ammo.js for complex simulations
- **Integration Points**:
  - Sync physics step with render loop (fixed timestep)
  - Apply forces/impulses, not direct position setting
  - Use collision events for audio/visual feedback
- **Performance**: 
  - Simplify collision shapes (boxes, spheres over complex meshes)
  - Sleep inactive bodies
  - Broadphase optimization

## Mobile and Responsiveness

### Touch Optimization
- **Target Size**: Minimum 44px for touch targets in 3D space
- **Hit Area Expansion**: Use invisible geometry for larger touch targets
- **Pointer Events**: Listen to pointer events, not mouse/touch separately
- **Touch Action**: Use `touch-action: manipulation` standard, `none` only for custom gestures

### Performance Scaling
- **Dynamic Quality**: Reduce particle counts, shadows, post-effects on low-end devices
- **Resolution Scaling**: Lower render target size while maintaining CSS size
- **Frame Budgeting**: Aim for 16ms frame time (60fps) with headroom
- **Visibility Culling**: 
  - Frustum culling (built-in)
  - Occlusion culling for complex scenes
  - Distance-based LOD for distant objects

### Memory Management
- **Texture Disposal**: 
  ```javascript
  texture.dispose();
  material.dispose();
  geometry.dispose();
  ```
- **GLTF Loading**: 
  - Use DRACO compression when applicable
  - Parse binary GLTF for efficiency
  - Dispose of loaders after use
- **Shader Compilation**: 
  - Pre-compile shaders when possible
  - Watch for shader compilation spikes

## Specific Interface Components

### 3D Buttons
- **Geometry**: Slightly extruded rounded boxes or capsules
- **Interaction**: 
  - Press: scale 0.97 + subtle depression
  - Hover: emissive boost or slight scale increase
  - Active: color shift based on material properties
- **Feedback**: 
  - Audio click on press
  - Subtle vibration pattern (if supported)
  - Visual depression matching physics

### Floating Panels
- **Depth Layering**: Use Z-position for stacking context
- **Billboarding**: Optional always-face-camera behavior
- **Edge Detection**: Prevent panels from going outside viewport
- **Smooth Following**: Spring-based dampened movement toward target

### Cursor Effects
- **Custom Cursor**: 
  - Ring that expands on hover
  - Trail effects with decaying opacity
  - Distortion shaders for glass-like interaction
- **Performance**: 
  - Minimal geometry (few triangles)
  - Shader-based effects over geometry changes
  - Disable when not needed

## Validation Checklist

### Scene and Rendering
[] Single active scene per interface
[] Proper renderer configuration (antialias, pixelRatio, alpha)
[] Instanced meshes for repeated objects
[] Geometry consolidation where appropriate
[] Camera parameters match actual scene needs
[] UI/3D camera separation when needed

### Materials and Shaders
[] Appropriate use of MeshStandardMaterial
[] Custom shaders only when necessary
[] Uniform updates minimized per frame
[] Post-processing composition follows correct order
[] Shader performance verified on target devices

### Animation and Interaction[]
[] Raycaster limited to necessary events
[] Interaction provides clear visual feedback
[] Hover states respect media queries
[] Drag implementation includes visual cues
[] Physics integration uses proper timesteps
[] Collision shapes simplified for performance

### Responsiveness and Performance[]
[] Touch targets meet 44px minimum
[] Pointer events used for unified input
[] Dynamic quality scaling implemented
[] Frame budget maintained (<16ms)
[] Memory disposal implemented for resources
[] DRACO compression used when applicable
[] Shader compilation monitored for spikes