// SPDX-License-Identifier: GPL-3.0-only

package dev.bagofinstruments;

import immersive_melodies.client.CustomInventoryModels;
import immersive_melodies.client.animation.ItemAnimators;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemDisplayContext;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/** Checks names, models, animations and sounds in a real client. Run with {@code ./gradlew runClient -Psmoke}. */
@EventBusSubscriber(modid = BagOfInstruments.ID, value = Dist.CLIENT)
public final class ClientSmoke {
    private static final int OCTAVES = 8;
    private static final Set<String> STRING_INSTRUMENTS = Set.of("lute", "ender_bass", "vielle");
    private static final ResourceLocation UNKNOWN_ITEM =
            ResourceLocation.fromNamespaceAndPath(BagOfInstruments.ID, "unknown");
    private static boolean done;

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) {
        String resultFile = System.getProperty("bag.smokeResult");
        if (resultFile == null || done) return;
        var minecraft = Minecraft.getInstance();
        if (minecraft.getOverlay() != null || minecraft.screen == null) return;
        done = true;
        try {
            checkCreativeTab();
            for (var instrument : BagOfInstruments.INSTRUMENTS) {
                Item item = BuiltInRegistries.ITEM.get(instrument.itemId());
                checkName(instrument, item);
                checkModels(instrument, item);
                checkAnimation(instrument);
                checkSounds(instrument);
            }
            Files.writeString(Path.of(resultFile), "passed");
            System.out.println("BAG SMOKE PASSED");
        } catch (Throwable failure) {
            System.err.println("BAG SMOKE FAILED");
            failure.printStackTrace();
        } finally {
            minecraft.stop();
        }
    }

    private static void checkCreativeTab() {
        CreativeModeTab tab = BuiltInRegistries.CREATIVE_MODE_TAB.getOrThrow(BagOfInstruments.CREATIVE_TAB);
        String title = tab.getDisplayName().getString();
        check(title.equals("Bag of Instruments"), "Wrong creative tab title: " + title);
        Item icon = BuiltInRegistries.ITEM.get(BagOfInstruments.TAB_ICON);
        check(tab.getIconItem().is(icon), "Wrong creative tab icon: " + tab.getIconItem());
    }

    private static void checkName(InstrumentEntry instrument, Item item) {
        String name = item.getDefaultInstance().getHoverName().getString();
        check(name.equals(instrument.name()), "Wrong name for " + instrument.id() + ": " + name);
    }

    private static void checkModels(InstrumentEntry instrument, Item item) {
        var models = Minecraft.getInstance().getModelManager();
        BakedModel icon = models.getModel(CustomInventoryModels.getIdentifier(item));
        BakedModel hand = models.getModel(CustomInventoryModels.getHandIdentifier(item));
        check(icon != models.getMissingModel(), "Missing icon model for " + instrument.id());
        check(hand != models.getMissingModel(), "Missing hand model for " + instrument.id());

        ResourceLocation texture = instrument.itemId().withPrefix("item/");
        check(textureOf(hand).equals(texture), "Wrong hand texture for " + instrument.id());
        check(textureOf(icon).equals(texture), "Wrong icon texture for " + instrument.id());
        check(icon.isGui3d(), "Flat icon for " + instrument.id());

        // The Musical Arm in Create: Mechanical Orchestra uses the FIXED rotation.
        // String instruments are modelled facing the other way.
        var rotation = hand.getTransforms().getTransform(ItemDisplayContext.FIXED).rotation;
        int yaw = STRING_INSTRUMENTS.contains(instrument.basedOn()) ? 180 : 0;
        check(rotation.equals(0, yaw, 0), "Wrong fixed rotation for " + instrument.id() + ": " + rotation);
    }

    private static ResourceLocation textureOf(BakedModel model) {
        return model.getParticleIcon().contents().name();
    }

    private static void checkAnimation(InstrumentEntry instrument) {
        var expected = ItemAnimators.get(instrument.baseInstrument());
        // Immersive Melodies returns a default animator for unknown items.
        check(expected != ItemAnimators.get(UNKNOWN_ITEM), "No animator for " + instrument.baseInstrument());
        check(ItemAnimators.get(instrument.itemId()) == expected, "Wrong animator for " + instrument.id());
    }

    private static void checkSounds(InstrumentEntry instrument) {
        var sounds = Minecraft.getInstance().getSoundManager();
        for (int octave = 1; octave <= OCTAVES; octave++) {
            ResourceLocation id = instrument.itemId().withSuffix(".c" + octave);
            var sound = sounds.getSoundEvent(id);
            check(sound != null && sound.getWeight() > 0, "Missing sound " + id);
        }
    }

    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
