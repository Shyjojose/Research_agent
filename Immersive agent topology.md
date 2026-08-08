# Immersive Agent Topology

By mapping your LangGraph state data to a 3D canvas, you can render a large "Supervisor" avatar that physically breaks apart or spawns smaller "Sub-Agent" characters that walk or fly across the screen to their respective work nodes.

Here is the exact technical stack, architectural plan, and code blueprint to build this interactive 3D agent environment.

---

## Step 1: The Tech Stack

To create 3D characters without tanking your app's performance, use:

- Frontend Framework: React or Next.js.
- 3D Engine: React Three Fiber (R3F) + @react-three/drei (this wraps Three.js inside clean React components).
- 3D Assets: Free low-poly or voxel-style robot characters from Mixamo or Kenney.nl (pre-rigged with "walking", "idle", and "typing" animations saved as .gltf or .glb files).

---

## Step 2: The Spatial Layout

Translate your Mermaid diagram nodes into literal 3D coordinates (X, Y, Z) on a grid:

```
text       [Supervisor Node]  <-- Big Boss character sits here (Position: 0, 0, 0)
               |
     +---------+---------+   <-- "Spawn Trails" (3D Spline Curves)


     |         |         |
  [Card 1]  [Card 2]  [Card 3] <-- Small 3D target blocks where sub-agents walk to
```

Use code with caution.

- The Supervisor Agent: Set its scale to double size (scale={[2, 2, 2]}). When supervisor_plan_node runs, set its internal animation state to "typing" or "commanding".
- The Researcher/Verifier Agents: Set their scale to normal size (scale={[1, 1, 1]}). When spawned, they calculate a path from the Supervisor's coordinates to the specific coordinates of their Assigned Task Card.

---

## Step 3: Frontend 3D Canvas Code Blueprint

This implementation maps your streaming LangGraph events directly into an interactive 3D canvas using React Three Fiber.

```jsx
import React, { useRef, useState, useEffect } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, useGLTF, useAnimations } from '@react-three/drei';

// 1. The 3D Agent Component (Handles Scale, Position, and Walking Logic)
function AgentCharacter({ modelPath, targetPos, isSupervisor, currentAction }) {
  const group = useRef();
  // Load the 3D asset and its pre-baked animations
  const { scene, animations } = useGLTF(modelPath);
  const { actions } = useAnimations(animations, group);
  
  const [position, setPosition] = useState(isSupervisor ? [0, 0, 0] : [0, 1, 0]);

  // Play animations based on the current state of the LangGraph node
  useEffect(() => {
    if (actions[currentAction]) {
      actions[currentAction].reset().fadeIn(0.2).play();
    }
    return () => actions[currentAction]?.fadeOut(0.2);
  }, [currentAction, actions]);

  // Linear interpolation (lerp) loop to make sub-agents physically "walk" to their targets
  useFrame((state, delta) => {
    if (!isSupervisor && targetPos) {
      const speed = 2 * delta;
      group.current.position.x += (targetPos[0] - group.current.position.x) * speed;
      group.current.position.z += (targetPos[2] - group.current.position.z) * speed;
      
      // Face the direction they are walking
      group.current.lookAt(targetPos[0], group.current.position.y, targetPos[2]);
    }
  });

  return (
    <primitive 
      ref={group} 
      object={scene.clone()} 
      position={position}
      scale={isSupervisor ? [2.5, 2.5, 2.5] :} // The supervisor is physically massive!
    />
  );
}

// 2. The Main 3D Stage Environment
export default function InteractiveAgentUI({ currentGraphEvent }) {
  // Mock destination targets for parallel sub-tasks spread across the grid
  const subTaskNodes = [
    { id: 1, name: "Scrape Web API", pos: [-5, 0, -5] },
    { id: 2, name: "Analyze Data", pos: [0, 0, -5] },
    { id: 3, name: "Write Markdown", pos: [5, 0, -5] },
  ];

  return (
    <div className="w-full h-screen bg-slate-950 relative">
      {/* 2D HUD UI Overlay */}
      <div className="absolute top-4 left-4 z-10 text-white bg-slate-900/80 p-4 rounded-xl backdrop-blur-md">
        <h2 className="text-xl font-bold">Active Node: {currentGraphEvent.active_node}</h2>
        <p className="text-xs text-slate-400">Drag to rotate the 3D engineering room</p>
      </div>

      <Canvas camera={{ position:, fov: 60 }}>
        <ambientLight intensity={0.6} />
        <pointLight position={[10, 10, 10]} intensity={1.5} />
        <gridHelper args={[20, 20, '#475569', '#334155']} /> {/* Visual baseline grid */}

        {/* THE SUPERVISOR (Big, stays at center) */}
        <AgentCharacter 
          modelPath="/models/supervisor_bot.glb" 
          isSupervisor={true}
          currentAction={currentGraphEvent.active_node === "supervisor_plan_node" ? "Working" : "Idle"}
        />

        {/* DYNAMIC SUB-AGENTS (Spawned via Send API logic) */}
        {currentGraphEvent.sub_tasks?.map((task, index) => {
          const destination = subTaskNodes[index] || { pos: [0, 0, -5] };
          
          return (
            <group key={task.id}>
              {/* Visual task landing platform box */}
              <mesh position={destination.pos}>
                <boxGeometry args={[1.5, 0.2, 1.5]} />
                <meshStandardMaterial color={task.status === "success" ? "#22c55e" : "#3b82f6"} wireframe />
              </mesh>

              {/* The walking sub-agent character */}
              <AgentCharacter 
                modelPath="/models/worker_bot.glb" 
                isSupervisor={false}
                targetPos={destination.pos}
                currentAction={task.status === "success" ? "Cheering" : "Walking"}
              />
            </group>
          );
        })}

        <OrbitControls maxPolarAngle={Math.PI / 2.1} /> {/* Keeps user from flipping upside down */}
      </Canvas>
    </div>
  );
}
```

Use code with caution.

---

## Step 4: Animating the Loop Triggers

To capture the Researcher \(\leftrightarrow\) Verifier cycles inside this 3D environment, toggle the currentAction parameter over your WebSocket stream:

- When researcher_node starts: Set the worker sub-agent animation to "typing".
- When verifier_node triggers: Instantly change that specific sub-agent's animation to "scanning" or "looking", and cast a soft colored spotlight downwards onto its target platform block.
- If V_Router triggers a fail/retry loop: Briefly flash the landing pad color to red/orange, throw a particle splash effect, and reset the sub-agent's position slightly back to simulate it restarting its task.
- On aggregate_markdown (Success): Switch the animation string to "cheering" or a celebratory wave, locking its stance on top of the completed node.
