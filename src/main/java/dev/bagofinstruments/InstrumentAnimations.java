// SPDX-License-Identifier: GPL-3.0-only

package dev.bagofinstruments;

import immersive_melodies.client.animation.ItemAnimators;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;

@EventBusSubscriber(modid = BagOfInstruments.ID, value = Dist.CLIENT)
public final class InstrumentAnimations {
    @SubscribeEvent
    public static void setup(FMLClientSetupEvent event) {
        event.enqueueWork(() -> {
            for (var instrument : BagOfInstruments.INSTRUMENTS) {
                ItemAnimators.register(instrument.itemId(), ItemAnimators.get(instrument.baseInstrument()));
            }
        });
    }
}
