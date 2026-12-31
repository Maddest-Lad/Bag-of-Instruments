// SPDX-License-Identifier: GPL-3.0-only

package dev.bagofinstruments;

import immersive_melodies.Items;
import java.util.Collection;
import java.util.List;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.common.CreativeModeTabRegistry;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

@GameTestHolder(BagOfInstruments.ID)
@PrefixGameTestTemplate(false)
public final class InstrumentTests {
    @GameTest(template = "empty")
    public static void tabListsInstrumentsInOrder(GameTestHelper helper) {
        CreativeModeTab tab = buildTab(helper, BagOfInstruments.CREATIVE_TAB);
        List<Item> expected = instrumentItems();
        helper.assertFalse(expected.isEmpty(), "instruments.json is empty");
        helper.assertTrue(items(tab.getDisplayItems()).equals(expected), "The tab must follow instruments.json");
        helper.assertTrue(items(tab.getSearchTabDisplayItems()).equals(expected), "Wrong items in the search tab");
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void tabFollowsImmersiveMelodies(GameTestHelper helper) {
        var tabs = CreativeModeTabRegistry.getSortedCreativeModeTabs();
        int position = tabs.indexOf(tab(BagOfInstruments.CREATIVE_TAB));
        int immersiveMelodies = tabs.indexOf(tab(BagOfInstruments.IMMERSIVE_MELODIES_TAB));
        helper.assertTrue(
                immersiveMelodies >= 0 && position > immersiveMelodies,
                "The tab must come after the Immersive Melodies tab");
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void instrumentsAreNotInImmersiveMelodiesTab(GameTestHelper helper) {
        CreativeModeTab tab = buildTab(helper, BagOfInstruments.IMMERSIVE_MELODIES_TAB);
        for (var stacks : List.of(tab.getDisplayItems(), tab.getSearchTabDisplayItems())) {
            List<Item> listed = items(stacks);
            helper.assertTrue(listed.contains(Items.FLUTE.get()), "The Immersive Melodies tab lost its flute");
            helper.assertTrue(
                    instrumentItems().stream().noneMatch(listed::contains),
                    "The Immersive Melodies tab still lists these instruments");
        }
        helper.succeed();
    }

    @GameTest(template = "empty")
    public static void instrumentsAreRegisteredAndTagged(GameTestHelper helper) {
        TagKey<Item> tag = TagKey.create(Registries.ITEM, ResourceLocation.parse("immersive_melodies:instruments"));
        List<Item> registered = items(Items.getSortedItems());
        helper.assertTrue(new ItemStack(Items.FLUTE.get()).is(tag), "The tag lost the Immersive Melodies flute");
        for (var instrument : BagOfInstruments.INSTRUMENTS) {
            Item item = BuiltInRegistries.ITEM.get(instrument.itemId());
            helper.assertTrue(
                    registered.stream().filter(item::equals).count() == 1,
                    "Not registered exactly once with Immersive Melodies: " + instrument.id());
            helper.assertTrue(new ItemStack(item).is(tag), "Missing instrument tag: " + instrument.id());
        }
        helper.succeed();
    }

    private static CreativeModeTab buildTab(GameTestHelper helper, ResourceKey<CreativeModeTab> key) {
        var level = helper.getLevel();
        CreativeModeTab tab = tab(key);
        tab.buildContents(
                new CreativeModeTab.ItemDisplayParameters(level.enabledFeatures(), false, level.registryAccess()));
        return tab;
    }

    private static CreativeModeTab tab(ResourceKey<CreativeModeTab> key) {
        return BuiltInRegistries.CREATIVE_MODE_TAB.getOrThrow(key);
    }

    private static List<Item> instrumentItems() {
        return BagOfInstruments.INSTRUMENTS.stream()
                .map(instrument -> BuiltInRegistries.ITEM.get(instrument.itemId()))
                .toList();
    }

    private static List<Item> items(Collection<ItemStack> stacks) {
        return stacks.stream().map(ItemStack::getItem).toList();
    }
}
