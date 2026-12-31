// SPDX-License-Identifier: GPL-3.0-only

package dev.bagofinstruments;

import com.google.gson.Gson;
import immersive_melodies.Items;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.util.List;
import java.util.function.Supplier;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.DeferredRegister;

@Mod(BagOfInstruments.ID)
public final class BagOfInstruments {
    public static final String ID = "bag_of_instruments";
    static final ResourceKey<CreativeModeTab> CREATIVE_TAB = creativeTab(ID, "instruments");
    static final ResourceKey<CreativeModeTab> IMMERSIVE_MELODIES_TAB =
            creativeTab("immersive_melodies", "immersive_melodies");
    static final ResourceLocation TAB_ICON = ResourceLocation.fromNamespaceAndPath(ID, "charang_lead");
    static final List<InstrumentEntry> INSTRUMENTS = readInstruments();

    public BagOfInstruments(IEventBus bus) {
        List<Supplier<Item>> items = INSTRUMENTS.stream()
                .map(instrument -> Items.register(ID, instrument.id(), instrument.sustain(), instrument.noteOffset()))
                .toList();

        var tabs = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ID);
        tabs.register(CREATIVE_TAB.location().getPath(), () -> createTab(items));
        tabs.register(bus);

        // Immersive Melodies adds every registered instrument to its own tab. Remove these, as they have their own tab.
        bus.addListener((BuildCreativeModeTabContentsEvent event) -> {
            if (!event.getTabKey().equals(IMMERSIVE_MELODIES_TAB)) return;
            for (var item : items) {
                event.remove(item.get().getDefaultInstance(), CreativeModeTab.TabVisibility.PARENT_AND_SEARCH_TABS);
            }
        });
    }

    private static CreativeModeTab createTab(List<Supplier<Item>> items) {
        return CreativeModeTab.builder()
                .title(Component.translatable("itemGroup." + ID))
                .icon(() -> BuiltInRegistries.ITEM.get(TAB_ICON).getDefaultInstance())
                .withTabsBefore(IMMERSIVE_MELODIES_TAB)
                .displayItems((parameters, output) -> items.forEach(item -> output.accept(item.get())))
                .build();
    }

    private static ResourceKey<CreativeModeTab> creativeTab(String namespace, String path) {
        return ResourceKey.create(Registries.CREATIVE_MODE_TAB, ResourceLocation.fromNamespaceAndPath(namespace, path));
    }

    private static List<InstrumentEntry> readInstruments() {
        var file = ModList.get().getModFileById(ID).getFile().findResource("META-INF", ID, "instruments.json");
        try (var reader = Files.newBufferedReader(file)) {
            return List.of(new Gson().fromJson(reader, InstrumentEntry[].class));
        } catch (IOException e) {
            throw new UncheckedIOException("Cannot read instruments.json", e);
        }
    }
}
