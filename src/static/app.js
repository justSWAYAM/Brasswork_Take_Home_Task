(() => {
  const canvas = document.getElementById("workbench-art");
  if (!canvas) return;

  const gl = canvas.getContext("webgl", {
    alpha: false,
    antialias: true,
    powerPreference: "low-power",
  });
  if (!gl) {
    canvas.parentElement.classList.add("webgl-unavailable");
    return;
  }

  const vertexSource = `
    attribute vec2 position;
    void main() {
      gl_Position = vec4(position, 0.0, 1.0);
    }
  `;
  const fragmentSource = `
    precision mediump float;
    uniform vec2 resolution;
    uniform float time;

    vec3 workbench(vec2 uv) {
      vec3 deep = vec3(0.055, 0.15, 0.095);
      vec3 green = vec3(0.16, 0.34, 0.22);
      float light = smoothstep(0.0, 1.0, uv.y) * 0.25;
      vec3 color = mix(deep, green, light);
      float rail = exp(-abs(uv.y - 0.76) * 90.0);
      float seam = exp(-abs(uv.x - 0.18) * 75.0);
      color += vec3(0.22, 0.32, 0.24) * (rail * 0.48 + seam * 0.22);
      float benchLine = exp(-abs(uv.y - (0.22 + uv.x * 0.16)) * 100.0);
      color += vec3(0.34, 0.42, 0.34) * benchLine * 0.35;
      return color;
    }

    vec3 environment(vec3 direction) {
      float longitude = atan(direction.z, direction.x) * 0.15915 + 0.5;
      float latitude = asin(clamp(direction.y, -1.0, 1.0)) * 0.3183 + 0.5;
      vec2 uv = vec2(longitude, latitude);
      vec3 color = mix(vec3(0.11, 0.16, 0.13), vec3(0.72, 0.77, 0.69), smoothstep(0.38, 0.82, uv.y));
      float strip = exp(-abs(fract(uv.y * 5.0) - 0.5) * 36.0);
      float darkStrip = exp(-abs(fract(uv.y * 2.2) - 0.16) * 26.0);
      color = mix(color, vec3(0.94, 0.96, 0.9), strip * 0.76);
      color = mix(color, vec3(0.09, 0.13, 0.11), darkStrip * 0.8);
      float warm = smoothstep(0.72, 0.98, uv.x) * smoothstep(0.35, 0.7, uv.y);
      return mix(color, vec3(0.58, 0.62, 0.53), warm * 0.35);
    }

    void main() {
      vec2 uv = gl_FragCoord.xy / resolution;
      vec3 background = workbench(uv);
      vec2 point = uv * 2.0 - 1.0;
      point.x *= resolution.x / resolution.y;
      vec2 center = vec2(0.35 + sin(time * 0.35) * 0.045, 0.02 + cos(time * 0.27) * 0.035);
      vec2 q = point - center;
      float angle = atan(q.y, q.x);
      float radius = 0.67 + 0.025 * sin(angle * 3.0 + time * 0.55) + 0.014 * sin(angle * 5.0 - time * 0.34);
      float distanceToSurface = length(q) - radius;

      if (distanceToSurface > 0.02) {
        gl_FragColor = vec4(background, 1.0);
        return;
      }

      float z = sqrt(max(radius * radius - dot(q, q), 0.0));
      vec3 normal = normalize(vec3(q / radius, z / radius));
      vec3 incident = vec3(0.0, 0.0, -1.0);
      vec3 reflected = reflect(incident, normal);
      vec3 transmitted = refract(incident, normal, 0.69);
      vec2 bend = transmitted.xy * 0.11;
      vec3 refractedColor = workbench(clamp(uv + bend, 0.0, 1.0));
      vec3 reflectedColor = environment(reflected);
      float fresnel = pow(1.0 - max(dot(normal, vec3(0.0, 0.0, 1.0)), 0.0), 3.2);
      float metal = smoothstep(0.25, 0.92, fresnel);
      vec3 color = mix(refractedColor * vec3(0.82, 0.88, 0.81), reflectedColor, 0.58 + metal * 0.38);

      vec3 keyLight = normalize(vec3(-0.45, 0.58, 0.78));
      float specular = pow(max(dot(reflect(-keyLight, normal), vec3(0.0, 0.0, 1.0)), 0.0), 38.0);
      float broadReflection = pow(max(dot(normal, keyLight), 0.0), 1.6);
      color += vec3(0.42, 0.47, 0.38) * broadReflection * 0.28;
      color += vec3(0.9, 0.94, 0.86) * specular * 0.62;

      float rim = 1.0 - smoothstep(-0.035, 0.012, distanceToSurface);
      float edge = 1.0 - smoothstep(0.0, 0.075, abs(distanceToSurface));
      color = mix(color, vec3(0.84, 0.89, 0.81), edge * 0.32);
      color = mix(background, color, rim);
      gl_FragColor = vec4(color, 1.0);
    }
  `;

  function compileShader(type, source) {
    const shader = gl.createShader(type);
    if (!shader) throw new Error("Unable to allocate the workbench shader.");
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      const message = gl.getShaderInfoLog(shader) || "Unknown shader compilation error.";
      gl.deleteShader(shader);
      throw new Error(message);
    }
    return shader;
  }

  let program;
  let buffer;
  let position;
  let resolution;
  let time;

  function initializeRenderer() {
    try {
      const vertex = compileShader(gl.VERTEX_SHADER, vertexSource);
      const fragment = compileShader(gl.FRAGMENT_SHADER, fragmentSource);
      program = gl.createProgram();
      if (!program) throw new Error("Unable to allocate the workbench program.");
      gl.attachShader(program, vertex);
      gl.attachShader(program, fragment);
      gl.linkProgram(program);
      gl.deleteShader(vertex);
      gl.deleteShader(fragment);
      if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
        throw new Error(gl.getProgramInfoLog(program) || "Unknown shader link error.");
      }

      buffer = gl.createBuffer();
      if (!buffer) throw new Error("Unable to allocate the workbench vertex buffer.");
      gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      gl.useProgram(program);
      position = gl.getAttribLocation(program, "position");
      resolution = gl.getUniformLocation(program, "resolution");
      time = gl.getUniformLocation(program, "time");
      gl.enableVertexAttribArray(position);
      gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);
      return true;
    } catch (error) {
      console.warn("Workbench artwork could not be initialized.", error);
      canvas.parentElement.classList.add("webgl-unavailable");
      return false;
    }
  }

  if (!initializeRenderer()) return;

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  let visible = false;
  let frame = 0;
  let startTime = 0;

  function draw(timestamp = 0) {
    const bounds = canvas.getBoundingClientRect();
    if (!bounds.width || !bounds.height) return;
    const ratio = Math.min(window.devicePixelRatio || 1, 1.5);
    const width = Math.max(1, Math.round(bounds.width * ratio));
    const height = Math.max(1, Math.round(bounds.height * ratio));
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width;
      canvas.height = height;
      gl.viewport(0, 0, width, height);
    }
    gl.uniform2f(resolution, width, height);
    gl.uniform1f(time, reduceMotion.matches ? 0 : (timestamp - startTime) / 1000);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  function animate(timestamp) {
    if (!visible || document.hidden || gl.isContextLost()) return;
    if (!startTime) startTime = timestamp;
    draw(timestamp);
    if (!reduceMotion.matches) frame = requestAnimationFrame(animate);
  }

  function update() {
    cancelAnimationFrame(frame);
    if (visible && !document.hidden && !gl.isContextLost()) {
      if (reduceMotion.matches) draw();
      else frame = requestAnimationFrame(animate);
    }
  }

  const observer = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    update();
  }, { rootMargin: "50px" });
  observer.observe(canvas);
  document.addEventListener("visibilitychange", update);
  reduceMotion.addEventListener("change", update);
  window.addEventListener("resize", update, { passive: true });
  canvas.addEventListener("webglcontextlost", (event) => {
    event.preventDefault();
    cancelAnimationFrame(frame);
  });
  canvas.addEventListener("webglcontextrestored", () => {
    if (!initializeRenderer()) return;
    startTime = 0;
    update();
  });
})();
