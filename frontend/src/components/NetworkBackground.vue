<template>
  <canvas ref="canvas" class="network-bg" aria-hidden="true"></canvas>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';

const canvas = ref(null);
let ctx;
let animationFrameId;
const particles = [];
const PARTICLE_COUNT = 250; // Increased for a denser look
const CONNECTION_DISTANCE = 120;

let mouse = { x: -1000, y: -1000 };
let isInteracting = false;
let isMouseDown = false;
let burst = false;

// Cache layout measurements to prevent layout thrashing
let canvasRect;
let prefersReducedMotion = window.matchMedia(
  '(prefers-reduced-motion: reduce)'
).matches;

class Particle {
  constructor(w, h) {
    this.reset(w, h);
  }

  reset(w, h) {
    this.x = Math.random() * w;
    this.y = Math.random() * h;
    this.vx = (Math.random() - 0.5) * 0.8;
    this.vy = (Math.random() - 0.5) * 0.8;
    this.baseRadius = Math.random() * 2 + 0.5;
    this.radius = this.baseRadius;
    this.angle = Math.random() * Math.PI * 2;
  }

  update(w, h) {
    if (prefersReducedMotion) return;

    this.x += this.vx;
    this.y += this.vy;

    if (this.x < 0) {
      this.x = 0;
      this.vx *= -1;
    }
    if (this.x > w) {
      this.x = w;
      this.vx *= -1;
    }
    if (this.y < 0) {
      this.y = 0;
      this.vy *= -1;
    }
    if (this.y > h) {
      this.y = h;
      this.vy *= -1;
    }

    // Floating drift
    this.angle += 0.01;
    this.x += Math.cos(this.angle) * 0.2;
    this.y += Math.sin(this.angle) * 0.2;

    // Interaction
    if (isInteracting) {
      const dx = mouse.x - this.x;
      const dy = mouse.y - this.y;
      const dist = Math.sqrt(dx * dx + dy * dy);

      if (dist < 250) {
        if (isMouseDown) {
          // Attract
          this.x += dx * 0.05;
          this.y += dy * 0.05;
          this.radius = this.baseRadius * 2;
        } else {
          // Repel slightly
          this.x -= dx * 0.02;
          this.y -= dy * 0.02;
          this.radius = this.baseRadius * 1.5;
        }
      } else {
        this.radius = this.baseRadius;
      }
    } else {
      this.radius = this.baseRadius;
    }

    if (burst) {
      this.vx *= 1.5;
      this.vy *= 1.5;
    }
  }

  draw(ctx) {
    ctx.beginPath();
    ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
    ctx.fillStyle = isMouseDown ? '#ff00ff' : '#00ffff';
    ctx.fill();
  }
}

const resize = () => {
  if (!canvas.value) return;
  const w = window.innerWidth;
  const h = window.innerHeight;
  canvas.value.width = w;
  canvas.value.height = h;
  canvasRect = canvas.value.getBoundingClientRect(); // Cache measurement
};

const handleMouseMove = (e) => {
  if (!canvasRect) return;
  mouse.x = e.clientX - canvasRect.left;
  mouse.y = e.clientY - canvasRect.top;
  isInteracting = true;
};

const handleMouseLeave = () => {
  isInteracting = false;
};

const handleMouseDown = () => {
  isMouseDown = true;
};

const handleMouseUp = () => {
  isMouseDown = false;
  burst = true;
  setTimeout(() => {
    burst = false;
  }, 200);
};

const animate = () => {
  if (!canvas.value) return;
  if (prefersReducedMotion) {
    // Stop loop completely if reduced motion is requested
    cancelAnimationFrame(animationFrameId);
    return;
  }

  const w = canvas.value.width;
  const h = canvas.value.height;

  // Fade trail effect
  ctx.fillStyle = 'rgba(5, 5, 5, 0.3)';
  ctx.fillRect(0, 0, w, h);

  // Update and draw particles
  for (let i = 0; i < particles.length; i++) {
    particles[i].update(w, h);
    particles[i].draw(ctx);

    if (prefersReducedMotion) continue;

    // Draw connections
    for (let j = i + 1; j < particles.length; j++) {
      const dx = particles[i].x - particles[j].x;
      const dy = particles[i].y - particles[j].y;
      const dist = Math.sqrt(dx * dx + dy * dy);

      if (dist < CONNECTION_DISTANCE) {
        ctx.beginPath();
        ctx.moveTo(particles[i].x, particles[i].y);
        ctx.lineTo(particles[j].x, particles[j].y);
        // Map distance to opacity
        let opacity = (1 - dist / CONNECTION_DISTANCE) * 0.15;
        if (
          isMouseDown &&
          Math.sqrt(
            Math.pow(mouse.x - particles[i].x, 2) +
              Math.pow(mouse.y - particles[i].y, 2)
          ) < 250
        ) {
          opacity *= 3;
          ctx.lineWidth = 1.5;
        } else {
          ctx.lineWidth = 1;
        }
        ctx.strokeStyle = `rgba(0, 255, 255, ${opacity * 0.5})`;
        ctx.stroke();
      }
    }
  }

  animationFrameId = requestAnimationFrame(animate);
};

onMounted(() => {
  ctx = canvas.value.getContext('2d');
  resize();
  window.addEventListener('resize', resize);
  window.addEventListener('mousemove', handleMouseMove);
  window.addEventListener('mouseleave', handleMouseLeave);
  window.addEventListener('mousedown', handleMouseDown);
  window.addEventListener('mouseup', handleMouseUp);
  canvasRect = canvas.value.getBoundingClientRect();

  // Initialize particles
  for (let i = 0; i < PARTICLE_COUNT; i++) {
    particles.push(new Particle(canvas.value.width, canvas.value.height));
  }

  animate();
});

onUnmounted(() => {
  window.removeEventListener('resize', resize);
  window.removeEventListener('mousemove', handleMouseMove);
  window.removeEventListener('mouseleave', handleMouseLeave);
  window.removeEventListener('mousedown', handleMouseDown);
  window.removeEventListener('mouseup', handleMouseUp);
  cancelAnimationFrame(animationFrameId);
});
</script>

<style scoped>
.network-bg {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  z-index: -1;
  pointer-events: none;
  background-color: transparent;
  /* slight overlay noise */
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.05'/%3E%3C/svg%3E");
}
</style>
