# VEXORPH Design System: The Obsidian Monolith

## 1. Overview & Creative North Star
The Creative North Star for this design system is **"The Obsidian Monolith."** 

VEXORPH is not just a tool; it is an orchestration layer for the future of intelligence. To reflect this, the design system rejects the "card-on-gray-background" template common in SaaS. Instead, it embraces a high-end editorial aesthetic defined by **Tonal Depth** and **Intentional Asymmetry**. We move away from rigid, boxed-in layouts toward an expansive, "infinite workspace" feel. By utilizing high-contrast typography scales and layered surfaces, we create a digital environment that feels as solid and premium as precision-engineered hardware.

---

## 2. Colors & Surface Architecture

The palette is rooted in the absence of light, using deep blacks and varying shades of charcoal to create a sense of vast, organized space.

### The "No-Line" Rule
**Explicit Instruction:** Designers are prohibited from using 1px solid borders for sectioning or layout containment. Structural boundaries must be defined solely through background color shifts. For example, a `surface-container-low` sidebar sitting against a `surface` main stage. This creates a seamless, fluid interface that feels holistic rather than fragmented.

### Surface Hierarchy & Nesting
Depth is achieved through the physical stacking of tiers. Treat the UI as a series of nested layers:
*   **Background / Surface (#131313):** The base canvas.
*   **Surface-Container-Low (#1C1B1B):** Primary workspace areas.
*   **Surface-Container-High (#2A2A2A):** Elevated interactive modules.
*   **Surface-Container-Highest (#353534):** Popovers and active selection states.

### The "Glass & Gradient" Rule
To inject "soul" into the minimalist aesthetic, use **Glassmorphism** for floating elements (e.g., Command Palettes, Tooltips). Use the `surface-bright` token at 60% opacity with a `20px` backdrop-blur. 
*   **Signature Gradients:** For primary CTAs, use a subtle linear gradient from `primary` (#FFFFFF) to `secondary` (#C8C6C5) at a 135-degree angle. This prevents the "flatness" of standard UI and adds a metallic, premium sheen.

---

## 3. Typography

The typographic system balances the architectural strength of **Space Grotesk** (serving as our Rubik-adjacent high-tech display face) with the functional precision of **Inter** and **JetBrains Mono**.

*   **Display & Headlines (Space Grotesk):** Used for high-impact moments. These should be set with tight letter-spacing (-0.04em) to create an authoritative, "editorial" look.
*   **UI & Body (Inter):** The workhorse. Inter provides maximum legibility for complex AI orchestration data. Use `body-md` for standard density and `label-sm` for metadata.
*   **The Technical Pulse (JetBrains Mono):** Reserved for AI prompts, code snippets, and raw data outputs. It signals to the user that they are "under the hood" of the platform.

---

## 4. Elevation & Depth

In this design system, shadows are an afterthought; **Tonal Layering** is the priority.

*   **The Layering Principle:** To lift a component, do not add a shadow. Instead, move it one step up the Surface Scale (e.g., placing a `surface-container-lowest` card on a `surface-container-low` section).
*   **Ambient Shadows:** If an element must float (like a modal), use an ultra-diffused shadow: `box-shadow: 0 24px 48px rgba(0, 0, 0, 0.5)`. The shadow must feel like a natural occlusion of light, not a "glow."
*   **The "Ghost Border" Fallback:** If a border is required for accessibility, use the `outline-variant` (#474747) at **15% opacity**. It should be felt, not seen.
*   **Motion as Depth:** Transitions between surfaces should use a `cubic-bezier(0.16, 1, 0.3, 1)` easing function. Elements should feel like they are sliding into place with weighted precision.

---

## 5. Components

### Buttons
*   **Primary:** Solid `primary` (#FFFFFF) with `on-primary` (#1A1C1C) text. No border. Radius: `md` (0.375rem).
*   **Secondary:** `surface-container-highest` background with `primary` text.
*   **Tertiary:** Ghost style. No background; `primary` text. Transitions to a `surface-variant` background on hover.

### Input Fields
*   **State:** Forgo the 4-sided box. Use a `surface-container-lowest` background with a subtle bottom-stroke using the `outline-variant` token. 
*   **Focus:** The bottom-stroke animates to 100% `primary` (#FFFFFF) width.

### Cards & Orchestration Modules
*   **Constraint:** Forbid all divider lines. 
*   **Separation:** Use vertical white space (32px or 48px) and `surface-container` shifts to distinguish between blocks of logic or data.
*   **Orchestration Nodes:** Use `sm` (0.125rem) radius for technical nodes to maintain a sharp, "engineered" feel.

### AI Status Chips
*   **Design:** Semi-transparent pills using `primary-container` at 10% opacity with `primary` text. These should pulse subtly using a 2-second opacity glow to indicate active AI "thinking" states.

---

## 6. Do’s and Don'ts

### Do
*   **Do** use asymmetrical layouts. Push content to the edges to create a sense of scale.
*   **Do** use JetBrains Mono for any value that is generated by the AI.
*   **Do** lean into "Deep Black" (#0A0A0A) for the most immersive dashboard experiences.
*   **Do** use 24px+ padding within containers to allow the high-tech typography to "breathe."

### Don’t
*   **Don’t** use pure blue or standard "link color" blue. Use `primary` or `secondary` for all interactive states.
*   **Don’t** use heavy dropshadows or 100% opaque borders.
*   **Don’t** use "Rounded Full" pill shapes for anything other than status tags; keep the architecture sharp and professional with `md` or `sm` corners.
*   **Don’t** overcrowd the screen. If the orchestration logic is complex, use Tonal Layering to hide secondary information until requested.