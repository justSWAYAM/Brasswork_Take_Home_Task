# WebGL Techniques

## Core Rendering Principles

- **Single Pass Philosophy**: One canvas and one render pass per scene beats multiple DOM layers. This reduces from 50ms p95 frames (DOM plus SVG filters) to 16.8ms (single shader approach).

- **Context Management**:
  - Android Chrome maintains ~8 WebGL contexts per page, silently dropping oldest when exceeded
  - Mount heavy WebGL pieces only near viewport using IntersectionObserver with `rootMargin: 50%`
  - Compile shaders one at a time from a queue (~50ms apart) to avoid main thread blocking
  - Reveal WebGL content after first painted frame (two requestAnimationFrame callbacks)
  - Always call `WEBGL_lose_context.loseContext()` when WebGL content leaves viewport
  - Handle `webglcontextlost` (call `preventDefault` to enable restoration) and `webglcontextrestored` in separate effects
  - Delay context release one task after cleanup to accommodate React Strict Mode re-runs

- **Render Loop Optimization**:
  - Request animation frames only while content is animating/interacting
  - Stop render loop when scene settles to idle state
  - Never blend or crossfade WebGL canvases with CSS (creates dark rows in Chrome)
  - Guard against zero-size canvases (0-width panes crash rendering)
  - Measure canvas fit against 3D scene stage, not viewport dimensions

## Shader Development Best Practices

- **Refraction First**: Default to pure refraction shaders over frosted/applied effects
  - Clear glass with sharp refraction beats measured frost (frost reads as "milky" and "plastic")
  - Use `refract()` through physically modeled bevels with index of refraction ~1/1.46

- **No False Coloration**:
  - Eliminate colored sheens and rainbow rim effects
  - Limit dispersion to hairline at rim only (never on text/contents)
  - Coloration breaks immersion and reads as artificial

- **Content Requirements**:
  - Glass needs meaningful backdrop: large saturated shapes + thin strong lines
  - Blank/grey backdrops make glass read as plastic pill, not liquid glass
  - Ensure sufficient depth and contrast behind refractive surfaces

## Bevel and Edge Techniques

- **Wide Smooth Bevels**:
  - Target ~25px bevel width through physical refraction for liquid feel
  - Narrow rim bands over frost do NOT create liquid sensation
  - Wide bevels allow light to bend naturally through material

- **Icon Handling in Glass**:
  - Icons stay as original artwork, edge-to-edge within glass
  - Fine rim preserves icon integrity while allowing refraction
  - Bend "energy" (hover + press + velocity) activates and settles back to exact artwork
  - Always-on thick bevels read as plastic wrappers, not liquid glass

## Shape Operations

- **Boolean Operations**:
  - When glass shapes merge/split (tab bar search circle), use smooth-min union
  - Blend radius should shrink as shapes separate
  - Bulge, neck, pinch, and round effects emerge naturally from physics-based union

- **Menu Animations**:
  - Menus grow from tapped button, carrying content inside expanding shape
  - Animate from measured silhouettes using monotone cubic curves
  - Monotone cubic prevents artificial overshoot in menu transitions
  - Crossfade interruptions over ~140ms into nearest timeline position

## Video Textures
- **Video Texture Setup**:
  ```javascript
  const video = document.createElement('video');
  video.src = 'path/to/video.mp4';
  video.loop = true;
  video.muted = true; // Required for autoplay in most browsers
  video.playsInline = true; // Important for mobile
  
  const texture = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, texture);
  
  // Set texture parameters
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  
  // Upload initial frame (can be a placeholder or first frame)
  gl.texImage2D(
    gl.TEXTURE_2D,
    0,
    gl.RGBA,
    gl.RGBA,
    gl.UNSIGNED_BYTE,
    video
  );
  
  // Update texture each frame when video is playing
  function updateVideoTexture() {
    if (video.readyState >= video.HAVE_CURRENT_DATA) {
      gl.bindTexture(gl.TEXTURE_2D, texture);
      gl.texSubImage2D(
        gl.TEXTURE_2D,
        0,
        0,
        0,
        gl.RGBA,
        gl.UNSIGNED_BYTE,
        video
      );
    }
    requestAnimationFrame(updateVideoTexture);
  }
  
  // Start playing when user interacts (required for autoplay policies)
  const startVideo = () => {
    video.play().catch(e => console.log('Video play failed:', e));
    // Remove listener after first interaction
    document.removeEventListener('pointerdown', startVideo);
    updateVideoTexture(); // Start updating texture
  };
  document.addEventListener('pointerdown', startVideo);
  ```
- **Shader Usage**:
  ```glsl
  // In fragment shader
  uniform sampler2D uVideoTexture;
  varying vec2 vUV;
  
  void main() {
    vec4 videoColor = texture2D(uVideoTexture, vUV);
    // Use videoColor in your shading calculations
    gl_FragColor = videoColor;
  }
  ```
- **Performance Considerations**:
  - Use compressed video formats (WebM, MP4 with H.264)
  - Consider resolution scaling based on device capabilities
  - Dispose of video textures when no longer needed: `gl.deleteTexture(texture);`
  - Use `video.currentTime` to synchronize shader effects with video playback
  - For multiple videos, consider using video textures in a texture atlas
  - Update video textures only when new frames are available (check `video.readyState`)
- **Interactive Video**:
  - Use video textures on clickable 3D objects or surfaces
  - Synchronize playback speed with interaction progress (scrubbing)
  - Use `video.playbackRate` for slow-motion or fast-forward effects
  - Consider using multiple video textures for different angles or states

## WebGL Context Hygiene Checklist

[] Single canvas per scene
[] One render pass per frame
[] Context limits respected (IntersectionObserver mounting)
[] Shader compilation queued (50ms intervals)
[] First paint reveal (2x rAF)
[] Context loss handled (loseContext on leave)
[] Context restored (preventDefault on lost, restore on restored)
[] Release delayed (1 task after cleanup)
[] Render loop conditional (only when animating)
[] Zero-size canvas guarded
[] Stage-relative measurement (not viewport)
[] No CSS/WebGL blending/crossfading
[] Refraction offset sign correctness verified