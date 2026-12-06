# Mathematics for WebGL and 3D Interfaces

## Linear Algebra Foundations

### Vectors
- **Vector Representation**: 
  - 2D: (x, y) for screen coordinates, UVs
  - 3D: (x, y, z) for positions, directions, normals
  - 4D: (x, y, z, w) for homogeneous coordinates
- **Operations**: 
  - Addition/Subtraction: component-wise
  - Scalar Multiplication: scale each component
  - Dot Product: a·b = ax*bx + ay*by + az*bz
  - Cross Product: a×b = (ay*bz - az*by, az*bx - ax*bz, ax*by - ay*bx)
  - Normalization: â = a/||a|| where ||a|| = √(ax² + ay² + az²)
  - Length/Magnitude: ||a|| = √(a·a)
  - Distance: ||a-b|| = √((ax-bx)² + (ay-by)² + (az-bz)²)

### Matrices
- **Matrix Representation**: 
  - 2x2: 2D transformations
  - 3x3: 3D rotations, scaling, normal transformations
  - 4x4: 3D transformations with translation (affine)
- **Operations**: 
  - Addition/Subtraction: element-wise
  - Scalar Multiplication: scale each element
  - Matrix Multiplication: (AB)ij = Σk Aik*Bkj
  - Transpose: ATij = Aji
  - Determinant: |A| for invertibility check
  - Inverse: A⁻¹ where AA⁻¹ = I
  - Adjugate: transpose of cofactor matrix
- **Special Matrices**: 
  - Identity: I (1s on diagonal, 0s elsewhere)
  - Scaling: S = [sx,0,0; 0,sy,0; 0,0,sz]
  - Rotation: Rx, Ry, Rz for axis rotations
  - Translation: T = [1,0,0,tx; 0,1,0,ty; 0,0,1,tz; 0,0,0,1]
  - Shear: off-diagonal elements for skew
  - Projection: perspective and orthographic matrices

### Coordinate Systems
- **Local/Model Space**: Object's own coordinate system
- **World Space**: Global scene coordinate system
- **View/Eye Space**: Camera coordinate system (camera at origin)
- **Clip Space**: Post-projection space (-1 to 1 in x,y, 0 to 1 or -1 to 1 in z)
- **Normalized Device Coordinates (NDC)**: Clip space after perspective divide
- **Window/Screen Space**: Pixel coordinates (0 to width, 0 to height)
- **Transformations**: 
  - Model: local → world
  - View: world → view
  - Projection: view → clip
  - Viewport: clip → window

## Geometry and Trigonometry

### Parametric Equations
- **Lines**: 
  - Vector form: P = P₀ + t*d where t ∈ ℝ
  - Parametric: x = x₀ + t*dx, y = y₀ + t*dy, z = z₀ + t*dz
  - Line segment: t ∈ [0,1]
- **Planes**: 
  - Point-normal form: n·(P-P₀) = 0
  - General form: Ax + By + Cz + D = 0
  - Three points: solve for coefficients
- **Spheres**: 
  - Center-radius: ||P-C|| = r
  - Parametric: angles θ, φ
- **Cylinders**: 
  - Axis-aligned: distance to axis = r
  - Parametric: height + angle
- **Cones**: 
  - Apex-based: linear radius change
  - Parametric: height + angle + radius function

### Intersection Tests
- **Point-in-Bounds**: 
  - AABB: check if point within min/max bounds
  - OBB: transform to local space, then AABB test
  - Sphere: distance to center ≤ radius
  - Triangle: barycentric coordinates or half-space tests
- **Ray-Object Intersections**: 
  - Ray-sphere: quadratic equation
  - Ray-AABB: slab method
  - Ray-triangle: Möller-Trumbore algorithm
  - Ray-plane: solve for t in P = P₀ + t*d
  - Ray-cylinder: quadratic + height check
- **Object-Object Intersections**: 
  - Sphere-sphere: distance ≤ r₁ + r₂
  - Sphere-AABB: closest point to sphere center
  - AABB-AABB: overlap on all axes
  - Triangle-triangle: separating axis theorem
  - GJK algorithm for convex shapes

### Transformations
- **Translation**: 
  - Add translation vector to position
  - Matrix: [1,0,0,tx; 0,1,0,ty; 0,0,1,tz; 0,0,0,1]
- **Scaling**: 
  - Multiply each component by scale factor
  - Matrix: [sx,0,0; 0,sy,0; 0,0,sz]
  - Negative scaling for reflection
- **Rotation**: 
  - Axis-angle: Rodrigues' rotation formula
  - Euler angles: sequence of axis rotations (pitch/yaw/roll)
  - Quaternions: 4D representation avoiding gimbal lock
  - Rotation matrix: orthonormal with determinant +1
- **Shearing**: 
  - Displace proportional to coordinate in another axis
  - Matrix with off-diagonal elements
  - Useful for skewing effects
- **Affine Transformations**: 
  - Combination of linear transform + translation
  - Preserves parallelism and ratios of distances
  - Represented by 4x4 matrix in homogeneous coordinates

## Calculus Concepts

### Derivatives and Rates of Change
- **Velocity**: 
  - v(t) = dx/dt (rate of position change)
  - Instantaneous vs average velocity
  - Vector quantity with magnitude and direction
- **Acceleration**: 
  - a(t) = dv/dt = d²x/dt² (rate of velocity change)
  - Important for physics-based motion
  - Jerk: da/dt (rate of acceleration change)
- **Applications in Animation**: 
  - Position from velocity: x(t) = x₀ + ∫v(t)dt
  - Velocity from acceleration: v(t) = v₀ + ∫a(t)dt
  - Numerical integration: Euler, Verlet, Runge-Kutta
  - Critical damping: ζ = 1 for fastest approach without oscillation

### Integration Techniques
- **Euler Integration**: 
  - vₙ₊₁ = vₙ + a(tₙ)dt
  - xₙ₊₁ = xₙ + v(tₙ)dt
  - Simple but can gain energy
- **Velocity Verlet**: 
  - xₙ₊₁ = xₙ + vₙdt + ½a(tₙ)dt²
  - vₙ₊₁ = vₙ + ½(a(tₙ) + a(tₙ₊₁))dt
  - Better energy conservation
- **Midpoint Method**: 
  - ṽ = vₙ + ½a(tₙ)dt
  - xₙ₊₁ = xₙ + ṽdt
  - vₙ₊₁ = vₙ + a(tₙ+½)dt
- **Runge-Kutta 4th Order**: 
  - Higher accuracy with more computations
  - Standard for physics simulations
- **Damping and Springs**: 
  - Spring force: F = -kx - cv (Hooke's law + damping)
  - Critical damping: c = 2√(km)
  - Damping ratio: ζ = c/(2√(km))
  - Underdamped: ζ < 1 (oscillatory)
  - Critically damped: ζ = 1 (fastest non-oscillatory)
  - Overdamped: ζ > 1 (slow without oscillation)

### Numerical Methods
- **Root Finding**: 
  - Bisection method for continuous functions
  - Newton-Raphson: xₙ₊₁ = xₙ - f(xₙ)/f'(xₙ)
  - Secant method: derivative-free alternative
  - Applications: ray-sphere intersection, inverse kinematics
- **Interpolation**: 
  - Linear: f(t) = (1-t)f₀ + tf₁
  - Cubic Hermite: uses derivatives at endpoints
  - Catmull-Rom: uses adjacent points for tangents
  - B-splines and NURBS for complex curves
  - Applications: animation paths, camera movement
- **Noise Functions**: 
  - Perlin noise: gradient noise with smooth transitions
  - Simplex noise: lower computational complexity
  - Worley (Voronoi) noise: cell-based distance
  - Applications: procedural textures, terrain, effects
  - Fractional Brownian Motion: sum of noise at different frequencies

## Probability and Statistics

### Random Number Generation
- **Uniform Distribution**: 
  - Math.random() in JavaScript
  - Applications: particle initialization, stochastic effects
- **Normal/Gaussian Distribution**: 
  - Box-Muller transform from uniform
  - Applications: natural variation, noise distribution
- **Poisson Distribution**: 
  - Modeling rare events over time/space
  - Applications: particle emission, ray tracing
- **Applications in Graphics**: 
  - Random sampling for anti-aliasing
  - Stochastic ray tracing
  - Particle system initialization
  - Texture synthesis
  - Monte Carlo integration

### Filtering and Averaging
- **Moving Average**: 
  - Simple: average of last N samples
  - Weighted: more weight to recent samples
  - Exponential: α*new + (1-α)*old
- **Applications**: 
  - Input smoothing for gestures
  - Temporal anti-aliasing
  - Motion blur accumulation
  - Noise reduction
  - Stabilizing numerical simulations
- **Median Filtering**: 
  - Non-linear, preserves edges
  - Effective for salt-and-pepper noise
  - Applications: post-processing noise reduction

## Specific 3D Mathematics

### Quaternions
- **Representation**: 
  - q = w + xi + yj + zk where i²=j²=k²=ijk=-1
  - Or as (w, x, y, z) with w=scalar, (x,y,z)=vector
- **Operations**: 
  - Addition/Subtraction: component-wise
  - Multiplication: 
    (w₁,x₁,y₁,z₁)(w₂,x₂,y₂,z₂) = 
    (w₁w₂ - x₁x₂ - y₁y₂ - z₁z₂,
     w₁x₂ + x₁w₂ + y₁z₂ - z₁y₂,
     w₁y₂ - x₁z₂ + y₁w₂ + z₁x₂,
     w₁z₂ + x₁y₂ - y₁x₂ + z₁w₂)
  - Conjugate: q* = (w, -x, -y, -z)
  - Norm: ||q|| = √(w² + x² + y² + z²)
  - Inverse: q⁻¹ = q*/||q||²
- **Rotations**: 
  - Unit quaternion: ||q|| = 1 represents rotation
  - Rotation by θ around unit axis u: 
    q = (cos(θ/2), u*sin(θ/2))
  - Applying rotation: p' = qpq⁻¹
  - Interpolation: 
    - Linear: nlerp (normalize after lerp)
    - Spherical: slerp (constant velocity)
- **Advantages**: 
  - No gimbal lock
  - More compact than matrices (4 vs 9 values)
  - Efficient interpolation
  - Easy to normalize

### Spherical Harmonics
- **Basics**: 
  - Functions on the sphere
  - Orthogonal basis for spherical functions
  - Used for approximating environment lighting
- **Order 0 (DC Component)**: 
  - Constant: Y₀⁰ = 1/√(4π)
  - Represents average ambient light
- **Order 1**: 
  - Linear: Y₁⁻¹, Y₁⁰, Y₁¹
  - Represents directional light
- **Order 2**: 
  - Quadratic: Y₂⁻² to Y₂²
  - Captures more complex lighting
- **Applications**: 
  - Indirect lighting approximation
  - Light probe representation
  - Low-frequency environment capture
  - Rotation-invariant operations
  - Efficient evaluation via dot products

### Fourier Analysis
- **Basics**: 
  - Decompose function into sinusoids
  - Continuous: f(t) = ∫F(ω)e^(iωt)dω
  - Discrete: DFT, FFT algorithms
- **Applications**: 
  - Frequency analysis of signals
  - Filtering (low-pass, high-pass, band-pass)
  - Convolution theorem (spatial ↔ frequency)
  - Texture synthesis and analysis
  - Wave-based simulations
  - Procedural animation curves
- **Discrete Cosine Transform (DCT)**: 
  - Used in JPEG, MPEG compression
  - Real-valued alternative to DFT
  - Energy compaction properties

## Interface-Specific Mathematics

### Easing and Interpolation Functions
- **Linear**: f(t) = t
- **Quadratic Ease-In**: f(t) = t²
- **Quadratic Ease-Out**: f(t) = 2t - t²
- **Quadratic Ease-In-Out**: 
  - f(t) = 2t² for t∈[0,0.5]
  - f(t) = -2t² + 4t - 1 for t∈[0.5,1]
- **Cubic Ease-In**: f(t) = t³
- **Cubic Ease-Out**: f(t) = (t-1)³ + 1
- **Cubic Ease-In-Out**: piecewise cubic
- **Quartic/E Quintic**: higher order polynomials
- **Exponential**: f(t) = 2^(10(t-1)) 
- **Circular**: f(t) = 1 - √(1-t²)
- **Elastic**: exponentially decaying sine wave
- **Back**: overshoot then settle
- **Bounce**: exponentially decaying bounce

### Spring Mathematics
- **Basic Spring**: 
  - F = -kx - cv (Hooke's law + damping)
  - Undamped: x(t) = A cos(ωt + φ) where ω = √(k/m)
  - Damped: x(t) = e^(-ct/2m) [A cos(ω't + φ) + B sin(ω't + φ)]
  - Critically damped: x(t) = (A + Bt)e^(-ct/2m)
- **Parameters**: 
  - Stiffness (k): force per unit displacement
  - Damping (c): force per unit velocity
  - Mass (m): inertia term
  - Natural frequency: ω₀ = √(k/m)
  - Damping ratio: ζ = c/(2√(km))
- **Critical Damping**: 
  - ζ = 1.0
  - Fastest approach without oscillation
  - Commonly used for UI elements
- **Tuning Parameters**: 
  - ω = 25 rad/s for ~250ms settling (from motion.md)
  - Various configurations in motion.md table
  - Adjust for desired responsiveness vs stability

### Camera Mathematics
- **View Matrix**: 
  - Inverse of camera transformation
  - Transforms world to camera space
  - Built from position, target, up vector
- **Projection Matrices**: 
  - Perspective: 
    - fovy: field of view in y direction
    - aspect: width/height
    - near, far: clipping planes
    - Formula involves cotangent and depth mapping
  - Orthographic: 
    - left, right, bottom, top, near, far
    - Simple scaling and translation
- **Viewport Transformation**: 
  - NDC to window coordinates
  - Includes y-axis flip for screen coordinates
  - width, height, x, y offsets
- **Ray Generation**: 
  - For each pixel: 
    - NDC coordinates: (-1 + 2*(x+0.5)/width, 1 - 2*(y+0.5)/height)
    - Ray origin: camera position
    - Ray direction: normalize(inverse(projection * view) * NDCxy,1)
- **Field of View**: 
  - Horizontal vs vertical FOV
  - Relationship: hfov = 2*atan(aspect * tan(vfov/2))
  - Typical values: 60-90 degrees for perspective
  - Orthographic size: controls world units per screen unit

### Lighting Mathematics
- **Dot Product Lighting**: 
  - Diffuse: max(0, N·L) * color
  - Where N = surface normal, L = light direction
  - Lambert's cosine law
- **Specular Highlights**: 
  - Phong: (max(0, R·V))^n * specularColor
  - where R = reflect(-L, N), V = view direction
  - Blinn-Phong: (max(0, H·V))^n where H = normalize(L+V)
  - More efficient, similar to Phong
- **Physically Based Rendering**: 
  - Cook-Torrance model: 
    - D(h) = GGX normal distribution
    - F(v) = Fresnel term (Schlick approx)
    - G(l,v) = geometry shadowing term
    - Rs = (DFG)/(4(N·l)(N·v))
  - Energy conserving
  - Handles metals vs dielectrics correctly
- **Angle Calculations**: 
  - Incident angle: θi = acos(N·L)
  - Refracted angle: θt = acos((ni/nt)*cosθi) (Snell's law)
  - Critical angle: θc = acos(nt/ni) for total internal reflection
  - Fresnel equations: reflectance varies with angle and polarization

### Screen Space Effects
- **UV Coordinates**: 
  - Range [0,1] or [-1,1] depending on convention
  - Top-left or bottom-left origin
  - Aspect ratio correction
- **Screen Space Derivatives**: 
  - dFdx, dFdy in fragment shaders
  - Used for antialiasing (width of lines)
  - Mipmap level selection
  - Normal reconstruction from depth
- **Pixel Centers**: 
  - Offset by 0.5 for proper sampling
  - Important for pixel-perfect effects
  - Coordinate transformations account for this
- **Depth Buffer**: 
  - Stores interpolated z/w after projection
  - Non-linear distribution (more precision near near)
  - Linearization techniques when needed
  - Reverse-Z for better precision distribution
- **Viewport Arrays**: 
  - Multiple viewports for split-screen or VR
  - Scissor rectangles for sub-rectangle drawing
  - Important for multi-view rendering

## Validation Checklist

### Linear Algebra[]
[] Vector operations (addition, subtraction, scaling)[]
[] Dot product and cross product[]
[] Vector normalization and length calculation[]
[] Distance between points[]
[] Matrix addition, subtraction, multiplication[]
[] Matrix transpose, determinant, inverse[]
[] Identity, scaling, rotation, translation matrices[]
[] Coordinate system transformations (local→world→view→clip)[]
[] Model, view, projection, viewport matrices[]

### Geometry and Trigonometry[]
[] Parametric line and plane equations[]
[] Sphere, cylinder, cone representations[]
[] Point-in-bounds tests (AABB, sphere, triangle)[]
[] Ray-object intersections (sphere, AABB, triangle, plane)[]
[] Object-object intersection tests[]
[] Translation, scaling, rotation transformation matrices[]
[] Shearing and affine transformations[]
[] Euler angles and quaternion representations[]
[] Gimbal lock understanding and avoidance[]

### Calculus Concepts[]
[] Velocity as derivative of position[]
[] Acceleration as derivative of velocity[]
[] Numerical integration methods (Euler, Verlet, RK4)[]
[] Spring-mass-damper system mathematics[]
[] Critical damping (ζ=1) concept[]
[] Underdamped, critically damped, overdamped cases[]
[] Root finding methods (bisection, Newton-Raphson)[]
[] Interpolation techniques (linear, cubic, splines)[]
[] Noise functions (Perlin, simplex, worley)[]
[] Fractional Brownian Motion applications[]

### Probability and Statistics[]
[] Uniform and normal random number generation[]
[] Box-Muller and other transformation methods[]
[] Applications in stochastic effects and sampling[]
[] Moving average and exponential smoothing[]
[] Median filtering for noise reduction[]
[] Monte Carlo integration concepts[]
[] Random sampling for anti-aliasing[]

### Quaternions[]
[] Quaternion representation (w,x,y,z)[]
[] Quaternion addition/subtraction[]
[] Quaternion multiplication (non-commutative)[]
[] Conjugate, norm, and inverse calculations[]
[] Unit quaternion for rotations[]
[] Rotation by angle around axis[]
[] Applying rotation to vectors (qpq⁻¹)[]
[] Interpolation (nlerp, slerp)[]
[] Advantages over Euler angles[]
[] Avoiding gimbal lock[]

### Spherical Harmonics[]
[] Basis functions on the sphere[]
[] Order 0 (DC) component[]
[] Order 1 (linear) components[]
[] Order 2 (quadratic) components[]
[] Lighting approximation applications[]
[] Light probe representation[]
[] Rotation invariant properties[]
[] Evaluation via dot products[]

### Fourier Analysis[]
[] Time-frequency decomposition[]
[] Discrete Fourier Transform (DFT)[]
[] Fast Fourier Transform (FFT) algorithm[]
[] Convolution theorem (space ↔ frequency)[]
[] Filtering applications (low-pass, high-pass)[]
[] Discrete Cosine Transform (DCT)[]
[] Procedural synthesis and analysis[]

### Interface-Specific Math[]
[] Easing functions (linear, quadratic, cubic)[]
[] Spring mathematics and parameters[]
[] Critical damping implementation[]
[] Camera matrix generation (view, projection)[]
[] Viewport transformation[]
[] Ray generation for rendering[]
[] Field of view calculations[]
[] Lighting mathematics (diffuse, specular, PBR)[]
[] Dot product and angle calculations[]
[] Fresnel equations and refraction[]
[] Screen space mathematics (UV, derivatives)[]
[] Depth buffer understanding[]
[] Multiple viewport and scissor concepts[]