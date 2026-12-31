// SPDX-License-Identifier: GPL-3.0-only

package dev.bagofinstruments;

import net.minecraft.resources.ResourceLocation;
import org.joml.Vector3f;

/**
 * One entry of instruments.json.
 *
 * @param basedOn the Immersive Melodies instrument whose animation and particle position are used
 * @param sustain how long a note may ring after its release, in milliseconds
 */
record InstrumentEntry(String id, String name, String basedOn, long sustain) {
    ResourceLocation itemId() {
        return ResourceLocation.fromNamespaceAndPath(BagOfInstruments.ID, id);
    }

    ResourceLocation baseInstrument() {
        return ResourceLocation.fromNamespaceAndPath("immersive_melodies", basedOn);
    }

    // Where note particles appear. These are the values Immersive Melodies uses for its own instruments.
    Vector3f noteOffset() {
        return switch (basedOn) {
            case "piano", "handpan", "tiny_drum" -> new Vector3f(0, 0.25F, 0.5F);
            case "triangle" -> new Vector3f(0, 0, 0.6F);
            case "trumpet" -> new Vector3f(0, 0.25F, 1.4F);
            case "flute" -> new Vector3f(0, 0.15F, 0.9F);
            case "lute" -> new Vector3f(0, 0, 0.5F);
            case "ender_bass" -> new Vector3f(0, 0, 0.65F);
            case "vielle" -> new Vector3f(-0.25F, 0.4F, 0.35F);
            case "bagpipe" -> new Vector3f(0.5F, 0.6F, 0.05F);
            case "didgeridoo" -> new Vector3f(0, -0.45F, 1);
            default -> throw new IllegalArgumentException("Unknown base instrument: " + basedOn);
        };
    }
}
