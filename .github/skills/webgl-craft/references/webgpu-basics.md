# WebGPU Basics for Interface Craft

## Migration from WebGL to WebGPU

### Key Architectural Differences
- **Explicit vs Implicit**: WebGPU makes pipeline state explicit (WebGL hid much state)
- **Resource Binding**: WebGPU uses bind groups (more flexible than WebGL attribute/uniform locations)
- **Command Encoding**: WebGPU separates command creation from submission
- **Shader Language**: WGSL vs GLSL (more modern, explicit memory controls)
- **Async Pipeline Creation**: WebGPU promises vs WebGL synchronous (mostly)

### Performance Advantages
- **Reduced Driver Overhead**: More predictable performance characteristics
- **Better Multi-threading**: Command encoding can happen off main thread
- **Explicit Control**: Less guesswork about when work happens on GPU
- **Modern Features**: Direct access to newer GPU capabilities

## Core Concepts

### Device and Adapter
```javascript
// Request GPU adapter
const adapter = await navigator.gpu.requestAdapter();
// Request GPU device
const device = await adapter.requestDevice();

// Handle device loss
device.lost.then(() => {
  console.log('GPU device lost');
  // Attempt recovery or show error
});
```

### Queue and Command Buffers
- **GPUQueue**: Submit command buffers for execution
- **GPUCommandBuffer**: Contains encoded commands (created from GPUCommandEncoder)
- **Double/Triple Buffering**: Common technique to avoid stalls
- **Submission Fences**: For synchronizing CPU/GPU work

### Bind Groups and Layouts
- **GPUBindGroupLayout**: Defines binding structure (like descriptor set layout)
- **GPUBindGroup**: Actual resource bindings (like descriptor set)
- **Pipeline Layout**: Combines bind group layouts for pipeline
- **Dynamic Offsets**: For uniform buffers with multiple values

### Pipeline States
- **Render Pipeline**: For rasterization (vertex + fragment shaders)
- **Compute Pipeline**: For general purpose GPU computing
- **Immutable After Creation**: Cannot change pipeline state after creation
- **Creation Cost**: Relatively expensive - reuse pipelines

## Resource Management

### Buffers
- **GPUBuffer**: Raw binary data (vertex buffers, index buffers, uniform buffers)
- **Usage Flags**: 
  - `GPUBufferUsage.VERTEX` | `GPUBufferUsage.INDEX` | `GPUBufferUsage.UNIFORM` | `GPUBufferUsage.STORAGE` | `GPUBufferUsage.COPY_SRC` | `GPUBufferUsage.COPY_DST` | `GPUBufferUsage.MAP_READ` | `GPUBufferUsage.MAP_WRITE`
- **Mapping**: 
  ```javascript
  // To write to buffer
  await buffer.mapAsync(GPUMapMode.WRITE);
  const array = buffer.getMappedRange();
  // ... fill data ...
  buffer.unmap();
  
  // To read from buffer
  await buffer.mapAsync(GPUMapMode.READ);
  const array = buffer.getMappedRange();
  // ... read data ...
  buffer.unmap();
  ```

### Textures
- **GPUTexture**: Image data (2D, 3D, cube arrays)
- **Texture Views**: Subsets or reinterpretations of textures
- **Samplers**: Define how textures are filtered and wrapped
- **Usage Flags**:
  - `GPUTextureUsage.TEXTURE_BINDING` | `GPUTextureUsage.STORAGE_BINDING` | `GPUTextureUsage.RENDER_ATTACHMENT` | `GPUTextureUsage.COPY_SRC` | `GPUTextureUsage.COPY_DST`

### External Textures
- **Import Video Frames**: 
  ```javascript
  const externalTexture = device.importExternalTexture({
    source: videoElement
  });
  ```
- **Use Cases**: Camera input, video playback effects, screen sharing

## Shaders in WGSL

### Basic Structure
```wgsl
struct VertexInput {
  @location(0) position: vec3<f32>;
  @location(1) normal: vec3<f32>;
  @location(2) uv: vec2<f32>;
};

struct VertexOutput {
  @builtin(position) position: vec4<f32>;
  @location(0) fragUV: vec2<f32>;
  @location(1) fragNormal: vec3<f32>;
};

@vertex
fn vertexMain(input: VertexInput) -> VertexOutput {
  var output: VertexOutput;
  output.position = vec4<f32>(input.position, 1.0);
  output.fragUV = input.uv;
  output.fragNormal = input.normal;
  return output;
}

@fragment
fn fragmentMain(
  @location(0) fragUV: vec2<f32>,
  @location(1) fragNormal: vec3<f32>
) -> @location(0) vec4<f32> {
  return vec4<f32>(0.8, 0.2, 0.7, 1.0);
}
```

### Memory Layout
- **Explicit Alignment**: `alignas` attribute for controlling layout
- **Array Striding**: Explicit control over array memory layout
- **Struct Padding**: Manual control vs automatic (packed vs std140/std430)
- **Storage Buffers**: Read/write buffers with explicit access controls

### Special Features
- **Texture Sampling**: Explicit sample() vs sampleLevel() vs sampleCompare()
- **Storage Texture Access**: Load/store operations with appropriate formats
- **Atomic Operations**: For counter buffers and synchronization
- **Workgroup Memory**: For compute shader shared memory
- **Barriers**: Memory and execution ordering controls

## Render Passes and Attachments

### Render Pass Configuration
```javascript
const renderPass = encoder.beginRenderPass({
  colorAttachments: [{
    view: context.getCurrentTexture().createView(),
    clearValue: {r: 0.1, g: 0.1, b: 0.1, a: 1.0},
    loadOp: 'clear',
    storeOp: 'store'
  }],
  depthStencilAttachment: {
    view: depthTexture.createView(),
    depthClearValue: 1.0,
    depthLoadOp: 'clear',
    depthStoreOp: 'store'
  }
});

// ... render commands ...

renderPass.end();
```

### Multisample Anti-Aliasing (MSAA)
- **Sample Count**: Typically 4x for good quality/performance balance
- **Resolve Pass**: Needed to resolve MSAA to single-sample texture
- **Performance**: Higher sample counts improve quality but cost performance

### Render Targets
- **Offscreen Rendering**: Render to textures for post-processing
- **Multiple Render Targets**: Simultaneous output to multiple textures
- **Depth-Only Passes**: For shadow maps or depth prepass

## Compute Shaders

### Dispatch Model
```javascript
const computePass = encoder.beginComputePass();
computePass.setPipeline(computePipeline);
computePass.setBindGroup(0, myBindGroup);
computePass.dispatchWorkgroups(
  Math.ceil(textureWidth / workgroupSizeX),
  Math.ceil(textureHeight / workgroupSizeY),
  1
);
computePass.end();
```

### Common Use Cases
- **Post-Processing**: Blour, blur, tone mapping, ambient occlusion
- **Simulation**: Particle systems, fluid simulation, boids
- **Image Processing**: Convolution, morphological operations, feature detection
- **Data Preparation**: Mesh generation, LOD creation, frustum culling

### Workgroup Organization
- **Size Limits**: Typically 256 or 1024 invocations per workgroup
- **Shared Memory**: Explicitly allocated workgroup memory (`workgroup` attribute)
- **Barriers**: `workgroupBarrier()` for shared memory synchronization
- **Subgroup Operations**: For warp/wavefront level operations (where supported)

## Interface-Specific Patterns

### Liquid Glass Refraction
- **Multi-Pass Approach**:
  1. Render scene to offscreen texture (refraction background)
  2. Render glass geometry with refraction shader sampling background
  3. Apply Fresnel term for edge enhancement
  4. Composite with scene using appropriate blending
- **Shader Techniques**:
  - Refraction vector calculation from normal and view direction
  - Distortion based on glass thickness and IOR
  - Chromatic aberration as subtle offset per color channel
- **Performance**: 
  - Low-resolution refraction buffer for performance
  - Temporal reprojection for stable refraction
  - Checkerboard rendering for urgent cases

### Glass Distortion Effects
- **Normal Map Distortion**: Sample normal map to perturb UVs
- **Refraction-Based**: Physical simulation of light bending
- **Chromatic Separation**: Slightly different refraction per RGB channel
- **Animated Distortion**: Time-based noise for "living glass" effect

### Post-Processing for Interface
- **Bloom**: Extract bright areas, blur, additive blend
- **Tone Mapping**: ACES or Reinhard for proper exposure
- **Color Grading**: LUTs or mathematical adjustments for mood
- **Sharpening**: Subtle enhancement for crisp UI elements
- **Anti-Aliasing**: TAA or FXSA for smoothing edges

## Validation Checklist

### Setup and Configuration
[] Proper adapter/device request with fallback handling
[] Device lost handling implemented
[] Queue submission pattern established
[] Command buffer reuse strategy
[] Appropriate texture/buffer usage flags
[] Correct bind group layout definitions

### Resource Management
[] Buffer mapping/unmapping done correctly
[] Texture views created as needed
[] Samplers configured for intended use (filtering, wrapping)
[] External textures handled when needed
[] Resources disposed when no longer needed

### Shader Development
[] WGSL syntax correct and validated
[] Memory layout explicitly controlled where needed
[] Proper attribute locations matching pipeline
[] Correct storage/texture access qualifiers
[] Workgroup size computed correctly for dispatch

### Rendering Pipeline
[] Render pass configuration matches attachments
[] Clear values set appropriately
[] Load/store operations correct
[] MSAA resolve implemented when used
[] Multiple render targets handled correctly

### Compute Shaders
[] Dispatch dimensions calculated correctly
[] Workgroup size appropriate for algorithm
[] Shared memory usage within limits
[] Barriers placed correctly for synchronization
[] Atomic operations used where needed

### Interface Patterns
[] Refraction background rendered appropriately
[] Glass shaders use correct sampling techniques
[] Chromatic aberration subtle and purposeful
[] Post-processing chain in logical order
[] Performance budget maintained for target devices