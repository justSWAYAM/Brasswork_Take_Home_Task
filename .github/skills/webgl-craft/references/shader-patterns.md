# Shader Patterns for 3D Interface Craft

## Fundamental Shader Concepts

### Lighting Models
- **Physically Based Rendering (PBR)**: 
  - Metalness/Roughness workflow
  - Specular/Glossiness workflow (less common)
  - Energy conservation principles
  - Fresnel equations for reflectance
  - Microfacet theory (GGX, Beckmann distributions)
- **Lighting Types**: 
  - Directional lights (sun, distant light)
  - Point lights (omnidirectional, radius falloff)
  - Spot lights (directed cone with inner/outer angles)
  - Area lights (soft shadows, realistic falloff)
  - Ambient/hemisphere lighting (sky light, ground bounce)
- **Shadow Techniques**: 
  - Percentage-Closer Filtering (PCF)
  - Variance Shadow Maps (VSM)
  - Moment Shadow Maps (MSM)
  - Contact Hardening Shadows (contact shadows)
  - Soft shadow techniques (percentage-closer, exponential)
- **Lighting Optimizations**: 
  - Spherical harmonics for indirect lighting
  - Lightmaps for static lighting
  - Light probes for dynamic objects
  - Vertex lighting for simple scenes
  - Baked ambient occlusion

### Material Properties
- **Base Color**: Albedo/diffuse color
- **Metalness**: 0.0 (dielectric) to 1.0 (metal)
- **Roughness**: 0.0 (smooth) to 1.0 (rough)
- **Normal Map**: Tangent space normals for surface detail
- **Height/Displacement Map**: Vertex displacement for parallax
- **Ambient Occlusion Map**: Contact shadowing
- **Emissive Map**: Self-illumination
- **Opacity/Alpha Map**: Transparency masking
- **Refraction Index**: For transparent materials
- **Clearcoat**: Additional clear layer (car paint, etc.)
- **Anisotropy**: Directional roughness (brushed metal, hair)

### Texturing Techniques
- **UV Mapping**: 
  - Planar, cylindrical, spherical, box projections
  - Manual UV unwrapping for complex models
  - UDIM system for multiple texture tiles
  - UV normalization (0-1 range)
  - Tileable vs edge-to-edge textures
- **Texture Filtering**: 
  - Nearest (point sampling)
  - Bilinear (linear interpolation)
  - Trilinear (mipmap blending)
  - Anisotropic (angle-dependent filtering)
  - Mipmap selection strategies
- **Texture Addressing**: 
  - Repeat (tiling)
  - Mirrored repeat
  - Clamp to edge
  - Clamp to border
  - Texture arrays and 3D textures
- **Procedural Texturing**: 
  - Noise functions (Perlin, Simplex, Worley)
  - Mathematical patterns (checker, rings, waves)
  - Cellular noise (Voronoi)
  - Fractional Brownian Motion (fBM)
  - Turbulence and multifractals
  - Texture atlases and sprite sheets

## Common Shader Patterns

### Vertex Shader Patterns
- **Standard Transformation**: 
  ```glsl
  // Standard vertex transformation
  #version 300 es
  in vec3 aPosition;
  in vec3 aNormal;
  in vec2 aUV;
  
  uniform mat4 uModelViewProjection;
  uniform mat4 uModelView;
  uniform mat3 uNormalMatrix;
  
  out vec3 vNormal;
  out vec2 vUV;
  
  void main() {
    gl_Position = uModelViewProjection * vec4(aPosition, 1.0);
    vNormal = normalize(uNormalMatrix * aNormal);
    vUV = aUV;
  }
  ```
- **Skinning/Vertex Animation**: 
  - Matrix palette skinning
  - Dual quaternion skinning (less prone to collapse)
  - Blend shape targets (morph targets)
  - Procedural animation (waves, vegetation)
- **Geometry Transformation**: 
  - Extrusion along normals
  - Wave displacement (sinusoidal, gerstner)
  - Spherical/radial transformations
  - Twist, taper, bend deformations

### Fragment Shader Patterns
- **Basic Lighting**: 
  ```glsl
  // Basic PBR lighting
  #version 300 es
  precision highp float;
  
  in vec3 vNormal;
  in vec2 vUV;
  in vec3 vViewPosition;
  
  uniform sampler2D uBaseColorMap;
  uniform sampler2D uNormalMap;
  uniform sampler2D uMetallicMap;
  uniform sampler2D uRoughnessMap;
  uniform vec3 uCameraPosition;
  uniform vec3 uLightColor;
  uniform vec3 uLightDirection;
  
  out vec4 fragColor;
  
  void main() {
    vec3 baseColor = texture(uBaseColorMap, vUV).rgb;
    vec3 normal = normalize(texture(uNormalMap, vUV).rgb * 2.0 - 1.0);
    float metallic = texture(uMetallicMap, vUV).r;
    float roughness = texture(uRoughnessMap, vUV).r;
    
    // Normalize vectors
    vec3 viewDir = normalize(uCameraPosition - vViewPosition);
    vec3 lightDir = normalize(-uLightDirection);
    
    // PBR calculations
    vec3 N = normalize(vNormal);
    vec3 L = normalize(lightDir);
    vec3 V = normalize(viewDir);
    vec3 H = normalize(L + V);
    
    // Fresnel (Schlick approximation)
    vec3 F0 = vec3(0.04);
    F0 = mix(F0, baseColor, metallic);
    float F = pow(1.0 - dot(H, V), 5.0);
    vec3 fresnel = F0 + (1.0 - F0) * F;
    
    // Geometry (Smith-Schlick-GGX)
    float NdotL = max(dot(N, L), 0.0);
    float NdotV = max(dot(N, V), 0.0);
    float GGX_Roughness = roughness * roughness;
    
    float GGX_N = NdotL * sqrt(GGX_Roughness + (1.0 - GGX_Roughness) * NdotL * NdotL);
    float GGX_V = NdotV * sqrt(GGX_Roughness + (1.0 - GGX_Roughness) * NdotV * NdotV);
    float geometry = GGX_N * GGX_V;
    
    // Distribution (GGX)
    float alpha = GGX_Roughness;
    float alpha2 = alpha * alpha;
    float NdotH = max(dot(N, H), 0.0);
    float denom = NdotH * NdotH * (alpha2 - 1.0) + 1.0;
    float distribution = alpha2 / (PI * denom * denom);
    
    // Specular
    vec3 specular = distribution * geometry * fresnel;
    
    // Diffuse
    vec3 kD = (1.0 - fresnel) * (1.0 - metallic);
    vec3 diffuse = kD * baseColor / PI;
    
    // Ambient occlusion (if available)
    float ao = 1.0; // would come from texture
    
    // Final color
    vec3 color = (diffuse + specular) * uLightColor * NdotL * ao;
    fragColor = vec4(color, 1.0);
  }
  ```
- **Normal Mapping**: 
  - Tangent space normal maps
  - Object space normal maps (less common)
  - Normal map reconstruction from height maps
  - Parallax occlusion mapping
  - Relief mapping
  - Steep parallax mapping
- **Refraction Effects**: 
  - Snell's law implementation
  - Fresnel equations for reflect/refract ratio
  - Chromatic aberration (separate RGB refraction)
  - Refraction through curved surfaces
  - Refraction with thickness (beer's law)
  - Refraction caustics (advanced)
- **Procedural Effects**: 
  - Noise-based textures and displacements
  - Mathematical pattern generation
  - Animated materials (flowing liquids, energy)
  - Time-based color cycling
  - Procedural gradients and masks
  - Distance-based effects (fog, glow)
- **Post-Processing Effects**: 
  - Blur (gaussian, box, bilateral)
  - Edge detection (sobel, prewitt, laplacian)
  - Color grading (lift, gamma, gain)
  - Tone mapping (aces, reinhard, filmic)
  - Chromatic aberration
  - Vignetting
  - Film grain
  - Motion blur (velocity-based)

## Interface-Specific Shader Patterns

### UI Element Shaders
- **Button Shader**: 
  - Press: scale + color darkening
  - Hover: emissive boost or color shift
  - Disabled: desaturation + darkening
  - Focus: outline or glow effect
  - Loading: animated progress or spinner
- **Slider/Scroller Shader**: 
  - Fill based on value
  - Thumb interaction response
  - Track interaction feedback
  - Disabled state visualization
- **Toggle/Switch Shader**: 
  - State-based color/emissive change
  - Animated transition between states
  - Thumb position interpolation
  - Interactive feedback during drag
- **Input Field Shader**: 
  - Focus: border glow or color change
  - Error: red outline or shake
  - Success: green checkmark animation
  - Disabled: dimmed appearance
  - Placeholder: reduced opacity text
- **Progress Bar Shader**: 
  - Fill based on progress percentage
  - Animated gradient or pattern
  - Buffering indicator (secondary bar)
  - Error state visualization
  - Success state celebration

### Glass and Transparency Shaders
- **Liquid Glass Refraction**: 
  ```glsl
  // Simplified liquid glass refraction
  #version 300 es
  precision highp float;
  
  in vec2 vUV;
  in vec3 vViewPosition;
  in vec3 vNormal;
  in vec3 vWorldPosition;
  
  uniform sampler2D uRefractionTexture;
  uniform sampler2D uDepthTexture;
  uniform mat4 uInvProjection;
  uniform vec3 uCameraPosition;
  uniform float uIOR; // Index of refraction (1/1.46 for glass)
  uniform float uTime;
  
  out vec4 fragColor;
  
  void main() {
    // Get view direction
    vec3 viewDir = normalize(uCameraPosition - vWorldPosition);
    
    // Get world normal
    vec3 worldNormal = normalize(vNormal);
    
    // Calculate refraction direction
    float eta = 1.0 / uIOR; // air to glass
    float cosi = clamp(dot(worldNormal, viewDir), -1.0, 1.0);
    float sint = eta * eta * (1.0 - cosi * cosi);
    
    if (sint >= 1.0) {
      // Total internal reflection
      vec3 reflectDir = reflect(viewDir, worldNormal);
      fragColor = texture(uRefractionTexture, vUV);
      return;
    }
    
    float cost = sqrt(1.0 - sint);
    vec3 refractDir = normalize(eta * viewDir - (eta * cosi - cost) * worldNormal);
    
    // Calculate refraction offset
    vec2 screenUV = vUV;
    vec2 refractionOffset = refractDir.xy * refractDir.z * 0.02; // scale factor
    vec2 refractedUV = screenUV + refractionOffset * uTime * 0.1; // animated
    
    // Sample refraction background
    vec4 refractionColor = texture(uRefractionTexture, refractedUV);
    
    // Apply Fresnel term
    float fresnel = pow(1.0 - max(dot(viewDir, worldNormal), 0.0), 5.0);
    vec3 baseColor = vec3(0.9, 0.9, 0.95); // nearly clear glass
    vec3 finalColor = mix(baseColor, refractionColor.rgb, fresnel);
    
    fragColor = vec4(finalColor, refractionColor.a);
  }
  ```
- **Fresnel Effects**: 
  - Edge highlighting based on viewing angle
  - Adjustable power and base reflectivity
  - Color tint for Fresnel reflections
  - Combined with normal mapping for detail
  - Used for outlines, glowing edges, dielectric interfaces
- **Thin Film Interference**: 
  - Rainbow effects from varying thickness
  - Wavelength-dependent interference
  - Angle and thickness dependent colors
  - Soap bubble, oil slick effects
  - Controlled via thickness maps
- **Subsurface Scattering**: 
  - Approximated via gradient or texture lookup
  - Simplified for real-time (diffuse profile)
  - Important for wax, jade, certain plastics
  - Radius-based falloff from lighting
  - Separate RGB scattering coefficients

### Interaction and Feedback Shaders
- **Hover Feedback**: 
  - Scale pulse (uniform scale oscillation)
  - Emissive boost or color shift
  - Outline or glow appearance
  - Normal map perturbation
  - Material property shifts (roughness, metalness)
- **Press Feedback**: 
  - Scale depression (0.97-0.99 range)
  - Color darkening or value reduction
  - Embedded shadow or ambient occlusion increase
  - Sound/haptic trigger point
  - Duration-based recovery
- **Selection Feedback**: 
  - Outline or border effect
  - Emissive or color change
  - Supplemental glyph or icon
  - Scale or pulse animation
  - Depth offset or extrusion
- **Drag Feedback**: 
  - Semi-transparent during drag
  - Motion blur or trail effect
  - Constraint visualization (axes, planes)
  - Snap target indication
  - Visual feedback for invalid operations
- **Loading/Progress Indicators**: 
  - Rotating or linear animation
  - Pulse or wave propagation
  - Gradient sweep or color cycle
  - Spiral or expanding shapes
  - Determinate vs indeterminate states
  - Error state visualization (shake, color change)

### Special Effect Shaders
- **Outline/Edge Detection**: 
  - Sobel operator in screen space
  - Prewitt or Laplacian alternatives
  - Based on depth or normal discontinuities
  - Post-process or object-space approach
  - Colorful outlines (toon shading)
  - Width and intensity controls
- **Glow/Bloom**: 
  - Extract bright parts (> threshold)
  - Gaussian blur (separable for efficiency)
  - Additive blend back to scene
  - Threshold and intensity controls
  - Color tint options
  - Quality vs performance trade-offs
- **Motion Blur**: 
  - Velocity buffer approach
  - Reprojection based method
  - Fractional velocity based
  - Shutter angle simulation
  - Object-based vs camera-based
  - Temporal accumulation
- **Chromatic Aberration**: 
  - Separate RGB channel offsets
  - Radial or uniform displacement
  - Amount and falloff controls
  - Lens distortion combination
  - Anisotropic aberration options
- **Screen Space Reflections (SSR)**: 
  - Raymarching in screen space
  - Step size and march count controls
  - Depth threshold for hit detection
  - Roughness-based reflection blur
  - Temporal stabilization
  - Performance considerations
- **Ambient Occlusion (SSAO)**: 
  - Hemisphere sampling approach
  - Depth-based occlusion
  - Radius and intensity controls
  - Bilateral blur for cleanup
  - Horizon-based alternatives (HBAO+)
  - Performance vs quality options

## Shader Development Best Practices

### Code Organization
- **Modular Approach**: 
  - Separate lighting, material, and effect functions
  - Include files for common operations (noise, math)
  - Function libraries for reuse
  - Clear interface definitions
- **Naming Conventions**: 
  - Descriptive uniform names (u_LightColor, u_Time)
  - Consistent attribute locations
  - Varying naming (v_Normal, v_UV)
  - Local variable clarity
  - Comment complex operations
- **Performance Considerations**: 
  - Minimize texture samples
  - Optimize mathematical operations
  - Consider instruction count
  - Profile on target hardware
  - Balance quality vs performance
- **Debugging Techniques**: 
  - Color coding intermediate values
  - Step-through via conditional compilation
  - Uniform visualization debug mode
  - Fallback to simpler shaders
  - Error checking and validation

### Cross-Platform Compatibility
- **GLSL Version**: 
  - #version 300 es for WebGL2/WebGPU baseline
  - Consider #version 100 fallback for WebGL1
  - Feature testing vs version checking
  - Extension checks when needed
- **Precision Handling**: 
  - Default precision statements
  - Explicit precision where needed
  - Test precision reduction impacts
  - Consider mediump for fragment shaders
- **Extension Usage**: 
  - Check extension support
  - Graceful fallbacks when unavailable
  - Consider core features vs extensions
  - Multi-path rendering when beneficial
- **WGSL Considerations**: 
  - Explicit memory layout controls
  - Workgroup size considerations
  - Subgroup operations (where supported)
  - Resource binding model differences
  - Atomic operation availability

### Validation and Testing
- **Visual Regression**: 
  - Reference images for comparison
  - Automated testing frameworks
  - Tolerance-based comparison (SSIM, PSNR)
  - Different lighting conditions
  - Various camera angles
- **Performance Testing**: 
  - Frame time measurement
  - Shader complexity analysis
  - Draw call and state change tracking
  - Memory usage monitoring
  - Battery life impact
- **Edge Case Testing**: 
  - Zero-length vectors
  - Division by zero protection
  - Texture coordinate wrapping
  - Extreme values (very large/small)
  - Missing texture handling
  - Out-of-bounds array access
- **Accessibility Testing**: 
  - Color blindness simulation
  - Contrast ratio verification
  - Motion sensitivity consideration
  - Screen reader compatibility
  - Reduced motion alternatives

## Validation Checklist

### Fundamental Concepts[]
[] Physically based rendering principles[]
[] Metalness/roughness workflow comprehension[]
[] Energy conservation understanding[]
[] Appropriate lighting model selection[]
[] Shadow technique selection[]
[] Material property implementation[]
[] Texturing fundamentals (UV, filtering, addressing)[]
[] Procedural texturing where appropriate[]
[] Standard vertex shader patterns[]
[] Skinning/vertex animation when needed[]
[] Geometry transformation patterns[]
[] Basic lighting implementation in fragment shader[]
[] Normal mapping implementation[]
[] Refraction effects implementation[]
[] Procedural effects generation[]
[] Post-processing effect implementation[]

### UI Element Shaders[]
[] Button shader with press/hover/focus states[]
[] Slider/scroller shader with value visualization[]
[] Toggle/switch shader with state transitions[]
[] Input field shader with focus/error states[]
[] Progress bar shader with percentage visualization[]
[] Loading indicator shader (determinate/indeterminate)[]
[] Interactive feedback shaders[]
[] State-based visual changes[]
[] Animated transitions between states[]
[] Disabled state visualization[]
[] Error state indication[]

### Glass and Transparency[]
[] Liquid glass refraction shader[]
[] Fresnel effect implementation[]
[] Thin film interference where appropriate[]
[] Subsurface scattering approximation[]
[] Edge highlighting and outlines[]
[] Glow and bloom effects[]
[] Motion blur implementation[]
[] Chromatic aberration effects[]
[] Screen space reflections (when used)[]
[] Ambient occlusion techniques[]
[] Transparency sorting considerations[]
[] Depth writing and testing[]
[] Blend state configuration[]
[] Alpha testing when needed[]
[] Order independent transparency (when required)[]

### Interaction Feedback[]
[] Hover feedback visualization[]
[] Press/activation feedback[]
[] Selection indication methods[]
[] Drag operation feedback[]
[] Constraint visualization[]
[] Loading/progress indication[]
[] Error and success feedback[]
[] State persistence through interaction[]
[] Feedback duration and timing[]
[] Subtle vs pronounced feedback balance[]
[] Accessibility of feedback mechanisms[]

### Shader Development[]
[] Modular and organized shader code[]
[] Consistent naming conventions[]
[] Performance-conscious implementation[]
[] Cross-platform compatibility considerations[]
[] Graceful fallbacks for missing features[]
[] Precision management[]
[] Extension usage checks[]
[] WGSL compatibility considerations[]
[] Debugging and visualization techniques[]
[] Visual regression testing approach[]
[] Performance measurement and tracking[]
[] Edge case handling[]
[] Accessibility validation[]
[] Browser/device testing[]
[] Memory leak prevention[]
[] Resource cleanup[]
[] Shader compilation error handling[]