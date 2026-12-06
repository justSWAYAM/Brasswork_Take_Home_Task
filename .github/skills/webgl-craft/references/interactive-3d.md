# Interactive 3D Interface Principles

## Foundational Interaction Principles

### Affordance and Signifiers
- **Clear Interaction Points**: Make it obvious what can be interacted with
- **Visual Feedback**: Immediate response to input (hover, press, drag)
- **Consistent Behavior**: Similar elements behave similarly across the interface
- **Progressive Disclosure**: Advanced interactions revealed through use
- **Negative Affordances**: Clearly indicate what cannot be interacted with

### Spatial Consistency
- **Object Permanence**: 3D objects maintain consistent properties when not interacting
- **Coordinate Systems**: Clear separation between world, local, and view coordinates
- **Transform Origins**: Explicitly defined pivot points for rotations and scaling
- **Parent-Child Relationships**: Hierarchical transformations behave predictably
- **World Anchoring**: Objects maintain real-world scale and positioning

### Direct Manipulation
- **1:1 Mapping**: Input movement directly maps to object movement (when appropriate)
- **Immediate Feedback**: Visual response occurs during input, not after
- **Visible Controls**: Manipulation handles/gizmos are visible when relevant
- **Constraint Options**: Ability to lock to axes, planes, or specific angles
- **Snap Behavior**: Optional snapping to grid, angles, or other objects

## Interaction Modalities

### Selection and Focus
- **Hover States**: Subtle visual indication of interactable elements
- **Selection Visualization**: Clear highlighting of selected objects
- **Focus Indication**: Keyboard focus visible and usable in 3D space
- **Multi-Select**: Support for selecting multiple objects (shift/drag/ctrl+click)
- **Selection Persistence**: Selections maintained during camera movements

### Transformation Gizmos
- **Translate Gizmo**: Axes arrows for movement along X/Y/Z
- **Rotate Gizmo**: Circular arcs for rotation around X/Y/Z
- **Scale Gizmo**: Cubes for uniform scaling, handles for axis-specific
- **Universal Gizmo**: Combined translate/rotate/scale when appropriate
- **Screen-Space vs World-Space**: Option to manipulate in view or world coordinates
- **Precision Modifiers**: Shift/Ctrl for fine control, snapping options

### Contextual Menus
- **Radial Menus**: Circular menus appearing at cursor/object position
- **Context-Sensitive**: Menu content based on selected object type
- **Hierarchical**: Submenus for complex object properties
- **Gesture Activation**: Right-click, long-press, or specific gestures
- **Keyboard Navigation**: Arrow keys, Enter/Space, Escape for menu navigation

## Object Behaviors

### Interactive States
- **Idle**: Default state when not interacting
- **Hover**: Pointer over object (with appropriate distance checking)
- **Press**: Active interaction (click/drag initiated)
- **Drag**: Object being moved through pointer interaction
- **Selected**: Object chosen for manipulation or inspection
- **Focused**: Keyboard focus on object
- **Disabled**: Non-interactable state with clear visual indication

### Feedback Mechanisms
- **Visual**: 
  - Color/emissive changes
  - Scale pulses or vibrations
  - Outline or highlight effects
  - Material property modifications (roughness, metalness)
  - Shader-based effects (ripple, distortion)
- **Audio**: 
  - Click sounds on selection/activation
  - Hum or resonance when hovered
  - Feedback tones for successful actions
  - Spatial audio for 3D positioning
- **Haptic**: 
  - Pulse on selection
  - Resistance during dragging
  - Completion buzz for actions
  - Texture simulation for different materials

### Constrained Interactions
- **Axis Locking**: Shift-drag to lock to X, Y, or Z axis
- **Plane Constraints**: Ctrl-drag to move in XY, XZ, or YZ plane
- **Angle Snapping**: Snap rotations to 15°, 45°, 90° increments
- **Distance Snapping**: Snap to specific intervals or object boundaries
- **Surface Adhesion**: Objects stick to surfaces when moved nearby
- **Magnetism**: Attraction to alignment points or other objects

## Camera and Navigation

### Camera Controls
- **Orbit Camera**: Rotate around focal point (mouse drag or touch)
- **Pan Camera**: Move camera parallel to view plane
- **Dolly Camera**: Move camera forward/backward (scroll or pinch)
- **Focus Target**: Point in space that camera orbits around
- **Collision Prevention**: Camera doesn't pass through objects
- **Field of View**: Adjustable for different interaction scales

### Navigation Patterns
- **Examine**: Orbit, pan, dolly to inspect object from all sides
- **Fly Through**: Predefined path through architectural/scene space
- **First Person**: Camera at eye level, movement constrained to ground plane
- **Object-Centric**: Camera moves to focus on selected object
- **Thumbnail Grid**: 2D representation for quick object selection
- **Bookmarks**: Saved camera positions for quick return

### Transition Animations
- **Cut**: Instant camera position change
- **Ease In/Out**: Smooth acceleration/deceleration
- **Spring**: Physics-based camera motion with overshoot control
- **Linear**: Constant velocity movement (rarely used for camera)
- **Follow Path**: Spline-based camera movement
- **Look At**: Smooth reorientation to face target point

## Interface Integration

### 2D/3D Hybrid Approaches
- **Overlay System**: 2D UI elements rendered on top of 3D scene
- **World-Space UI**: 2D panels positioned in 3D space (always facing camera or fixed orientation)
- **Diegetic UI**: UI elements that exist as part of the 3D world
- **Modal Transitions**: Smooth transitions between 2D and 3D states
- **Shared State**: Synchronized state between 2D controls and 3D objects

### Input Unification
- **Pointer Events**: Unified model for mouse, touch, pen
- **Keyboard Integration**: Standard web keyboard events work in 3D space
- **Gamepad Support**: Analog sticks for camera/triggers for actions
- **Accessibility Inputs**: Speech control, switch devices, eye tracking
- **Input Prioritization**: Define what gets input when multiple systems active

### Focus Management
- **3D Focus Ring**: Visible indication of keyboard-focusable 3D objects
- **Tab Order**: Logical sequence for keyboard navigation through 3D objects
- **Focus Containers**: Groups that manage internal focus (like dialogs)
- **Escape Behavior**: Clear definition of what Escape does in 3D context
- **Return Focus**: Restore focus to triggering element when closing modals

## Performance Considerations

### Interaction Overhead
- **Hit Testing Optimization**: 
  - Bounding volume hierarchies (BVH) for complex meshes
  - Simple geometries (spheres, boxes) for hit testing proxies
  - Spatial partitioning (octrees, grids) for large scenes
  - Frame-coherence: reuse previous hit results when possible
- **Input Processing**: 
  - Throttle expensive operations during active interaction
  - Debounce inputs that don't need immediate response
  - Use requestAnimationFrame for visual updates
  - Offload non-visual work to workers when possible
- **State Updates**: 
  - Minimize property changes during interaction
  - Batch updates when multiple properties change
  - Use immutable data patterns where beneficial
  - Prevent unnecessary re-renders

### Level of Detail (LOD)
- **Interaction LOD**: Higher detail for objects being interacted with
- **Distance LOD**: Reduce detail based on camera distance
- **Screen Size LOD**: Reduce detail for small screen-space objects
- **Focus LOD**: Increase detail for keyboard-focused objects
- **Transition Smoothness**: Crossfade or morph between LOD levels
- **Seamless Switching**: Prevent popping when changing LOD

### Culling Strategies
- **Frustum Culling**: Don't render objects outside camera view
- **Occlusion Culling**: Don't render objects hidden by others
- **Backface Culling**: Don't render inward-facing triangles
- **Distance Culling**: Don't render objects too far to matter
- **Portal Culling**: For indoor/architectural scenes
- **CPU vs GPU**: Balance culling work between CPU and GPU

## Accessibility in 3D

### Visual Accessibility
- **Color Contrast**: Ensure sufficient contrast in 3D lighting
- **Scale Alternatives**: Provide size adjustment for UI elements
- **Motion Reduction**: Honor prefers-reduced-motion setting
- **Audio Alternatives**: Provide audio cues for visual information
- **Pattern Recognition**: Don't rely solely on color for information
- **Focus Visibility**: Ensure keyboard focus is clearly visible

### Motor Accessibility
- **Large Targets**: Minimum 44px equivalent for touch/click targets
- **Input Remapping**: Allow customization of input bindings
- **Adjustable Sensitivity**: Control for pointer and gesture sensitivity
- **Alternate Input Methods**: Support for voice, switch, eye tracking
- **Timeout Adjustments**: Allow extra time for timed interactions
- **Error Forgiveness**: Easy recovery from mistaken interactions

### Cognitive Accessibility
- **Predictable Behavior**: Consistent responses to similar actions
- **Clear Hierarchy**: Obvious organization of information and controls
- **Minimize Clutter**: Avoid overwhelming with too many elements
- **Clear Orientation**: Help users understand their position in 3D space
- **Undo/Redo**: Ability to reverse actions
- **Contextual Help**: Relevant assistance available when needed

## Validation Checklist

### Core Interaction Principles[]
[] Clear affordances and signifiers for interactive elements[]
[] Consistent behavior across similar interactive objects[]
[] Immediate visual feedback during interaction[]
[] Spatial consistency maintained for 3D objects[]
[] Direct manipulation with 1:1 input mapping when appropriate[]
[] Visible controls/gizmos for manipulation[]

### Selection and Focus[]
[] Hover states indicate interactable elements[]
[] Clear selection visualization for chosen objects[]
[] Visible and usable keyboard focus indication[]
[] Multi-select support with appropriate modifiers[]
[] Selection persistence during camera movements[]
[] Contextual menus with appropriate activation[]

### Transformation Controls[]
[] Translate gizmo with axis arrows[]
[] Rotate gizmo with circular arcs[]
[] Scale gizmo with uniform and axis-specific controls[]
[] Universal gizmo when appropriate[]
[] Screen-space/world-space manipulation options[]
[] Precision modifiers (Shift/Ctrl for fine control)[]
[] Snap behavior options (grid, angles, objects)[]

### Object Behaviors[]
[] Defined states: idle, hover, press, drag, selected, focused, disabled[]
[] Visual feedback mechanisms (color, scale, outline, material)[]
[] Audio feedback options (clicks, hums, tones)[]
[] Haptic feedback capabilities (pulses, resistance, completion)[]
[] Constrained interactions (axis locking, plane constraints)[]
[] Snapping behaviors (angle, distance, surface)[]
[] Surface adhesion and magnetism options[]

### Camera and Navigation[]
[] Orbit, pan, and dolly camera controls[]
[] Adjustable field of view for different scales[]
[] Collision prevention for camera movement[]
[] Navigation patterns (examine, fly-through, first-person)[]
[] Object-centric camera focusing[]
[] Thumbnail grid for object selection[]
[] Saved camera positions/bookmarks[]
[] Smooth transition animations between states[]

### Interface Integration[]
[] 2D/3D hybrid approaches (overlay, world-space, diegetic)[]
[] Unified input model (pointer, keyboard, gamepad)[]
[] Accessibility inputs supported (speech, switch, eye tracking)[]
[] Clear input prioritization rules[]
[] 3D focus ring for keyboard navigation[]
[] Logical tab order through 3D objects[]
[] Focus container management[]
[] Escape behavior definition[]
[] Focus restoration on modal close[]

### Performance Considerations[]
[] Hit testing optimization (BVH, spatial partitioning)[]
[] Input processing throttling/debouncing[]
[] RequestAnimationFrame for visual updates[]
[] State update batching and minimization[]
[] Interaction-based LOD system[]
[] Distance and screen-size LOD[]
[] Focus-driven detail adjustment[]
[] Smooth LOD transition prevention of popping[]
[] Frustum, occlusion, backface, and distance culling[]
[] CPU/GPU work balanced appropriately[]

### Accessibility Features[]
[] Sufficient color contrast in 3D lighting[]
[] Scale alternatives for UI elements[]
[] Motion reduction honor (prefers-reduced-motion)[]
[] Audio alternatives for visual information[]
[] Pattern recognition beyond color[]
[] Clear keyboard focus visibility[]
[] Motor accessibility (44px targets, remappable input)[]
[] Adjustable sensitivity for pointer/gestures[]
[] Alternative input methods supported[]
[] Timeout adjustments available[]
[] Error forgiveness and recovery[]
[] Predictable, consistent behavior[]
[] Clear information hierarchy[]
[] Minimized visual clutter[]
[] Orientation assistance in 3D space[]
[] Undo/redo functionality[]
[] Contextual help availability[]